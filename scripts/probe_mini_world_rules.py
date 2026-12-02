"""Single-event rule probes with simulator labels, pair accuracy, and shortcut baselines."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_support import atomic_json, file_digest


def build_pairs(vocabulary):
    from itertools import permutations
    from lessons.mini_world import Event, World
    rows=[]
    reserved={tuple(pair) for pair in vocabulary['reserved_pickup_pairs'].values()}
    for person in vocabulary['people']:
        for obj in vocabulary['objects']:
            if (person,obj) in reserved: continue
            for other in vocabulary['people']:
                if other==person: continue
                for start,end in permutations(vocabulary['rooms'],2):
                    third=next(r for r in vocabulary['rooms'] if r not in (start,end))
                    common=[Event('move',person,start),Event('place',obj,start),
                            Event('pick_up',person,obj),Event('move',other,start)]
                    for family in ('carrier_move','drop_vs_carry'):
                        pair_id=hashlib.sha256(json.dumps([person,obj,other,start,end,family]).encode()).hexdigest()
                        for variant in (0,1):
                            if family=='carrier_move':
                                events=common+[Event('move',person if variant else other,end),Event('move',other,third)]
                            else:
                                events=common+[Event('drop',person,obj) if variant==0 else Event('move',other,end),
                                               Event('move',person,end),Event('move',other,third)]
                            world=World(people=tuple(vocabulary['people']),rooms=tuple(vocabulary['rooms']),objects=tuple(vocabulary['objects']))
                            observations=[world.apply(e) for e in events]
                            answer=world.location(obj)
                            assert answer==(start if variant==0 else end)
                            rows.append({'id':pair_id+':'+str(variant),'pair_id':pair_id,'variant':variant,'category':family,
                                         'story':'\n'.join(observations),'question':f'Where is the {obj}?','answer':answer,
                                         'events':[{'action':e.action,'subject':e.subject,'target':e.target} for e in events],
                                         'initial_room':start,'last_room':third,'carrier_final_room':world.location(person)})
    return rows


def summarize(rows,predictions):
    summaries={}
    for category in ['overall']+sorted({r['category'] for r in rows}):
        group=rows if category=='overall' else [r for r in rows if r['category']==category]
        pairs={}
        for row in group:pairs.setdefault(row['pair_id'],[]).append(row)
        assert all(len(pair)==2 and pair[0]['answer']!=pair[1]['answer'] for pair in pairs.values())
        both=sum(all(predictions[r['id']]==r['answer'] for r in pair) for pair in pairs.values())
        summaries[category]={'stories':len(group),'pairs':len(pairs),'correct':sum(predictions[r['id']]==r['answer'] for r in group),
                             'both_correct':both,'pair_accuracy':both/len(pairs),
                             'changed_answer':sum(predictions[pair[0]['id']]!=predictions[pair[1]['id']] for pair in pairs.values()),
                             'answer_counts':dict(Counter(r['answer'] for r in group)),
                             'prediction_counts':dict(Counter(predictions[r['id']] for r in group))}
    return summaries


def worker():
    import torch
    import train
    from prepare import Tokenizer
    from mini_world_data import encode_example,generate_answers
    from mini_world_memory import clear_phase_cache
    from scripts.evaluate_mini_world import load_split
    metadata=json.loads((ROOT/'diagnostic.json').read_text())
    for name,h in metadata['inputs_sha256'].items():
        if file_digest(ROOT/name)!=h:raise ValueError(f'Input changed: {name}')
    config=json.loads((ROOT/'mini-world-config.json').read_text())
    vocabulary=json.loads((ROOT/'data/manifest.json').read_text())
    fit=metadata.get('training_fit',False)
    all_rows=([r for r in load_split(ROOT/'data','train') if 'pair_id' in r]
              if fit else build_pairs(vocabulary))
    training={(r['story'],r['question']) for r in load_split(ROOT/'data','train')}
    overlapping=set() if fit else {r['pair_id'] for r in all_rows if (r['story'],r['question']) in training}
    rows=[r for r in all_rows if r['pair_id'] not in overlapping]
    assert len({(r['story'],r['question']) for r in rows})==len(rows)
    assert rows
    tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    train.SOFTCAP=15.;train.LABEL_SMOOTHING=0.
    torch.set_num_threads(4)
    saved=torch.load(ROOT/'model_checkpoint.pt',map_location='cpu',weights_only=True)
    model=train.GPT(train.GPTConfig(**saved['model_config'])).to('mps')
    model.init_weights();model.float();model.load_state_dict(saved['model_state_dict'],strict=True)
    examples=[encode_example(r,tokenizer,config['model']['sequence_len'],config['max_new_tokens']) for r in rows]
    predictions={};memory=[]
    for category in ('carrier_move','drop_vs_carry'):
        subset=[e for e,r in zip(examples,rows) if r['category']==category]
        predictions.update(generate_answers(model,subset,tokenizer,'mps',config['max_new_tokens']))
        memory.append(clear_phase_cache(category))
        print('Completed '+category,flush=True)
    baselines={} if fit else {name:summarize(rows,{r['id']:r[field] if field else 'hall' for r in rows})
               for name,field in [('always_hall',None),('first_room','initial_room'),('last_room','last_room'),('carrier_final_room_ignoring_drop','carrier_final_room')]}
    result={'evaluation_kind':'training_fit_not_generalization' if fit else 'unseen_rule_probes',
            'model':summarize(rows,predictions),'baselines':baselines,
            'independent_uniform_room_guess_expected_pair_accuracy':1/9,
            'uniform_distinct_room_pair_guess_expected_pair_accuracy':1/6,
            'excluded_training_overlap_pairs':len(overlapping),'memory':memory,'final_test_read':False,
            'max_prompt_tokens':max(len(e['prompt']) for e in examples),
            'limitations':['Synthetic exploratory diagnostics, not untouched final test',
                           'Templates share names/events; pairs are correlated, not independent statistical trials',
                           'Above guessing does not exclude other shortcuts or establish general reasoning']}
    atomic_json(ROOT/'examples.json',[dict(r,predicted=predictions[r['id']]) for r in rows])
    atomic_json(ROOT/'result.json',result)
    print(json.dumps(result['model']),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-run',type=Path)
    parser.add_argument('--training-fit',action='store_true',help='Score seen training pairs; never label this generalization')
    parser.add_argument('--worker',action='store_true')
    args=parser.parse_args()
    if args.worker: worker();return
    if not args.source_run: parser.error('--source-run required')
    source=args.source_run.resolve();metadata=json.loads((source/'run.json').read_text())
    if metadata['status']!='completed': raise ValueError('Requires completed run')
    inputs=dict(metadata['files_sha256'],**{'model_checkpoint.pt':metadata['checkpoint_sha256'],
                                          'predictions.jsonl':file_digest(source/'predictions.jsonl')})
    for name,h in inputs.items():
        if file_digest(source/name)!=h:raise ValueError(f'Bad source: {name}')
    run=ROOT/'runs'/(('mini-world-fit-' if args.training_fit else 'mini-world-rules-')+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for name in inputs:
        destination=run/('reference_predictions.jsonl' if name=='predictions.jsonl' else name)
        destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/name,destination)
    for name in ('scripts/probe_mini_world_rules.py','scripts/run_reconstructed.py','lessons/mini_world.py','mini_world_memory.py'):
        destination=run/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,destination)
    record={'status':'running','training_fit':args.training_fit,'source_run':source.name,'budget_seconds':180,
            'protocol':('Seen training pairs only; measure fit, not generalization; no training' if args.training_fit else 'Exhaustive familiar pickup pairs, other actors, ordered room pairs; carrier-move and drop/carry; one changed event per pair, same length, unrelated final room; simulator labels; exclude exact training overlaps; pair accuracy and shortcut baselines; no training'),
            'inputs_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()}}
    atomic_json(run/'diagnostic.json',record);print('Diagnostic:',run,flush=True)
    from scripts.run_reconstructed import supervise
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/probe_mini_world_rules.py'),'--worker'],run,run/'diagnostic.log',180)
    record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        record.update(result_sha256=file_digest(run/'result.json'),examples_sha256=file_digest(run/'examples.json'))
    atomic_json(run/'diagnostic.json',record)
    raise SystemExit(code)


if __name__=='__main__': main()
