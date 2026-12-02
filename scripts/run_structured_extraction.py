"""Bounded structured extractor runs with immutable source and comparison evidence."""
import argparse
import json
import shutil
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from run_support import atomic_json, atomic_checkpoint, file_digest, config_digest
from scripts import run_curated_tracking as legacy
import curated_tracking as ct
import structured_extraction as se
BASELINES = {42:'extraction-language-20260925T142131Z-df5292', 43:'extraction-language-20260925T142345Z-dc9570'}


def verify_snapshot(path):
    meta = json.loads((path/'run.json').read_text())
    if meta['status'] != 'completed': raise ValueError('Incomplete snapshot')
    for name, digest in {**meta['files_sha256'], **meta['outputs_sha256']}.items():
        if file_digest(path/name) != digest: raise ValueError('Changed snapshot: '+name)
    return meta


def evaluate(model, rows, tokenizer, tracker):
    items = se.observations(rows, tokenizer)
    extracted = se.predict(model, items, tokenizer.get_bos_token_id())
    answers, histories, failures = ct.hybrid_rollout(tracker, rows, extracted)
    return answers, dict(extracted=extracted, histories=histories, failures=failures,
                         fields=se.field_scores(rows, extracted))


def comparison(rows, predictions, baseline):
    primary = [r for r in rows if not r['category'].startswith('old_')]
    unseen = [r for r in rows if r['category'] in ('syntax','lexical','both_new')]
    score = lambda group, p: ct.score(group, {r['id']:p[r['id']] for r in group})
    new, old = score(primary, predictions), score(primary, baseline)
    nu, ou = score(unseen, predictions), score(unseen, baseline)
    delta = nu['overall']['accuracy'] - ou['overall']['accuracy']
    return dict(primary=new, baseline_primary=old, unseen=nu, baseline_unseen=ou,
                unseen_improvement=delta,
                improvement_passed=delta >= .05 and all(nu[c]['accuracy'] >= ou[c]['accuracy'] for c in nu if c!='overall'),
                reliability_passed=all(s['accuracy']>=.95 and s['pair_accuracy']>=.9 for c,s in new.items() if c!='overall'))


def worker(config):
    import torch
    from prepare import Tokenizer
    from training_continuation import StatefulBatches, capture
    from mini_world_memory import clear_phase_cache
    torch.set_num_threads(4); torch.manual_seed(config['seed'])
    rows = {s:legacy.read_rows(ROOT/'data'/(s+'.jsonl')) for s in ('train','dev')}
    if config['smoke']:
        rows['train'] = rows['train'][:16]
        rows['dev'] = [r for c in sorted({r['category'] for r in rows['dev']}) for r in [x for x in rows['dev'] if x['category']==c][:2]]
    tokenizer = Tokenizer.from_directory(str(ROOT/'tokenizer'))
    if file_digest(ROOT/'tokenizer/tokenizer.pkl') != legacy.TOKEN_HASH: raise ValueError('Tokenizer differs')
    examples = se.training_items(rows['train'], tokenizer)
    model = se.StructuredExtractor(legacy.MODEL).to('mps')
    initial_weight = model.transformer.wte.weight.detach().cpu().clone()
    optimizer = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=0.)
    batches = StatefulBatches(examples, 16, config['seed'])
    tracker = legacy.load_tracker(); tracker_before = {k:v.clone() for k,v in tracker.state_dict().items()}
    initial, initial_details = evaluate(model, rows['dev'][:2], tokenizer, tracker)
    memory = [clear_phase_cache('before_training')]
    steps = 0; labels_seen = 0; event_occurrences = 0; losses = []
    torch.mps.synchronize(); start = time.monotonic()
    while steps < config['steps'] and time.monotonic()-start < config['seconds']:
        model.train(); selected = next(batches)
        inputs = se.batch(selected, tokenizer.get_bos_token_id(), 'mps')
        labels = torch.tensor([i['label'] for i in selected], device='mps')
        optimizer.zero_grad(set_to_none=True)
        loss = se.loss(model(*inputs), labels)
        if not torch.isfinite(loss): raise ValueError('Nonfinite loss')
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True); optimizer.step()
        torch.mps.synchronize(); steps += 1; labels_seen += 3*len(selected); event_occurrences += len(selected)
        losses.append(loss.item())
        if steps%200==0: print(json.dumps(dict(step=steps, seconds=time.monotonic()-start, loss=losses[-1])), flush=True)
    elapsed = time.monotonic()-start
    optimizer.zero_grad(set_to_none=True)
    saved = capture(model, optimizer, batches, config_digest(config), steps, labels_seen, 'mps')
    # capture's legacy field is named supervised_tokens; these are categorical labels.
    saved.update(model_config=legacy.MODEL, supervision_unit='categorical_label', event_occurrences=event_occurrences)
    atomic_checkpoint(ROOT/'training_checkpoint.pt', saved)
    del saved, optimizer, batches, inputs, labels, loss, selected
    memory.append(clear_phase_cache('after_training'))
    predictions, details = evaluate(model, rows['dev'], tokenizer, tracker)
    training_predictions, training_details = evaluate(model, rows['train'], tokenizer, tracker)
    saved = torch.load(ROOT/'training_checkpoint.pt', map_location='cpu', weights_only=True)
    model.load_state_dict(saved['model_state_dict']); del saved
    reloaded, reload_details = evaluate(model, rows['dev'], tokenizer, tracker)
    if reloaded != predictions or reload_details != details: raise ValueError('Full reload mismatch')
    if any(not torch.equal(tracker_before[k],v) for k,v in tracker.state_dict().items()): raise ValueError('Tracker changed')
    changed = not torch.equal(initial_weight, model.transformer.wte.weight.detach().cpu())
    if not changed: raise ValueError('No weight update')
    baseline = json.loads((ROOT/'baseline_predictions.json').read_text())
    result = dict(config=config, parameters=sum(p.numel() for p in model.parameters()), steps=steps,
                  training_seconds=elapsed, supervised_labels=labels_seen, event_occurrences=event_occurrences,
                  training_examples=len(examples), losses=losses, scores=ct.score(rows['dev'],predictions),
                  training_scores=ct.score(rows['train'],training_predictions),
                  comparison=comparison(rows['dev'],predictions,baseline),
                  weights_changed=changed, full_reload_matches=True, final_test_read=False)
    for name, data in [('predictions',predictions),('details',details),('train_predictions',training_predictions),
                       ('train_details',training_details),('initial_predictions',initial),('initial_details',initial_details)]:
        atomic_json(ROOT/(name+'.json'), data)
    del model
    memory.append(clear_phase_cache('after_model_release')); result['memory'] = memory
    atomic_json(ROOT/'result.json',result)
    print(json.dumps({k:result[k] for k in ('parameters','steps','training_seconds','comparison')}),flush=True)


def launch(seed, smoke):
    from scripts.run_reconstructed import supervise
    from scripts.run_extraction_language import prepare
    data = prepare(); baseline = ROOT/'runs'/BASELINES[seed]; meta = verify_snapshot(baseline)
    for name in ('train.py','prepare.py','curated_tracking.py','entity_tracker.py','extraction_language.py','training_continuation.py'):
        if file_digest(ROOT/name) != file_digest(baseline/name): raise ValueError('Changed common source: '+name)
    for split in ('train','dev'):
        if file_digest(data/(split+'.jsonl')) != file_digest(baseline/'data'/(split+'.jsonl')): raise ValueError('Data differs')
    run = ROOT/'runs'/('structured-extraction-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]); run.mkdir()
    for name in meta['files_sha256']:
        if name=='config.json' or name.startswith('baseline'): continue
        target=run/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(baseline/name,target)
    for name in ('structured_extraction.py','scripts/run_structured_extraction.py','docs/STRUCTURED_EXTRACTION.md'):
        target=run/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(ROOT/name,target)
    for source, target in [('predictions.json','baseline_predictions.json'),('details.json','baseline_details.json')]:
        shutil.copy2(baseline/source,run/target)
    config=dict(seed=seed,smoke=smoke,steps=20 if smoke else 2000,seconds=30 if smoke else 180)
    atomic_json(run/'config.json',config)
    record=dict(status='running',baseline=baseline.name,baseline_run_sha256=file_digest(baseline/'run.json'),config=config,
                files_sha256={str(p.relative_to(run)):file_digest(p) for p in run.rglob('*') if p.is_file()})
    atomic_json(run/'run.json',record); print('Run:',run,flush=True)
    code,stopped,timed_out=supervise([sys.executable,'-u',str(run/'scripts/run_structured_extraction.py'),'--worker'],run,run/'run.log',config['seconds']+600)
    record.update(status='timed_out' if timed_out else 'interrupted' if stopped else 'completed' if code==0 else 'failed',exit_code=code)
    if code==0:
        record['outputs_sha256']={n:file_digest(run/n) for n in ('result.json','training_checkpoint.pt','predictions.json','details.json','train_predictions.json','train_details.json','initial_predictions.json','initial_details.json')}
    if file_digest(baseline/'run.json')!=record['baseline_run_sha256']: raise ValueError('Baseline mutated')
    verify_snapshot(baseline); atomic_json(run/'run.json',record)
    if code: raise SystemExit(code)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,choices=[42,43],default=42)
    p.add_argument('--smoke',action='store_true'); p.add_argument('--worker',action='store_true'); p.add_argument('--check',action='store_true'); a=p.parse_args()
    if a.worker: worker(json.loads((ROOT/'config.json').read_text()))
    elif a.check:
        from scripts.run_extraction_language import prepare
        from prepare import Tokenizer
        data=prepare(); tokenizer=Tokenizer.from_directory(str(ROOT/legacy.TOKENIZER))
        items=se.training_items(legacy.read_rows(data/'train.jsonl'),tokenizer)
        print(json.dumps(dict(events=len(items),max_tokens=max(len(i['prompt']) for i in items),parameters=sum(p.numel() for p in se.StructuredExtractor(legacy.MODEL).parameters()))))
    else: launch(a.seed,a.smoke)
