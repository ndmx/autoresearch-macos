"""Build and evaluate a fixed stress set against unchanged entity checkpoints."""
import argparse,json,shutil,sys,uuid
from datetime import datetime,timezone
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from entity_stress import build,coverage,materialize,rollout,score,RENAME
from entity_tracker import EntityTracker
from scripts.train_entity_tracker import SOURCE_FILES as BASE_SOURCES
from scripts.train_tracking_transition import verify_run
from lessons.mini_world import Event
from run_support import atomic_json,file_digest
SOURCES=list(dict.fromkeys(BASE_SOURCES+['entity_stress.py','scripts/evaluate_entity_stress.py']))
PARENTS=['entity-tracker-20260925T125828Z-7c657a','entity-tracker-20260925T125903Z-85331d']


def rename_check(rows,predictions):
    inverse={v:k for k,v in RENAME.items()};groups={}
    for r in rows:groups.setdefault((r['pair_id'].rsplit(':',1)[0],r['variant']),{})[r['vocabulary']]=r
    checked=0;mismatches=[]
    for group in groups.values():
        original=group['original'];renamed=group['renamed'];order=[renamed['names'].index(RENAME[n]) for n in original['names']]
        for i,(a,b) in enumerate(zip(predictions[original['id']],predictions[renamed['id']])):
            def mapped(s):return [inverse.get(s[j],s[j]) for j in order]
            if a['state']!=mapped(b['state']) or a['previous']!=mapped(b['previous']) or a['answer']!=inverse.get(b['answer'],b['answer']):
                mismatches.append({'original_id':original['id'],'step':i+1})
            checked+=1
    return {'trajectory_pairs':len(groups),'event_pairs':checked,'mismatches':mismatches,'passed':not mismatches}


def prepare():
    rows=build();parent=ROOT/'runs'/PARENTS[0];verify_run(parent)
    original_stories=set()
    for split in ('train','dev'):
        original_stories.update(json.loads(l)['story'] for l in (parent/f'data/{split}.jsonl').read_text().splitlines())
    if any(r['story'] in original_stories for r in rows):raise ValueError('Story overlap')
    training=[json.loads(l) for l in (parent/'teaching/train.transitions.jsonl').read_text().splitlines()]
    report=coverage(rows,training);report.update(stories=len(rows),story_overlap_with_original_train_dev=0,dataset_seed=20260925)
    # Independently replay every generated row, including renamed schemas.
    for r in rows:
        check=materialize([Event(**e) for e in r['events']],r['names'][:2],r['rooms'],r['names'][2])
        for k in ('story','states','answers'):assert check[k]==r[k]
    return rows,report


def worker():
    torch.set_num_threads(1)
    rows=[json.loads(l) for l in (ROOT/'data/stories.jsonl').read_text().splitlines()]
    meta=json.loads((ROOT/'run.json').read_text());results=[]
    for index,parent in enumerate(meta['parents']):
        path=ROOT/f'checkpoint-{index}.pt';before=file_digest(path)
        saved=torch.load(path,map_location='cpu',weights_only=True)
        model=EntityTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict'],strict=True);model.requires_grad_(False)
        tensors={k:v.detach().clone() for k,v in model.state_dict().items()}
        predictions=rollout(model,rows);scores=score(rows,predictions);renamed=rename_check(rows,predictions)
        gates={k:c['all_states_and_answers_correct']/c['stories']>=.95 and c['final_correct']/c['stories']>=.95
               for k,c in scores['groups'].items() if k.count(':')==2}
        gates['pairs']=scores['pairs']['both_correct']/scores['pairs']['count']>=.90;gates['renaming']=renamed['passed']
        if file_digest(path)!=before or any(not torch.equal(tensors[k],v) for k,v in model.state_dict().items()):raise ValueError('Frozen weights changed')
        record={'parent':parent['run'],'seed':saved['seed'],'checkpoint_sha256_before':before,'checkpoint_sha256_after':file_digest(path),
                'model_tensors_unchanged':True,'optimizer_updates':0,'scores':scores,'renaming':renamed,'gates':gates,'passed':all(gates.values())}
        atomic_json(ROOT/f'predictions-{index}.json',predictions);results.append(record)
        print(json.dumps({'seed':saved['seed'],'passed':record['passed'],'overall':scores['groups']['overall'],'pairs':scores['pairs'],'renaming_passed':renamed['passed']}),flush=True)
    result={'runs':results,'both_pass':all(r['passed'] for r in results),'coverage':json.loads((ROOT/'data/manifest.json').read_text())['coverage'],
            'final_test_read':False,'training_updates':0}
    atomic_json(ROOT/'result.json',result)


def launch():
    from scripts.run_reconstructed import supervise
    rows,audit=prepare()
    run=ROOT/'runs'/('entity-stress-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for n in SOURCES:
        dest=run/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,dest)
    (run/'data').mkdir();(run/'data/stories.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
    atomic_json(run/'data/manifest.json',{'coverage':audit,'stories_sha256':file_digest(run/'data/stories.jsonl'),'evaluation_only':True})
    parents=[]
    for i,name in enumerate(PARENTS):
        p=ROOT/'runs'/name;verify_run(p)
        if file_digest(p/'entity_tracker.py')!=file_digest(ROOT/'entity_tracker.py'):raise ValueError('Original architecture changed')
        checkpoint=p/'training_checkpoint.pt';h=file_digest(checkpoint);shutil.copy2(checkpoint,run/f'checkpoint-{i}.pt')
        parents.append({'run':name,'checkpoint_sha256':h,'run_metadata_sha256':file_digest(p/'run.json')})
    meta={'status':'running','parents':parents,'files_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()},'final_test_read':False}
    atomic_json(run/'run.json',meta);print('Run:',run,flush=True)
    code,stopped,timedout=supervise([sys.executable,'-u',str(run/'scripts/evaluate_entity_stress.py'),'--worker'],run,run/'run.log',180)
    meta.update(status='timed_out' if timedout else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        for parent in parents:
            if file_digest(ROOT/'runs'/parent['run']/'training_checkpoint.pt')!=parent['checkpoint_sha256']:raise ValueError('Parent checkpoint changed')
        meta['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','predictions-0.json','predictions-1.json')}
    atomic_json(run/'run.json',meta)
    if code:raise SystemExit(code)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:worker()
    elif a.check:print(json.dumps(prepare()[1],indent=2))
    else:launch()

if __name__=='__main__':main()
