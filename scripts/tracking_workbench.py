"""Local batch comparisons, event replay, typed-action checks and an offline viewer."""
import argparse,copy,json,hashlib,subprocess,sys,time,shutil
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from tracker_guided_writer import track,plan,execute,goal_met,deliver
OPS={'refill':{'op','actor'},'serve':{'op','actor','recipient'},'retrieve':{'op','actor','room'},'return':{'op','actor','recipient'},'store':{'op','actor'},'fetch_tool':{'op','actor'},'equip':{'op','actor','recipient'}}
def digest_json(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def replay(case):
 history=[dict(label='Initial state',state=copy.deepcopy(case['initial']))]
 for i,event in enumerate(case['events']):
  state=track(dict(case,events=case['events'][:i+1]));before=history[-1]['state'];changes={k:dict(before=before.get(k),after=state.get(k)) for k in before.keys()|state.keys() if before.get(k)!=state.get(k)}
  history.append(dict(label=f'Event {i+1}',event=event,state=state,changes=changes))
 return history

def check_actions(case,actions):
 state=track(case);steps=[]
 if not isinstance(actions,list):return dict(valid=False,error='Actions must be a JSON list',steps=steps)
 for i,a in enumerate(actions):
  try:
   if not isinstance(a,dict) or a.get('op') not in OPS:raise ValueError('Unknown action operation')
   if set(a)!=OPS[a['op']]:raise ValueError('Unexpected or missing action fields')
   if any(not isinstance(v,str) for v in a.values()):raise ValueError('Action fields must be strings')
   state=execute(state,[a]);steps.append(dict(index=i,action=a,state=copy.deepcopy(state)))
  except (ValueError,KeyError,TypeError) as e:return dict(valid=False,error=str(e),failed_index=i,steps=steps,final_state=state)
 return dict(valid=goal_met(state),error=None if goal_met(state) else 'Goal incomplete',steps=steps,final_state=state)

def load_cases(path):
 value=json.loads(Path(path).read_text())
 rows=value if isinstance(value,list) else value.get('cases',value.get('evaluation',[value]))
 cases=[r.get('case',r) for r in rows if r.get('kind','task')=='task'];ids=set()
 if not cases or len(cases)>100:raise ValueError('Expected1–100 structured task cases')
 for c in cases:
  if not isinstance(c.get('id'),str) or c['id'] in ids:raise ValueError('Cases need unique string IDs')
  if not isinstance(c.get('story'),str):raise ValueError('Story must be a string')
  ids.add(c['id']);plan(track(c));replay(c)
 return cases

def case_record(c):return dict(id=c['id'],family=c['initial']['family'],case=c,trace=replay(c),state=track(c),plan=plan(track(c)),outputs={})
def summarize(report):
 result={}
 for w in report['writers']:
  outs=[c['outputs'][w] for c in report['cases'] if w in c['outputs']];reviewed=[o for o in outs if o.get('review') is not None]
  result[w]=dict(completed=len(outs),canonical_accepted=sum(o['delivery']['source']=='model' for o in outs),fallbacks=sum(o['delivery']['source']=='deterministic_fallback' for o in outs),reviewed=len(reviewed),human_correct=sum(o['review']['pass'] for o in reviewed),peak_driver_gib=max([o.get('memory',{}).get('peak_driver_gib',0) for o in outs],default=0))
 transitions=dict(review_fixes=[],review_regressions=[],canonical_gains=[],canonical_losses=[])
 if len(report['writers'])==2:
  a,b=report['writers']
  for c in report['cases']:
   if a not in c['outputs'] or b not in c['outputs']:continue
   x,y=c['outputs'][a],c['outputs'][b]
   if x.get('review') is not None and y.get('review') is not None:
    if not x['review']['pass'] and y['review']['pass']:transitions['review_fixes'].append(c['id'])
    if x['review']['pass'] and not y['review']['pass']:transitions['review_regressions'].append(c['id'])
   p,q=x['delivery']['source']=='model',y['delivery']['source']=='model'
   if not p and q:transitions['canonical_gains'].append(c['id'])
   if p and not q:transitions['canonical_losses'].append(c['id'])
 report['summary']=result;report['transitions']=transitions;return report

def base_report(cases,writers):return dict(schema_version=1,created_at=datetime.now(timezone.utc).isoformat(),status='running',writers=writers,cases=[case_record(c) for c in cases],generation=dict(prompt='legacy',greedy=True,max_new_tokens=96),source_hashes={f:file_digest(ROOT/f) for f in ['scripts/tracking_workbench.py','scripts/write_tracked_story.py','scripts/tracker_guided_writer.py','scripts/writer_prompts.py']})

def import_confirmation():
 rec=ROOT/'docs/records';data=rec/'plan-confirmation-data.json';cases=load_cases(data);report=base_report(cases,['parent-1.7b','plan-1.7b']);reviewpath=rec/'plan-confirmation-review.json';review=json.loads(reviewpath.read_text());report['evidence_hashes']={str(data.relative_to(ROOT)):file_digest(data),str(reviewpath.relative_to(ROOT)):file_digest(reviewpath)}
 for label,w in [('parent','parent-1.7b'),('adapter','plan-1.7b')]:
  path=rec/f'plan-confirmation-{label}-evaluation.json';ev=json.loads(path.read_text());assert ev['status']=='completed' and ev['data_sha256']==file_digest(data) and file_digest(path)==review['evaluation_sha256'][label];report['evidence_hashes'][str(path.relative_to(ROOT))]=file_digest(path)
  assert file_digest(ROOT/'runs'/ev['run']/'outputs.json')==ev['outputs_sha256']
  for c in report['cases']:
   out=next(x for x in ev['rows'] if x['id']==c['id']);rating=next(x for x in review['ratings'][label] if x['id']==c['id']);delivery=deliver(c['case'],out['completion']);assert delivery==out['delivery']
   c['outputs'][w]=dict(writer=w,model=ev['manifest']['repo'],adapter_sha256=ev['adapter_sha256'],draft=out['completion'],delivery=delivery,review=rating,memory=dict(peak_driver_gib=max(m['driver'] for m in ev['memory'])/2**30),memory_scope='entire saved evaluation',hit_token_limit=out['hit_token_limit'])
 report.update(status='completed',origin='Imported frozen confirmation; no inference launched',review_provenance='Single unblinded Codex semantic review. Canonical acceptance is a separate diagnostic.');return summarize(report)

def render(report,destination):
 template=(ROOT/'workbench/viewer.html').read_text();payload=json.dumps(report).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026');Path(destination).write_text(template.replace('/*REPORT_DATA*/null',payload))

def batch(args):
 cases=load_cases(args.cases)[:args.limit];output=args.output.resolve()
 if output.suffix.lower()!='.json':raise ValueError('Batch output must end in .json')
 if output.exists():raise ValueError('Output already exists; preserve completed results')
 output.parent.mkdir(parents=True,exist_ok=True);report=base_report(cases,args.writers);report['origin']='Live sequential CLI batch';report['input_sha256']=file_digest(args.cases);start=time.monotonic()
 # Each call runs in a fresh process; the batch never keeps two models in memory.
 snap=output.parent/(output.stem+'-artifacts');snap.mkdir()
 from write_tracked_story import writer_config
 report['model_provenance']={}
 for w in args.writers:
  cfg=writer_config(w);report['model_provenance'][w]=dict(manifest=json.loads((cfg['pack']/'download.json').read_text()),adapter_sha256=cfg['sha256'],precision=cfg['precision'],driver_cap_gib=cfg['driver_gib'],rss_cap_gib=cfg['rss_gib'],swap_growth_cap_mib=128)
 atomic_json(output,summarize(report))
 for f in report['source_hashes']:shutil.copy2(ROOT/f,snap/Path(f).name)
 try:
  for c in report['cases']:
   casefile=snap/f'case-{len(list(snap.glob("case-*.json")))}.json';atomic_json(casefile,c['case'])
   for writer in args.writers:
    call=[sys.executable,str(ROOT/'scripts/write_tracked_story.py'),str(casefile),'--writer',writer,'--prompt-version','legacy']
    result=subprocess.run(call,cwd=ROOT,capture_output=True,text=True,timeout=300)
    if result.returncode:raise RuntimeError(f'{writer}/{c["id"]}: '+result.stderr[-2500:])
    value=json.loads(result.stdout);assert value['delivery']==deliver(c['case'],value['draft']);value['review']=None;c['outputs'][writer]=value
    report['seconds']=time.monotonic()-start;atomic_json(output,summarize(report));print(c['id'],writer,value['delivery']['source'],flush=True)
  report['status']='completed'
 except BaseException as e:
  report.update(status='failed',error=str(e),seconds=time.monotonic()-start);atomic_json(output,summarize(report));render(report,output.with_suffix('.html'));raise
 finally:
  report['seconds']=time.monotonic()-start
 atomic_json(output,summarize(report));render(report,output.with_suffix('.html'));print(output.with_suffix('.html'))

def main():
 ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='command',required=True)
 p=sub.add_parser('demo');p.add_argument('--output',type=Path,required=True)
 p=sub.add_parser('run');p.add_argument('cases',type=Path);p.add_argument('--writers',nargs=2,choices=['small','parent-1.7b','plan-1.7b'],default=['parent-1.7b','plan-1.7b']);p.add_argument('--limit',type=int,default=4);p.add_argument('--output',type=Path,required=True)
 p=sub.add_parser('view');p.add_argument('report',type=Path);p.add_argument('--output',type=Path,required=True)
 p=sub.add_parser('check-actions');p.add_argument('case',type=Path);p.add_argument('actions',type=Path)
 args=ap.parse_args()
 if args.command=='run':
  if not 1<=args.limit<=100 or len(set(args.writers))!=2:ap.error('Use1–100 cases and two distinct writers')
  batch(args)
 elif args.command=='check-actions':
  result=check_actions(json.loads(args.case.read_text()),json.loads(args.actions.read_text()));print(json.dumps(result,indent=2));return 0 if result['valid'] else 1
 else:
  if args.output.suffix.lower()!='.html':raise ValueError('Viewer output must end in .html')
  if args.output.exists():raise ValueError('Refusing to overwrite viewer')
  args.output.parent.mkdir(parents=True,exist_ok=True)
  if args.command=='demo':
   report=import_confirmation();jp=args.output.with_suffix('.json')
   if jp.exists():raise ValueError('Refusing to overwrite report')
   atomic_json(jp,report)
  else:report=json.loads(args.report.read_text())
  render(report,args.output);print(args.output)
 return 0
if __name__=='__main__':sys.exit(main())
