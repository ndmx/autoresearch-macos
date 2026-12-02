"""Snapshot and score a predeclared diagnostic without any optimizer or training."""
import argparse,json,shutil,sys,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
from scripts.run_structured_extraction import verify_snapshot
PARENTS={42:'structured-extraction-20260925T144330Z-9c663d',43:'structured-extraction-20260925T144513Z-824b5b'}


def worker():
    import torch
    import entity_swap_diagnostic as diag
    import structured_extraction as se
    import curated_tracking as ct
    from prepare import Tokenizer
    from mini_world_memory import clear_phase_cache
    torch.set_num_threads(4)
    rows=json.loads((ROOT/'cases.json').read_text());tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    items=se.observations(rows,tokenizer);results={};memory=[]
    training=[json.loads(l) for l in (ROOT/'train.jsonl').read_text().splitlines()]
    known={ct.event_prompt(r,t) for r in training for t in r['story'].splitlines()}
    overlap={f:sum(ct.event_prompt(r,r['story']) in known for r in rows if r['family']==f) for f in diag.FAMILIES}
    dev=[json.loads(l) for l in (ROOT/'dev.jsonl').read_text().splitlines()]
    for seed in PARENTS:
        saved=torch.load(ROOT/f'model{seed}.pt',map_location='cpu',weights_only=True)
        model=se.StructuredExtractor(saved['model_config']).to('mps');model.load_state_dict(saved['model_state_dict'])
        for p in model.parameters():p.requires_grad_(False)
        model.eval()
        expected=json.loads((ROOT/f'parent_details{seed}.json').read_text())['extracted']
        replay=se.predict(model,se.observations(dev,tokenizer),tokenizer.get_bos_token_id())
        if replay!=expected:raise ValueError('Parent development replay mismatch')
        predictions=se.predict(model,items,tokenizer.get_bos_token_id())
        if any(not torch.equal(v.detach().cpu(),saved['model_state_dict'][k]) for k,v in model.state_dict().items()):raise ValueError('Weights changed')
        atomic_json(ROOT/f'predictions{seed}.json',predictions)
        results[str(seed)]=diag.summarize(rows,predictions)
        results[str(seed)]['parent_replay_exact']=True;results[str(seed)]['weights_unchanged']=True
        del model,saved
        memory.append(clear_phase_cache(f'after_seed_{seed}'))
    atomic_json(ROOT/'result.json',dict(models=results,cases=len(rows),training_prompt_overlap=overlap,memory=memory,final_test_read=False,training_updates=0))


def launch():
    import entity_swap_diagnostic as diag
    from scripts.run_reconstructed import supervise
    for name in PARENTS.values():verify_snapshot(ROOT/'runs'/name)
    parent=ROOT/'runs'/PARENTS[42];meta=json.loads((parent/'run.json').read_text())
    for n in ('structured_extraction.py','curated_tracking.py','extraction_language.py','train.py','prepare.py'):
        if any(file_digest(ROOT/n)!=file_digest(ROOT/'runs'/name/n) for name in PARENTS.values()):raise ValueError('Source drift')
    run=ROOT/'runs'/('entity-swaps-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for n in meta['files_sha256']:
        if n.startswith(('data/','baseline')) or n in ('config.json','tracker.pt'):continue
        target=run/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(parent/n,target)
    for n in ('entity_swap_diagnostic.py','scripts/evaluate_entity_swaps.py','docs/ENTITY_SWAP_DIAGNOSTIC.md'):
        target=run/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,target)
    for split in ('train','dev'):shutil.copy2(parent/'data'/(split+'.jsonl'),run/(split+'.jsonl'))
    hashes={}
    for seed,name in PARENTS.items():
        p=ROOT/'runs'/name;hashes[str(seed)]=file_digest(p/'run.json')
        shutil.copy2(p/'training_checkpoint.pt',run/f'model{seed}.pt');shutil.copy2(p/'details.json',run/f'parent_details{seed}.json')
    atomic_json(run/'cases.json',diag.build())
    record=dict(status='running',parents=PARENTS,parent_records=hashes,files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/evaluate_entity_swaps.py'),'--worker'],run,run/'run.log',300)
    record.update(status='completed' if code==0 else 'timed_out' if timed_out else 'interrupted' if stopped else 'failed',exit_code=code)
    if code==0:record['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','predictions42.json','predictions43.json')}
    for seed,name in PARENTS.items():
        verify_snapshot(ROOT/'runs'/name)
        if file_digest(ROOT/'runs'/name/'run.json')!=hashes[str(seed)]:raise ValueError('Parent changed')
    atomic_json(run/'run.json',record)
    if code:raise SystemExit(code)


def verify(path):
    import entity_swap_diagnostic as diag
    meta=verify_snapshot(path);rows=json.loads((path/'cases.json').read_text());r=json.loads((path/'result.json').read_text())
    if rows!=diag.build():raise ValueError('Cases changed')
    for n in ('entity_swap_diagnostic.py','scripts/evaluate_entity_swaps.py'):
        if file_digest(ROOT/n)!=file_digest(path/n):raise ValueError('Diagnostic source drift')
    for seed,name in PARENTS.items():
        parent=ROOT/'runs'/name;verify_snapshot(parent)
        if file_digest(parent/'run.json')!=meta['parent_records'][str(seed)] or file_digest(parent/'training_checkpoint.pt')!=file_digest(path/f'model{seed}.pt'):raise ValueError('Parent mismatch')
        actual=diag.summarize(rows,json.loads((path/f'predictions{seed}.json').read_text()))
        for key,value in actual.items():
            if r['models'][str(seed)][key]!=value:raise ValueError('Scores differ')
    r['run']=path.name;r['verified']='Hashes, deterministic case regeneration and saved prediction rescoring; worker checks full parent development replay and unchanged weights.'
    atomic_json(ROOT/'docs/records/entity-swaps-result.json',r)
    print(json.dumps(dict(run=path.name,cases=r['cases'],overlap=r['training_prompt_overlap'],models={s:m['families'] for s,m in r['models'].items()})))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker',action='store_true');p.add_argument('--verify',type=Path);p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:worker()
    elif a.verify:verify(a.verify.resolve())
    elif a.check:
        import entity_swap_diagnostic as diag
        print(len(diag.build()))
    else:launch()
