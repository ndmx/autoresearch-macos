"""Simulator-checked paired development diagnostics; no training or final-test access."""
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


def transform(row, vocabulary, variant):
    from lessons.mini_world import Event, World
    def replay(events):
        world = World(people=tuple(vocabulary['people']), rooms=tuple(vocabulary['rooms']),
                      objects=tuple(vocabulary['objects']))
        observations = [world.apply(Event(**e)) for e in events]
        return world, observations
    original, _ = replay(row['events'])
    query = row['query_object']
    events = row['events']
    if variant == 'compact':
        actors = {e['subject'] for e in events if e['action'] in ('pick_up','drop') and e['target']==query}
        events = [e for e in events if (e['action']=='move' and e['subject'] in actors)
                  or (e['action']=='place' and e['subject']==query)
                  or (e['action'] in ('pick_up','drop') and e['target']==query)]
    elif variant in ('prefix_16','suffix_16'):
        actor = next(p for p in vocabulary['people'] if p != original.holders.get(query))
        # Same deterministic distractor sequence for prefix and suffix comparison.
        distractors = [{'action':'move','subject':actor,'target':vocabulary['rooms'][i % len(vocabulary['rooms'])]}
                       for i in range(16)]
        events = distractors + events if variant == 'prefix_16' else events + distractors
    elif variant != 'original':
        raise ValueError('Unknown variant')
    world, observations = replay(events)
    if world.location(query) != row['answer']:
        raise ValueError('Transformation changed ground truth')
    return dict(row, id=hashlib.sha256((row['id']+':'+variant).encode()).hexdigest(),
                source_id=row['id'], variant=variant, events=events, story='\n'.join(observations))


def worker():
    import torch
    import train
    from prepare import Tokenizer
    from mini_world_data import encode_example, generate_answers
    from mini_world_memory import clear_phase_cache
    from scripts.evaluate_mini_world import load_split, read_predictions
    metadata=json.loads((ROOT/'diagnostic.json').read_text())
    for name,h in metadata['inputs_sha256'].items():
        if file_digest(ROOT/name)!=h: raise ValueError(f'Input changed: {name}')
    config=json.loads((ROOT/'mini-world-config.json').read_text())
    vocabulary=json.loads((ROOT/'data/manifest.json').read_text())
    source=[r for r in load_split(ROOT/'data','dev') if r['category'] in ('familiar','long')]
    tokenizer=Tokenizer.from_directory(str(ROOT/'tokenizer'))
    train.SOFTCAP=15.;train.LABEL_SMOOTHING=0.
    torch.set_num_threads(4)
    saved=torch.load(ROOT/'model_checkpoint.pt',map_location='cpu',weights_only=True)
    model=train.GPT(train.GPTConfig(**saved['model_config'])).to('mps')
    model.init_weights();model.float();model.load_state_dict(saved['model_state_dict'],strict=True)
    reference=read_predictions(ROOT/'reference_predictions.jsonl')
    records=[];memory=[];summaries={}
    for variant in ('original','compact','prefix_16','suffix_16'):
        rows=[transform(r,vocabulary,variant) for r in source]
        examples=[encode_example(r,tokenizer,config['model']['sequence_len'],config['max_new_tokens']) for r in rows]
        predictions=generate_answers(model,examples,tokenizer,'mps',config['max_new_tokens'])
        for row,example in zip(rows,examples):
            predicted=predictions[row['id']]
            if variant=='original' and predicted!=reference[row['source_id']]:
                raise ValueError('Original checkpoint replay differs')
            records.append({**row,'predicted':predicted,'prompt_tokens':len(example['prompt'])})
        summaries[variant]={}
        for category in ('familiar','long'):
            group=[r for r in records if r['variant']==variant and r['category']==category]
            summaries[variant][category]={'correct':sum(r['predicted']==r['answer'] for r in group),
                    'total':len(group),'predictions':dict(Counter(r['predicted'] for r in group)),
                    'min_prompt_tokens':min(r['prompt_tokens'] for r in group),'max_prompt_tokens':max(r['prompt_tokens'] for r in group),
                    'changed_from_original':sum(r['predicted']!=reference[r['source_id']] for r in group),
                    'original_correct_now_wrong':sum(reference[r['source_id']]==r['answer'] and r['predicted']!=r['answer'] for r in group),
                    'original_wrong_now_correct':sum(reference[r['source_id']]!=r['answer'] and r['predicted']==r['answer'] for r in group)}
        memory.append(clear_phase_cache(variant))
        print(json.dumps({'variant':variant,'scores':summaries[variant]}),flush=True)
    atomic_json(ROOT/'examples.json',records)
    atomic_json(ROOT/'result.json',{'summary':summaries,'memory':memory,'examples':len(records),
                'original_predictions_verified':True,'simulator_labels_unchanged':True,'final_test_read':False,
                'limitations':['Paired development diagnostics, not an independent test or proof of a cognitive mechanism',
                               'Compact transformation removes other objects and unused actors but retains all moves by query handlers',
                               'Padding uses repeated fixed-template moves and changes content as well as length',
                               'Suffix actor never holds queried object at end; prefix placements may set otherwise unmentioned initial states']})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-run',type=Path)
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
    run=ROOT/'runs'/('mini-world-behavior-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for name in inputs:
        destination=run/('reference_predictions.jsonl' if name=='predictions.jsonl' else name)
        destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/name,destination)
    for name in ('scripts/diagnose_mini_world.py','scripts/run_reconstructed.py','lessons/mini_world.py','mini_world_memory.py'):
        destination=run/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,destination)
    record={'status':'running','source_run':source.name,'budget_seconds':180,
            'protocol':'All 100 familiar and 100 long dev stories; original, compact, 16-move prefix, 16-move suffix; fixed checkpoint; simulator invariance required; no training',
            'inputs_sha256':{str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()}}
    atomic_json(run/'diagnostic.json',record);print('Diagnostic:',run,flush=True)
    from scripts.run_reconstructed import supervise
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/diagnose_mini_world.py'),'--worker'],run,run/'diagnostic.log',180)
    record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        record.update(result_sha256=file_digest(run/'result.json'),examples_sha256=file_digest(run/'examples.json'))
    atomic_json(run/'diagnostic.json',record)
    raise SystemExit(code)


if __name__=='__main__': main()
