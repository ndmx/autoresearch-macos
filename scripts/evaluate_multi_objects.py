"""Frozen shared tracker evaluation and verification, no training interface."""
import argparse,json,shutil,sys,uuid
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
import multi_object_tracker as multi
import multi_object_data as data
from drop_tracker import DropTracker
from lessons.mini_world import Event
from run_support import atomic_json,file_digest
from scripts.run_structured_extraction import verify_snapshot
PARENTS={42:'drop-tracker-20260925T152234Z-960fa3',43:'drop-tracker-20260925T152306Z-abb074'}


def single_rows(rows):return [dict(id=r['id'],people=r['names'][:2],objects=[r['names'][2]],rooms=r['rooms'],story=r['story']) for r in rows]


def as_single(rows,predictions):
    return {r['id']:[dict(previous=t['previous'],event=t['event'],state=t['state'],answer=t['answers'][r['names'][2]]) for t in predictions[r['id']]] for r in rows}


def rename_check(rows,pred):
    pairs={};inverse={v:k for k,v in data.RENAME.items()};checked=0
    for r in rows:pairs.setdefault((r['pair_id'].rsplit(':',1)[0],r['variant']),{})[r['vocabulary']]=r
    for pair in pairs.values():
        a=pair['original'];b=pair['renamed'];cols=a['people']+a['objects'];bcols=b['people']+b['objects']
        order=[bcols.index(data.RENAME[x]) for x in cols]
        for x,y in zip(pred[a['id']],pred[b['id']]):
            for key in ('previous','state'):
                if x[key]!=[inverse.get(y[key][j],y[key][j]) for j in order]:raise ValueError('Rename-state mismatch')
            if x['answers']!={inverse[o]:inverse.get(v,v) for o,v in y['answers'].items()}:raise ValueError('Rename answer mismatch')
            checked+=1
    return dict(trajectory_pairs=len(pairs),event_pairs=checked,passed=True)


def projection_check(model,rows,pred):
    projected=[];mapping={}
    for r in rows:
        for count in range(1,len(r['objects'])):
            objects=r['objects'][:count];lines=[];indices=[]
            for i,text in enumerate(r['story'].splitlines()):
                a,s,t=multi.parse_event(text,r['people'],r['objects'],r['rooms'])
                if a=='move' or (s if a=='place' else t) in objects:lines.append(text);indices.append(i)
            rid=r['id']+':projection:'+str(count)
            projected.append(dict(id=rid,people=r['people'],objects=objects,rooms=r['rooms'],story='\n'.join(lines)))
            mapping[rid]=(r,indices)
    actual=multi.rollout(model,projected);checks=0
    for p in projected:
        source,indices=mapping[p['id']];cols=source['people']+source['objects'];keep=[cols.index(x) for x in p['people']+p['objects']]
        for step,index in enumerate(indices):
            a=actual[p['id']][step];b=pred[source['id']][index]
            if a['state']!=[b['state'][j] for j in keep] or a['answers']!={o:b['answers'][o] for o in p['objects']}:raise ValueError('Object addition/removal affected retained predictions')
            checks+=1
    return dict(projected_stories=len(projected),event_comparisons=checks,passed=True)


def worker():
    torch.set_num_threads(1);rows=json.loads((ROOT/'cases.json').read_text());results=[]
    for seed in PARENTS:
        saved=torch.load(ROOT/f'model{seed}.pt',map_location='cpu',weights_only=True)
        model=DropTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict']);model.requires_grad_(False)
        before={k:v.clone() for k,v in model.state_dict().items()};regressions={}
        for name in ('old','new'):
            old=json.loads((ROOT/f'{name}.json').read_text())
            p=as_single(old,multi.rollout(model,single_rows(old)))
            reference=json.loads((ROOT/f'reference{seed}_{name}.json').read_text())
            if p!=reference:raise ValueError('Single-object regression')
            regressions[name]=len(old)
        predictions=multi.rollout(model,rows);scores=data.score(rows,predictions)
        renaming=rename_check(rows,predictions);projection=projection_check(model,rows,predictions)
        if any(not torch.equal(v,before[k]) for k,v in model.state_dict().items()):raise ValueError('Frozen weights changed')
        passed=all(g['complete_correct']==g['stories'] for g in scores['groups'].values()) and scores['noninterference']['checks']==scores['noninterference']['correct'] and scores['pairs']['count']==scores['pairs']['both_complete_correct']
        atomic_json(ROOT/f'predictions{seed}.json',predictions)
        record=dict(seed=seed,parameters=sum(p.numel() for p in model.parameters()),single_object_regressions=regressions,scores=scores,renaming=renaming,projection=projection,weights_unchanged=True,training_updates=0,passed=passed)
        results.append(record);print(json.dumps(dict(seed=seed,passed=passed,overall=scores['groups']['overall'])),flush=True)
    atomic_json(ROOT/'result.json',dict(models=results,both_pass=all(r['passed'] for r in results),final_test_read=False,training_updates=0))


def launch():
    from scripts.run_reconstructed import supervise
    for name in PARENTS.values():verify_snapshot(ROOT/'runs'/name)
    rows=data.build()
    run=ROOT/'runs'/('multi-objects-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    sources=list(ROOT.glob('*.py'))
    for folder in ('scripts','lessons'):sources+=list((ROOT/folder).glob('*.py'))
    sources += [ROOT/'experiment.json',ROOT/'pyproject.toml',ROOT/'uv.lock',ROOT/'docs/MULTI_OBJECT_TRACKING.md']
    for p in sources:
        target=run/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    records={}
    for seed,name in PARENTS.items():
        parent=ROOT/'runs'/name
        for n in ('drop_tracker.py','entity_tracker.py'):
            if file_digest(ROOT/n)!=file_digest(parent/n):raise ValueError('Model source drift')
        records[str(seed)]=file_digest(parent/'run.json');shutil.copy2(parent/'training_checkpoint.pt',run/f'model{seed}.pt')
        for split in ('old','new'):
            shutil.copy2(parent/f'{split}_predictions.json',run/f'reference{seed}_{split}.json')
            if seed==42:shutil.copy2(parent/f'{split}.json',run/f'{split}.json')
            elif file_digest(parent/f'{split}.json')!=file_digest(run/f'{split}.json'):raise ValueError('Regression data differs')
    atomic_json(run/'cases.json',rows)
    record=dict(status='running',parents=PARENTS,parent_records=records,files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record);print('Run:',run,flush=True)
    code,stopped,timedout=supervise([sys.executable,'-u',str(run/'scripts/evaluate_multi_objects.py'),'--worker'],run,run/'run.log',300)
    record.update(status='completed' if code==0 else 'timed_out' if timedout else 'interrupted' if stopped else 'failed',exit_code=code)
    if code==0:record['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','predictions42.json','predictions43.json')}
    for seed,name in PARENTS.items():
        verify_snapshot(ROOT/'runs'/name)
        if file_digest(ROOT/'runs'/name/'run.json')!=records[str(seed)]:raise ValueError('Parent record changed')
    atomic_json(run/'run.json',record)
    if code:raise SystemExit(code)


def verify(path):
    torch.set_num_threads(1);meta=verify_snapshot(path);rows=json.loads((path/'cases.json').read_text());result=json.loads((path/'result.json').read_text())
    if rows!=data.build():raise ValueError('Regeneration differs')
    for n in ('multi_object_tracker.py','multi_object_data.py','scripts/evaluate_multi_objects.py','drop_tracker.py','entity_tracker.py'):
        if file_digest(path/n)!=file_digest(ROOT/n):raise ValueError('Source drift')
    for r in rows:
        replay=data.materialize([Event(**e) for e in r['events']],r['people'],r['objects'],r['rooms'])
        if any(replay[k]!=r[k] for k in replay):raise ValueError('Simulator replay differs')
    for record in result['models']:
        seed=record['seed'];parent=ROOT/'runs'/PARENTS[seed];verify_snapshot(parent)
        if file_digest(parent/'run.json')!=meta['parent_records'][str(seed)] or file_digest(parent/'training_checkpoint.pt')!=file_digest(path/f'model{seed}.pt'):raise ValueError('Parent drift')
        saved=torch.load(path/f'model{seed}.pt',map_location='cpu',weights_only=True);model=DropTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict'])
        pred=multi.rollout(model,rows)
        if pred!=json.loads((path/f'predictions{seed}.json').read_text()) or data.score(rows,pred)!=record['scores'] or rename_check(rows,pred)!=record['renaming']:raise ValueError('Prediction/score replay differs')
        if projection_check(model,rows,pred)!=record['projection']:raise ValueError('Projection verification differs')
        for split in ('old','new'):
            old=json.loads((path/f'{split}.json').read_text())
            if as_single(old,multi.rollout(model,single_rows(old)))!=json.loads((parent/f'{split}_predictions.json').read_text()):raise ValueError('Single-object regression')
        scores=record['scores'];expected=all(g['complete_correct']==g['stories'] for g in scores['groups'].values()) and scores['pairs']['count']==scores['pairs']['both_complete_correct'] and scores['noninterference']['checks']==scores['noninterference']['correct']
        if record['passed']!=expected:raise ValueError('Gate differs')
    result['run']=path.name;result['verified']='Full inference and simulator replay; all snapshot/parent hashes, scores, one-object compatibility and rename transformations verified.'
    if result['both_pass']!=all(r['passed'] for r in result['models']):raise ValueError('Aggregate gate differs')
    atomic_json(ROOT/'docs/records/multi-object-result.json',result);print(json.dumps(dict(run=path.name,both_pass=result['both_pass'])))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker',action='store_true');p.add_argument('--verify',type=Path);a=p.parse_args()
    if a.worker:worker()
    elif a.verify:verify(a.verify.resolve())
    else:launch()
