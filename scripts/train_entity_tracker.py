"""Bounded CPU architecture pilot with immutable snapshots and learned controls."""
import argparse,json,platform,shutil,sys,time,uuid
from datetime import datetime,timezone
from pathlib import Path
import torch
from torch.nn import functional as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from entity_tracker import EntityTracker,training_tensors,rollout,single_predictions,update_features
from tracking_transition import transitions,build_rows,audit,evaluate_rollout,evaluate_single
from scripts.evaluate_mini_world import load_split
from scripts.train_tracking_transition import SOURCE_FILES as PRIOR_SOURCE_FILES
from training_continuation import StatefulBatches,capture
from run_support import atomic_json,atomic_checkpoint,file_digest,config_digest
SOURCE_FILES=list(dict.fromkeys(PRIOR_SOURCE_FILES+['entity_tracker.py','scripts/train_entity_tracker.py']))


def feature_signature(x):
    # Candidate and entity permutations are irrelevant to shared scoring.
    nodes=[]
    for row in x.tolist():
        valid=[v for v in row if not (v[0] and v[4])]
        nodes.append(tuple(sorted(tuple(v) for v in valid)))
    return tuple(sorted(nodes)),nodes


def feature_audit(training,development,rooms):
    train_full=set();train_nodes=set()
    for t in training:
        full,nodes=feature_signature(update_features(t['columns'],rooms,t['previous'],t['event']))
        train_full.add(full);train_nodes.update(nodes)
    result={'unique_training_feature_inputs':len(train_full),'unique_training_entity_inputs':len(train_nodes),'dev':{}}
    for category in ['overall']+sorted({t['category'] for t in development}):
        group=development if category=='overall' else [t for t in development if t['category']==category]
        full_seen=node_seen=0
        for t in group:
            full,nodes=feature_signature(update_features(t['columns'],rooms,t['previous'],t['event']))
            full_seen+=full in train_full;node_seen+=sum(n in train_nodes for n in nodes)
        result['dev'][category]={'transitions':len(group),'seen_feature_inputs':full_seen,
                                 'entity_inputs':len(group)*3,'seen_entity_inputs':node_seen}
    return result


def prepare(config):
    rows={s:load_split(ROOT/config['data'],s) for s in ('train','dev')}
    v=json.loads((ROOT/config['data']/'manifest.json').read_text())
    manifest=json.loads((ROOT/config['teaching_data']/'manifest.json').read_text())
    for n,h in manifest['source_sha256'].items():
        if file_digest(ROOT/config['data']/n)!=h:raise ValueError('Source data changed')
    for n,h in manifest['files_sha256'].items():
        if file_digest(ROOT/config['teaching_data']/n)!=h:raise ValueError('Teaching data changed')
    training=build_rows(rows['train'],v)
    saved=[json.loads(l) for l in (ROOT/config['teaching_data']/'train.transitions.jsonl').read_text().splitlines()]
    if training!=saved or audit(rows['train'],rows['dev'],v)!=manifest['audit']:raise ValueError('Teaching export/audit mismatch')
    if config.get('pipeline_smoke'):
        rows={s:[r for cat in sorted({r['category'] for r in group}) for r in [x for x in group if x['category']==cat][:4]] for s,group in rows.items()}
    items={s:[t for r in group for t in transitions(r,v)] for s,group in rows.items()}
    fa=feature_audit(items['train'],items['dev'],v['rooms'])
    return rows,items,v,fa


def worker(config):
    torch.set_num_threads(1);torch.manual_seed(config['seed'])
    rows,items,v,fa=prepare(config);rooms=v['rooms']
    model=EntityTracker(**config['model']);optimizer=torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=0.)
    initial_weights={k:t.detach().clone() for k,t in model.state_dict().items()}
    initial=rollout(model,rows['dev'],rooms)
    tensors=training_tensors(items['train'],rooms)
    examples=[{'id':t['id'],'index':i} for i,t in enumerate(items['train'])]
    batches=StatefulBatches(examples,config['batch_size'],config['seed'])
    losses=[];steps=0;labels=0;start=time.monotonic()
    while steps<config['max_steps'] and time.monotonic()-start<config['training_seconds']:
        selected=next(batches);idx=[t['index'] for t in selected]
        x,y,rx,answers=[t[idx] for t in tensors]
        optimizer.zero_grad(set_to_none=True)
        state_loss=F.cross_entropy(model.update_logits(x).flatten(0,1),y.flatten())
        answer_loss=F.cross_entropy(model.answer_logits(rx),answers)
        loss=state_loss+answer_loss
        if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);optimizer.step()
        steps+=1;labels+=4*len(idx)
        losses.append([float(state_loss.detach()),float(answer_loss.detach())])
        if steps%1000==0:print(json.dumps({'step':steps,'state_loss':losses[-1][0],'answer_loss':losses[-1][1]}),flush=True)
    elapsed=time.monotonic()-start
    if steps==0:raise ValueError('No updates')
    identity=config_digest({'config':config,'source':{n:file_digest(ROOT/n) for n in SOURCE_FILES},
                            'data':{n:file_digest(ROOT/config['data']/n) for n in ('train.jsonl','dev.jsonl','manifest.json')}})
    saved=capture(model,optimizer,batches,identity,steps,labels,'cpu')
    saved.update(model_config=config['model'],seed=config['seed'],label_unit='categorical_targets_not_text_tokens')
    atomic_checkpoint(ROOT/'training_checkpoint.pt',saved)
    predictions={s:rollout(model,group,rooms) for s,group in rows.items()}
    scores={s:evaluate_rollout(rows[s],p,v) for s,p in predictions.items()}
    single=single_predictions(model,items['dev'],rooms)
    keys={t['transition_key'] for t in items['train']}
    single_scores=evaluate_single(items['dev'],single,v,keys)
    restored=EntityTracker(**config['model'])
    reloaded=torch.load(ROOT/'training_checkpoint.pt',map_location='cpu',weights_only=True)
    restored.load_state_dict(reloaded['model_state_dict'],strict=True)
    if rollout(restored,rows['dev'],rooms)!=predictions['dev']:raise ValueError('Checkpoint reload differs')
    zero=EntityTracker(**config['model'])
    with torch.no_grad():
        for p in zero.parameters():p.zero_()
    zero_predictions=rollout(zero,rows['dev'],rooms)
    gates={'training_pairs':scores['train']['pairs']['overall']['pair_accuracy']>=.95}
    trace_gates={}
    for cat in ('heldout_roles','heldout_order','heldout_both'):
        gates[cat]=scores['dev']['final_answer'][cat]['accuracy']>=.95 and scores['dev']['pairs'][cat]['pair_accuracy']>=.90
        q=scores['dev']['state'][cat];trace_gates[cat]=q['all_states_and_final_answer_correct']/q['count']>=.95
    changed={head:any(not torch.equal(initial_weights[n],p.detach()) for n,p in model.named_parameters() if n.startswith(head)) for head in ('update_net','readout_net')}
    if not all(changed.values()):raise ValueError('A learned head did not change')
    result={'mode':'entity_memory','device':'cpu','steps':steps,'training_seconds':elapsed,'categorical_targets':labels,
            'parameters':sum(p.numel() for p in model.parameters()),'losses':losses,'scores':scores,
            'gold_state_diagnostic':single_scores,'feature_audit':fa,'gates':gates,'trace_gates':trace_gates,
            'passed':all(gates.values()) and all(trace_gates.values()),
            'controls':{'untrained':evaluate_rollout(rows['dev'],initial,v),'zero_weights':evaluate_rollout(rows['dev'],zero_predictions,v)},
            'changed_heads':changed,'reload_matches':True,'reload_stories':len(rows['dev']),
            'evaluated_counts':{s:len(g) for s,g in rows.items()},'identity':identity,
            'runtime':{'python':platform.python_version(),'torch':torch.__version__},'final_test_read':False}
    for name,value in [('result',result),('train_predictions',predictions['train']),('dev_predictions',predictions['dev']),
                       ('single_predictions',single),('initial_predictions',initial),('zero_predictions',zero_predictions)]:atomic_json(ROOT/(name+'.json'),value)
    print(json.dumps({k:result[k] for k in ('steps','parameters','training_seconds','gates','trace_gates','passed')}),flush=True)


def launch(config):
    from scripts.run_reconstructed import supervise
    prepare(config)
    run=ROOT/'runs'/('entity-tracker-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for n in SOURCE_FILES:
        dest=run/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,dest)
    for folder,path,names in [('data',config['data'],('manifest.json','train.jsonl','dev.jsonl')),
                              ('teaching',config['teaching_data'],('manifest.json','train.transitions.jsonl'))]:
        (run/folder).mkdir()
        for n in names:shutil.copy2(ROOT/path/n,run/folder/n)
    atomic_json(run/'config.json',dict(config,data='data',teaching_data='teaching'))
    meta={'status':'running','config':config,'files_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()},'final_test_read':False}
    atomic_json(run/'run.json',meta);print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/train_entity_tracker.py'),'--worker','--config',str(run/'config.json')],run,run/'run.log',config['training_seconds']+120)
    meta.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:meta['outputs_sha256']={n:file_digest(run/n) for n in ('training_checkpoint.pt','result.json','train_predictions.json','dev_predictions.json','single_predictions.json','initial_predictions.json','zero_predictions.json')}
    atomic_json(run/'run.json',meta)
    if code:raise SystemExit(code)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--config',type=Path,required=True);p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    config=json.loads(a.config.read_text())
    if a.worker:worker(config)
    elif a.check:print(json.dumps(prepare(config)[3],indent=2))
    else:launch(config)

if __name__=='__main__':main()
