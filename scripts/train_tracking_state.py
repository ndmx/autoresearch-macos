"""Bounded state-supervised training with immutable, resumable run snapshots."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shutil
import sys
import time
import uuid

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_support import atomic_json, atomic_checkpoint, config_digest, file_digest
from scripts.train_mini_world import load_config
from scripts.evaluate_mini_world import load_split
from mini_world_data import batch, generate_answers
from mini_world_memory import clear_phase_cache
from tracking_state import encode_example, evaluate, target_text, truth
from training_continuation import StatefulBatches, capture, restore

SOURCE_FILES=['train.py','prepare.py','run_support.py','experiment.json','mini_world_data.py',
              'mini_world_memory.py','tracking_state.py','training_continuation.py',
              'scripts/train_tracking_state.py','scripts/train_mini_world.py',
              'scripts/evaluate_mini_world.py','scripts/probe_mini_world_rules.py',
              'scripts/build_tracking_teaching_pack.py','scripts/build_mini_world.py',
              'scripts/run_reconstructed.py','lessons/mini_world.py','pyproject.toml','uv.lock']


def preflight(config):
    from prepare import Tokenizer
    if config.get('target_mode')!='holder_location':raise ValueError('Requires explicit holder_location target mode')
    data=ROOT/config['data']; teaching=ROOT/config['teaching_data']; token=ROOT/config['tokenizer']
    if file_digest(token/'tokenizer.pkl')!=config['tokenizer_sha256']:raise ValueError('Tokenizer changed')
    tokenizer=Tokenizer.from_directory(str(token))
    if tokenizer.get_vocab_size()!=config['model']['vocab_size']:raise ValueError('Vocabulary mismatch')
    vocabulary=json.loads((data/'manifest.json').read_text())
    rows={s:load_split(data,s) for s in ('train','dev')}
    if {r['story_id'] for r in rows['train']} & {r['story_id'] for r in rows['dev']}:raise ValueError('Story overlap')
    manifest=json.loads((teaching/'manifest.json').read_text())
    for name,h in manifest['files_sha256'].items():
        if file_digest(teaching/name)!=h:raise ValueError('Teaching pack changed')
    for name,h in manifest['source_sha256'].items():
        if file_digest(data/name)!=h:raise ValueError('Teaching pack source mismatch')
    teacher=[json.loads(line) for line in (teaching/'train.audit.jsonl').read_text().splitlines()]
    if [r['id'] for r in teacher]!=[r['id'] for r in rows['train']]:raise ValueError('Teaching row mismatch')
    for row,t in zip(rows['train'],teacher):
        if t['messages'][-1]['content']!=target_text(truth(row,vocabulary)):raise ValueError('Invalid teaching target')
    examples={s:[encode_example(r,tokenizer,config['model']['sequence_len'],config['max_new_tokens'],vocabulary) for r in group] for s,group in rows.items()}
    report={s:{'examples':len(group),'max_prompt_tokens':max(len(e['prompt']) for e in group),
               'max_training_tokens':max(len(e['x']) for e in group),
               'max_target_tokens':max(sum(y!=-1 for y in e['y']) for e in group)} for s,group in examples.items()}
    identity=config_digest({'config':{k:v for k,v in config.items() if k not in ('name','data','teaching_data','tokenizer','max_steps','training_seconds')},
                            'data':{n:file_digest(data/n) for n in ('manifest.json','train.jsonl','dev.jsonl')},
                            'teaching':file_digest(teaching/'manifest.json'),
                            'source':{n:file_digest(ROOT/n) for n in SOURCE_FILES},
                            'runtime':{'python':platform.python_version(),'torch':__import__('torch').__version__}})
    return tokenizer,rows,examples,vocabulary,report,identity


def worker(config):
    import torch
    import train
    tokenizer,rows,examples,vocabulary,report,identity=preflight(config)
    torch.set_num_threads(4); torch.manual_seed(config['seed'])
    train.SOFTCAP=15.; train.LABEL_SMOOTHING=0.
    model=train.GPT(train.GPTConfig(**config['model'])).to('mps');model.init_weights();model.float()
    optimizer=torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=0.0)
    batches=StatefulBatches(examples['train'],config['batch_size'],config['seed'])
    steps=supervised=0; resume_verified=False
    if (ROOT/'resume.pt').exists():
        saved=torch.load(ROOT/'resume.pt',map_location='cpu',weights_only=True)
        steps,supervised=restore(saved,model,optimizer,batches,identity,'mps');del saved
        if steps>=config['max_steps']:raise ValueError('max_steps is total target and must exceed saved steps')
    start_steps=steps; start_supervised=supervised
    initial=generate_answers(model,examples['dev'],tokenizer,'mps',config['max_new_tokens'])
    if (ROOT/'reference_predictions.json').exists():
        if initial!=json.loads((ROOT/'reference_predictions.json').read_text()):raise ValueError('Resume changed dev generations before updates')
        resume_verified=True
    memory=[clear_phase_cache('after_initial_evaluation')]
    losses=[]; first_batch_ids=None; x=y=loss=None
    torch.mps.synchronize();start=time.monotonic()
    while steps<config['max_steps'] and time.monotonic()-start<config['training_seconds']:
        model.train(); selected=next(batches)
        if first_batch_ids is None:first_batch_ids=[e['id'] for e in selected]
        x,y=batch(selected,tokenizer.get_bos_token_id(),'mps')
        optimizer.zero_grad(set_to_none=True);loss=model(x,y)
        if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        optimizer.step();torch.mps.synchronize()
        steps+=1; supervised+=int((y!=-1).sum().item()); losses.append(float(loss.item()))
        if steps%100==0:print(json.dumps({'step':steps,'loss':losses[-1],'seconds':round(time.monotonic()-start,2)}),flush=True)
    elapsed=time.monotonic()-start
    if steps==start_steps:raise ValueError('No training updates completed')
    optimizer.zero_grad(set_to_none=True)
    checkpoint=capture(model,optimizer,batches,identity,steps,supervised,'mps')
    checkpoint.update(model_config=config['model'],seed=config['seed'])
    atomic_checkpoint(ROOT/'training_checkpoint.pt',checkpoint)
    next_batches=StatefulBatches(examples['train'],config['batch_size'],config['seed'])
    next_batches.load_state_dict(checkpoint['batch_state']);next_ids=[e['id'] for e in next(next_batches)]
    del checkpoint,next_batches,optimizer,batches,x,y,loss,selected
    memory.append(clear_phase_cache('after_training_state_release'))
    predictions={};scores={}
    for split in ('dev','train'):
        predictions[split]=generate_answers(model,examples[split],tokenizer,'mps',config['max_new_tokens'])
        scores[split]=evaluate(rows[split],predictions[split],vocabulary)
        memory.append(clear_phase_cache('after_'+split+'_evaluation'))
    parameters=sum(p.numel() for p in model.parameters())
    del model
    memory.append(clear_phase_cache('after_model_release'))
    saved=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    restored=train.GPT(train.GPTConfig(**config['model'])).to('mps');restored.init_weights();restored.float()
    restored.load_state_dict(saved['model_state_dict'],strict=True)
    reloaded=generate_answers(restored,examples['dev'][:16],tokenizer,'mps',config['max_new_tokens'])
    if any(predictions['dev'][k]!=v for k,v in reloaded.items()):raise ValueError('Checkpoint reload mismatch')
    del restored,saved
    memory.append(clear_phase_cache('after_reload_release'))
    gates={'training_pairs':scores['train']['pairs']['overall']['pair_accuracy']>=.95}
    for cat in config['success']:
        gates[cat]=scores['dev']['final_answer'][cat]['accuracy']>=.95 and scores['dev']['pairs'][cat]['pair_accuracy']>=.90
    result={'mode':'supervised_holder_location','steps_start':start_steps,'steps':steps,'updates_this_run':steps-start_steps,
            'training_seconds':elapsed,'supervised_tokens_total':supervised,'supervised_tokens_this_run':supervised-start_supervised,
            'parameters':parameters,'identity':identity,'losses':losses,'scores':scores,'gates':gates,'stage_passed':all(gates.values()),
            'first_batch_ids':first_batch_ids,'next_batch_ids':next_ids,'resume_predictions_match':resume_verified,
            'reload_predictions_match':True,'reload_examples':16,'memory_phases':memory,'preflight':report,
            'checkpoint_sha256':file_digest(ROOT/'training_checkpoint.pt'),'final_test_read':False}
    atomic_json(ROOT/'initial_predictions.json',initial)
    for split,pred in predictions.items():atomic_json(ROOT/(split+'_predictions.json'),pred)
    atomic_json(ROOT/'result.json',result)
    print(json.dumps({k:result[k] for k in ('steps','updates_this_run','training_seconds','gates','stage_passed')}),flush=True)


def verify_run(source):
    meta=json.loads((source/'run.json').read_text())
    if meta['status']!='completed':raise ValueError('Only completed state-training snapshots can resume')
    if not (source/'training_checkpoint.pt').is_file():raise ValueError('Legacy inference checkpoint cannot faithfully resume')
    for name,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():
        if file_digest(source/name)!=h:raise ValueError(f'Changed resume source: {name}')
    return meta


def launch(config,source=None):
    from scripts.run_reconstructed import supervise
    tokenizer,rows,examples,vocabulary,report,identity=preflight(config)
    source_meta=None
    if source:
        source_meta=verify_run(source)
        result=json.loads((source/'result.json').read_text())
        if result['identity']!=identity or result['steps']>=config['max_steps']:raise ValueError('Resume identity/budget mismatch')
    run=ROOT/'runs'/('tracking-state-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for name in SOURCE_FILES:
        destination=run/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,destination)
    for folder,path,names in [('data',config['data'],('manifest.json','train.jsonl','dev.jsonl')),
                              ('teaching',config['teaching_data'],('manifest.json','train.messages.jsonl','train.audit.jsonl')),
                              ('tokenizer',config['tokenizer'],('tokenizer.pkl',))]:
        (run/folder).mkdir()
        for name in names:shutil.copy2(ROOT/path/name,run/folder/name)
    if source:
        shutil.copy2(source/'training_checkpoint.pt',run/'resume.pt')
        shutil.copy2(source/'dev_predictions.json',run/'reference_predictions.json')
    atomic_json(run/'state-config.json',dict(config,data='data',teaching_data='teaching',tokenizer='tokenizer'))
    metadata={'status':'running','original_config':config,'parent_run':source.name if source else None,
              'files_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()},'final_test_read':False}
    atomic_json(run/'run.json',metadata);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/train_tracking_state.py'),'--worker','--config',str(run/'state-config.json')],run,run/'run.log',config['training_seconds']+300)
    metadata.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        metadata['outputs_sha256']={name:file_digest(run/name) for name in ('training_checkpoint.pt','result.json','dev_predictions.json','train_predictions.json','initial_predictions.json')}
        if source:
            result=json.loads((run/'result.json').read_text());parent=json.loads((source/'result.json').read_text())
            if result['first_batch_ids']!=parent['next_batch_ids']:
                metadata['status']='failed';code=1
                print('Resume batch boundary mismatch',flush=True)
    atomic_json(run/'run.json',metadata)
    if code:raise SystemExit(code)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--resume',type=Path)
    parser.add_argument('--worker',action='store_true')
    args=parser.parse_args();config=load_config(args.config)
    if args.worker:worker(config)
    elif args.check:print(json.dumps(preflight(config)[4],indent=2))
    else:launch(config,args.resume.resolve() if args.resume else None)


if __name__=='__main__':main()
