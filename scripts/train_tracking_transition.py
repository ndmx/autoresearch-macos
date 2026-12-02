"""Bounded one-event training with own-state chained evaluation."""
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
from mini_world_data import batch
import torch
from mini_world_memory import clear_phase_cache
from tracking_transition import (encode_example, encode_prompt, build_rows, transitions, audit,
                                 rollout, evaluate_rollout, evaluate_single)
from scripts.train_tracking_trace import predict
from training_continuation import StatefulBatches, capture, restore

from scripts.train_tracking_trace import SOURCE_FILES as TRACE_SOURCE_FILES
SOURCE_FILES=list(dict.fromkeys(TRACE_SOURCE_FILES+['tracking_transition.py',
             'scripts/train_tracking_transition.py','scripts/build_tracking_transition_pack.py']))


def preflight(config):
    from prepare import Tokenizer
    if config.get('target_mode')!='single_event':raise ValueError('Requires explicit single_event target mode')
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
    teacher=[json.loads(line) for line in (teaching/'train.transitions.jsonl').read_text().splitlines()]
    if teacher!=build_rows(rows['train'],vocabulary):raise ValueError('Teaching rows differ from allowed training transitions')
    if manifest['audit']!=audit(rows['train'],rows['dev'],vocabulary):raise ValueError('Transition overlap audit changed')
    examples={s:[encode_example(t,tokenizer,config['model']['sequence_len'],config['max_new_tokens'])
                 for r in group for t in transitions(r,vocabulary)] for s,group in rows.items()}
    report={s:{'examples':len(group),'max_prompt_tokens':max(len(e['prompt']) for e in group),
               'max_training_tokens':max(len(e['x']) for e in group),
               'max_target_tokens':max(sum(y!=-1 for y in e['y']) for e in group)} for s,group in examples.items()}
    identity=config_digest({'config':{k:v for k,v in config.items() if k not in ('name','data','teaching_data','tokenizer','max_steps','training_seconds')},
                            'data':{n:file_digest(data/n) for n in ('manifest.json','train.jsonl','dev.jsonl')},
                            'teaching':file_digest(teaching/'manifest.json'),
                            'source':{n:file_digest(ROOT/n) for n in SOURCE_FILES},
                            'runtime':{'python':platform.python_version(),'torch':__import__('torch').__version__}})
    return tokenizer,rows,examples,vocabulary,report,identity


def predict_rollout(model,rows,vocabulary,tokenizer,config,memory,label):
    calls=0
    def generate(items):
        nonlocal calls
        calls+=1
        encoded=[encode_prompt(t['id'],t['prompt_text'],tokenizer,config['model']['sequence_len'],config['max_new_tokens']) for t in items]
        return predict(model,encoded,tokenizer,config['max_new_tokens'],memory,f'{label}_step{calls}')
    return rollout(rows,vocabulary,generate)


def worker(config):
    import torch
    import train
    tokenizer,rows,examples,vocabulary,report,identity=preflight(config)
    if config.get('pipeline_smoke',False):
        for split in ('train','dev'):
            chosen=[]
            for category in sorted({r['category'] for r in rows[split]}):
                chosen.extend([i for i,r in enumerate(rows[split]) if r['category']==category][:4])
            rows[split]=[rows[split][i] for i in chosen]
            ids={r['id'] for r in rows[split]}
            examples[split]=[e for e in examples[split] if e['id'].rsplit(':',1)[0] in ids]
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
    memory=[]
    initial_rows=rows['dev'] if (ROOT/'resume.pt').exists() else rows['dev'][:16]
    initial=predict_rollout(model,initial_rows,vocabulary,tokenizer,config,memory,'initial')
    if (ROOT/'reference_predictions.json').exists():
        if initial!=json.loads((ROOT/'reference_predictions.json').read_text()):raise ValueError('Resume changed dev generations before updates')
        resume_verified=True
    memory.append(clear_phase_cache('after_initial_evaluation'))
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
        predictions[split]=predict_rollout(model,rows[split],vocabulary,tokenizer,config,memory,split)
        scores[split]=evaluate_rollout(rows[split],predictions[split],vocabulary)
        memory.append(clear_phase_cache('after_'+split+'_evaluation'))
    single_predictions=predict(model,examples['dev'],tokenizer,config['max_new_tokens'],memory,'gold_state_diagnostic')
    training_keys={t['transition_key'] for r in rows['train'] for t in transitions(r,vocabulary)}
    single_scores=evaluate_single([t for r in rows['dev'] for t in transitions(r,vocabulary)],single_predictions,vocabulary,training_keys)
    parameters=sum(p.numel() for p in model.parameters())
    del model
    memory.append(clear_phase_cache('after_model_release'))
    saved=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    restored=train.GPT(train.GPTConfig(**config['model'])).to('mps');restored.init_weights();restored.float()
    restored.load_state_dict(saved['model_state_dict'],strict=True)
    reloaded=predict_rollout(restored,rows['dev'][:16],vocabulary,tokenizer,config,memory,'reload')
    if any(predictions['dev'][k]!=v for k,v in reloaded.items()):raise ValueError('Checkpoint reload mismatch')
    del restored,saved
    memory.append(clear_phase_cache('after_reload_release'))
    gates={'training_pairs':scores['train']['pairs']['overall']['pair_accuracy']>=.95}
    for cat in config['success']:
        gates[cat]=scores['dev']['final_answer'][cat]['accuracy']>=.95 and scores['dev']['pairs'][cat]['pair_accuracy']>=.90
    trace_gates={cat:scores['dev']['state'][cat]['all_states_and_final_answer_correct']/scores['dev']['state'][cat]['count']>=.95 for cat in config['success']}
    result={'mode':'supervised_single_event','gold_state_diagnostic':single_scores,'trace_gates':trace_gates,'trace_gate_passed':all(trace_gates.values()),'steps_start':start_steps,'steps':steps,'updates_this_run':steps-start_steps,
            'training_seconds':elapsed,'supervised_tokens_total':supervised,'supervised_tokens_this_run':supervised-start_supervised,
            'parameters':parameters,'initial_evaluation_count':len(initial_rows),'evaluated_counts':{s:len(g) for s,g in rows.items()},'pipeline_smoke':config.get('pipeline_smoke',False),'identity':identity,'losses':losses,'scores':scores,'gates':gates,'stage_passed':all(gates.values()),
            'first_batch_ids':first_batch_ids,'next_batch_ids':next_ids,'resume_predictions_match':resume_verified,
            'reload_predictions_match':True,'reload_examples':len(reloaded),'memory_phases':memory,'preflight':report,
            'checkpoint_sha256':file_digest(ROOT/'training_checkpoint.pt'),'final_test_read':False}
    atomic_json(ROOT/'initial_predictions.json',initial)
    atomic_json(ROOT/'single_predictions.json',single_predictions)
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
    run=ROOT/'runs'/('tracking-transition-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for name in SOURCE_FILES:
        destination=run/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,destination)
    for folder,path,names in [('data',config['data'],('manifest.json','train.jsonl','dev.jsonl')),
                              ('teaching',config['teaching_data'],('manifest.json','train.transitions.jsonl')),
                              ('tokenizer',config['tokenizer'],('tokenizer.pkl',))]:
        (run/folder).mkdir()
        for name in names:shutil.copy2(ROOT/path/name,run/folder/name)
    if source:
        shutil.copy2(source/'training_checkpoint.pt',run/'resume.pt')
        shutil.copy2(source/'dev_predictions.json',run/'reference_predictions.json')
    atomic_json(run/'transition-config.json',dict(config,data='data',teaching_data='teaching',tokenizer='tokenizer'))
    metadata={'status':'running','original_config':config,'parent_run':source.name if source else None,
              'files_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()},'final_test_read':False}
    atomic_json(run/'run.json',metadata);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/train_tracking_transition.py'),'--worker','--config',str(run/'transition-config.json')],run,run/'run.log',config['training_seconds']+600)
    metadata.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        metadata['outputs_sha256']={name:file_digest(run/name) for name in ('training_checkpoint.pt','result.json','dev_predictions.json','train_predictions.json','initial_predictions.json','single_predictions.json')}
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
