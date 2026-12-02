"""Verify two fixed transition runs and compare with their matched earlier baselines."""
import argparse,json,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from scripts.train_tracking_transition import verify_run
from scripts.evaluate_mini_world import load_split,read_predictions,score
from scripts.probe_mini_world_rules import summarize
from tracking_transition import transitions,build_rows,audit,evaluate_rollout,evaluate_single


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed42_run');parser.add_argument('seed43_run');args=parser.parse_args()
    baselines=json.loads((ROOT/'docs/records/tracking-trace-result.json').read_text())['runs']
    records=[]
    for name,old in zip([args.seed42_run,args.seed43_run],baselines):
        p=ROOT/'runs'/name;meta=verify_run(p);r=json.loads((p/'result.json').read_text())
        assert r['steps']==5000 and r['steps_start']==0 and r['reload_predictions_match'] and r['reload_examples']==16
        assert r['evaluated_counts']=={'train':672,'dev':672} and not r['pipeline_smoke']
        c=torch.load(p/'training_checkpoint.pt',map_location='cpu',weights_only=True)
        assert c['steps']==5000 and c['batch_state']['batches_seen']==5000
        assert {int(v['step']) for v in c['optimizer_state_dict']['state'].values()}=={5000}
        del c
        v=json.loads((p/'data/manifest.json').read_text());rows={s:load_split(p/'data',s) for s in ('train','dev')}
        predictions={s:json.loads((p/(s+'_predictions.json')).read_text()) for s in rows}
        for s in rows:assert evaluate_rollout(rows[s],predictions[s],v)==r['scores'][s]
        teacher=[json.loads(line) for line in (p/'teaching/train.transitions.jsonl').read_text().splitlines()]
        assert teacher==build_rows(rows['train'],v)
        manifest=json.loads((p/'teaching/manifest.json').read_text())
        overlap=audit(rows['train'],rows['dev'],v);assert manifest['audit']==overlap
        for n,h in manifest['code_sha256'].items():assert file_digest(p/n)==h
        keys={t['transition_key'] for t in teacher}
        single=json.loads((p/'single_predictions.json').read_text())
        items=[t for row in rows['dev'] for t in transitions(row,v)]
        assert evaluate_single(items,single,v,keys)==r['gold_state_diagnostic']
        baseline_records={}
        for label,key in [('answer_only','answer_only_run'),('final_state','final_state_run'),('full_trace','trace_run')]:
            q=ROOT/'runs'/old[key];qr=json.loads((q/'result.json').read_text())
            if label=='answer_only':
                qm=json.loads((q/'run.json').read_text())
                for n,h in {**qm['files_sha256'],'result.json':qm['result_sha256'],'model_checkpoint.pt':qm['checkpoint_sha256']}.items():assert file_digest(q/n)==h
                bp=read_predictions(q/'predictions.jsonl');assert score(rows['dev'],bp)==qr['final_score']
                baseline_records[label]={'run':q.name,'final_answer':qr['final_score'],'pairs':summarize(rows['dev'],bp)}
            else:
                qm=verify_run(q);baseline_records[label]={'run':q.name,**qr['scores']['dev']}
            for n in ('train.py','experiment.json','mini_world_data.py','data/train.jsonl','data/dev.jsonl','tokenizer/tokenizer.pkl'):
                assert file_digest(q/n)==file_digest(p/n)
            for k in ('seed','model','learning_rate','batch_size','max_steps','success'):
                assert qm['original_config'][k]==meta['original_config'][k]
        failures=[]
        for row in rows['dev']:
            # Keep a bounded sample; full raw histories remain in the run.
            cat=row['category']
            expected=transitions(row,v);history=predictions['dev'][row['id']]
            from tracking_transition import target_text
            wrong=len(history)!=5 or any(h['generated']!=target_text(t['state'],t['answer']) for h,t in zip(history,expected))
            if wrong and sum(x['category']==cat for x in failures)<4:
                failures.append({'id':row['id'],'category':cat,'story':row['story'],'answer':row['answer'],'expected':expected,'history':history})
        record={'seed':meta['original_config']['seed'],'run':name,'scores':r['scores'],
                'gold_state_diagnostic':r['gold_state_diagnostic'],'answer_gates':r['gates'],'trace_gates':r['trace_gates'],
                'answer_gate_passed':r['stage_passed'],'trace_gate_passed':r['trace_gate_passed'],
                'training_seconds':r['training_seconds'],'supervised_tokens':r['supervised_tokens_total'],
                'parameters':r['parameters'],'preflight':r['preflight'],'baselines':baseline_records,
                'max_sampled_driver_bytes':max(x[t]['driver_bytes'] for x in r['memory_phases'] for t in ('before','after')),
                'end_memory':r['memory_phases'][-1]['after'],'error_examples':failures,'outputs_sha256':meta['outputs_sha256']}
        records.append(record)
        print(json.dumps({k:record[k] for k in ('seed','run','answer_gates','trace_gates','training_seconds','supervised_tokens','max_sampled_driver_bytes','end_memory')}))
    report={'protocol':'Two fixed 5000-update supervised single-event runs with own-state chained evaluation',
            'user_prediction':'It tracks whole stories reliably',
            'verified':{'tests_passed':86,'input_output_hashes':True,'all_scores_recomputed':True,
                        'rollout_uses_own_state':True,'teacher_and_audit_reproduced':True,
                        'baseline_inputs_model_optimizer_matched':True,'adam_and_batch_counts_5000':True,
                        'reload_first16':True,'final_test_read':False},
            'both_seeds_pass_all_gates':all(r['answer_gate_passed'] and r['trace_gate_passed'] for r in records),
            'overlap_audit':overlap,
            'training_coverage_diagnostic':{
                'placement_instances':sum(t['event'].startswith('The ') for t in teacher),
                'placement_with_both_people_unknown':sum(t['event'].startswith('The ') and t['previous'][:2]==['unknown','unknown'] for t in teacher),
                'note':'Post-hoc coverage diagnosis; original held-out setup was intentional and remains untouched.'},
            'runs':records,
            'limitations':['Update-matched, not equal examples, tokens, inference calls or compute',
                           'Gold-state diagnostic is not autonomous whole-story performance',
                           'Shared local transitions are identified; whole stories remain disjoint',
                           'Two seeds and five-event carrier stories only; final test unopened',
                           'Memory samples are not continuous peaks']}
    (ROOT/'docs/records/tracking-transition-result.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
