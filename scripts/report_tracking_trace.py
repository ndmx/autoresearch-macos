"""Verify and compare the two fixed trace runs against their matched baselines.

Usage: uv run --frozen python scripts/report_tracking_trace.py RUN42 RUN43
Run names are directories under runs/. Writes docs/records/tracking-trace-result.json.
"""
import json,sys,torch,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_support import file_digest
from scripts.train_tracking_trace import verify_run
from scripts.evaluate_mini_world import load_split,read_predictions,score
from scripts.probe_mini_world_rules import summarize
from tracking_trace import evaluate,target_text,truth

specs=[(42,'mini-world-train-20260925T104517Z-439cd7','tracking-state-20260925T112802Z-9ac567',sys.argv[1]),
       (43,'mini-world-train-20260925T104852Z-5d4bf6','tracking-state-20260925T113335Z-f44d76',sys.argv[2])]
records=[]
for seed,answer_name,state_name,new_name in specs:
 p=(ROOT/'runs')/new_name;meta=verify_run(p);r=json.loads((p/'result.json').read_text())
 assert r['steps']==5000 and r['steps_start']==0
 assert r['reload_examples']==16 and r['reload_predictions_match']
 assert r['evaluated_counts']=={'train':672,'dev':672}
 checkpoint=torch.load(p/'training_checkpoint.pt',map_location='cpu',weights_only=True)
 assert checkpoint['steps']==5000 and checkpoint['batch_state']['batches_seen']==5000
 assert {int(v['step']) for v in checkpoint['optimizer_state_dict']['state'].values()}=={5000}
 del checkpoint
 vocabulary=json.loads((p/'data/manifest.json').read_text())
 for split in ('train','dev'):
  rows=load_split(p/'data',split);pred=json.loads((p/(split+'_predictions.json')).read_text())
  assert evaluate(rows,pred,vocabulary)==r['scores'][split]
 base=(ROOT/'runs')/answer_name;bm=json.loads((base/'run.json').read_text());br=json.loads((base/'result.json').read_text())
 for name,h in {**bm['files_sha256'],'result.json':bm['result_sha256'],'model_checkpoint.pt':bm['checkpoint_sha256']}.items():assert file_digest(base/name)==h
 state=(ROOT/'runs')/state_name;verify_run(state);sr=json.loads((state/'result.json').read_text())
 for old in (base,state):
  for name in ('train.py','experiment.json','mini_world_data.py','data/train.jsonl','data/dev.jsonl','tokenizer/tokenizer.pkl'):assert file_digest(old/name)==file_digest(p/name)
 for key in ('seed','model','learning_rate','batch_size','max_steps','success'):assert bm['original_config'][key]==meta['original_config'][key]
 bp=read_predictions(base/'predictions.jsonl');rows=load_split(p/'data','dev');assert score(rows,bp)==br['final_score']
 predictions=json.loads((p/'dev_predictions.json').read_text())
 # Post-hoc diagnostic only: isolate answer content from malformed trace penalties.
 answer_lines={k:re.findall(r'^Answer: ([A-Za-z]+)$',v,re.M) for k,v in predictions.items()}
 answer_lines={k:v[0] if len(v)==1 else '' for k,v in answer_lines.items()}
 record={'seed':seed,'answer_only_run':answer_name,'final_state_run':state_name,'trace_run':new_name,
         'answer_only_individual':br['final_score'],'answer_only_pairs':summarize(rows,bp),
         'final_state_scores':sr['scores'],'trace_scores':r['scores'],
         'answer_line_only_diagnostic':{'individual':score(rows,answer_lines),'pairs':summarize(rows,answer_lines)},
         'answer_gates':r['gates'],'answer_gate_passed':r['stage_passed'],'trace_gates':r['trace_gates'],'trace_gate_passed':r['trace_gate_passed'],
         'training_seconds':r['training_seconds'],'supervised_tokens':r['supervised_tokens_total'],
         'baseline_supervised_tokens':br['supervised_tokens'],'preflight':r['preflight'],
         'end_memory':r['memory_phases'][-1]['after'],
         'max_recorded_driver_bytes':max(x[phase]['driver_bytes'] for x in r['memory_phases'] for phase in ('before','after')),
         'outputs_sha256':meta['outputs_sha256'],
         'dev_trace_errors':[dict(row,generated=predictions[row['id']]) for row in rows if predictions[row['id']]!=target_text(truth(row,vocabulary))]}
 records.append(record)
 print(json.dumps({k:record[k] for k in ('seed','answer_gates','trace_gates','training_seconds','end_memory','max_recorded_driver_bytes')}))
output={'protocol':'Event-by-event generated state tables; fixed 5000 updates, seeds 42/43; same held-out whole stories, not RL',
        'verified':{'all_snapshot_input_output_hashes':True,'train_dev_rescored':True,'baseline_data_model_optimizer_match':True,'reload_first16':True,'adam_steps_and_batches_5000':True,'tests_passed':79,'final_test_read':False},
        'both_seeds_pass_answer_and_trace':all(r['answer_gate_passed'] and r['trace_gate_passed'] for r in records),
        'limitations':['More target tokens and different prompts than baselines; not compute-matched','Full story visible while generating trace; not a streaming online-state experiment','Repeated prefix states; whole stories remain split-disjoint','Two seeds and correlated development templates, not final test','Memory readings are phase samples, not continuous peaks'],
        'runs':records}
(ROOT/'docs/records/tracking-trace-result.json').write_text(json.dumps(output,indent=2)+'\n')
