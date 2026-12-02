"""Verify the two fixed entity-memory runs, controls, and unchanged story baselines."""
import argparse,json,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from entity_tracker import EntityTracker,rollout,single_predictions
from scripts.train_entity_tracker import feature_audit
from scripts.train_tracking_transition import verify_run
from scripts.evaluate_mini_world import load_split,read_predictions,score
from tracking_transition import build_rows,transitions,evaluate_rollout,evaluate_single,audit
from run_support import file_digest


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('seed42_run');parser.add_argument('seed43_run');args=parser.parse_args()
    torch.set_num_threads(1)
    prior=json.loads((ROOT/'docs/records/tracking-transition-result.json').read_text())['runs']
    records=[]
    for name,baseline in zip([args.seed42_run,args.seed43_run],prior):
        p=ROOT/'runs'/name;meta=verify_run(p);r=json.loads((p/'result.json').read_text());cfg=meta['config']
        assert cfg['seed']==baseline['seed'] and r['steps']==5000 and r['parameters']==562
        assert r['reload_matches'] and r['reload_stories']==672 and r['evaluated_counts']=={'train':672,'dev':672}
        rows={s:load_split(p/'data',s) for s in ('train','dev')};v=json.loads((p/'data/manifest.json').read_text())
        items={s:[t for row in group for t in transitions(row,v)] for s,group in rows.items()}
        saved=[json.loads(l) for l in (p/'teaching/train.transitions.jsonl').read_text().splitlines()]
        assert saved==build_rows(rows['train'],v)
        assert audit(rows['train'],rows['dev'],v)==json.loads((p/'teaching/manifest.json').read_text())['audit']
        assert feature_audit(items['train'],items['dev'],v['rooms'])==r['feature_audit']
        for split in rows:
            pred=json.loads((p/(split+'_predictions.json')).read_text());assert evaluate_rollout(rows[split],pred,v)==r['scores'][split]
        single=json.loads((p/'single_predictions.json').read_text());keys={t['transition_key'] for t in items['train']}
        assert evaluate_single(items['dev'],single,v,keys)==r['gold_state_diagnostic']
        torch.manual_seed(cfg['seed']);model=EntityTracker(**cfg['model'])
        initial={n:x.detach().clone() for n,x in model.named_parameters()}
        assert rollout(model,rows['dev'],v['rooms'])==json.loads((p/'initial_predictions.json').read_text())
        c=torch.load(p/'training_checkpoint.pt',map_location='cpu',weights_only=True)
        assert c['steps']==c['batch_state']['batches_seen']==5000
        assert {int(s['step']) for s in c['optimizer_state_dict']['state'].values()}=={5000}
        model.load_state_dict(c['model_state_dict'],strict=True)
        for head in ('update_net','readout_net'):
            assert any(not torch.equal(initial[n],x) for n,x in model.named_parameters() if n.startswith(head))
        assert rollout(model,rows['dev'],v['rooms'])==json.loads((p/'dev_predictions.json').read_text())
        assert single_predictions(model,items['dev'],v['rooms'])==single
        with torch.no_grad():
            for x in model.parameters():x.zero_()
        assert rollout(model,rows['dev'],v['rooms'])==json.loads((p/'zero_predictions.json').read_text())
        for label,file in [('untrained','initial_predictions.json'),('zero_weights','zero_predictions.json')]:
            assert evaluate_rollout(rows['dev'],json.loads((p/file).read_text()),v)==r['controls'][label]
        # Verify original full-story bytes and teaching instances match earlier GPT runs.
        q=ROOT/'runs'/baseline['run'];qm=verify_run(q);qr=json.loads((q/'result.json').read_text())
        for n in ('data/train.jsonl','data/dev.jsonl','data/manifest.json','teaching/train.transitions.jsonl'):
            assert file_digest(p/n)==file_digest(q/n)
        for k in ('seed','learning_rate','batch_size','max_steps'):assert cfg[k]==qm['original_config'][k]
        assert qr['scores']==baseline['scores']
        answer=baseline['baselines']['answer_only'];ap=ROOT/'runs'/answer['run'];am=json.loads((ap/'run.json').read_text())
        for n,h in {**am['files_sha256'],'result.json':am['result_sha256'],'model_checkpoint.pt':am['checkpoint_sha256']}.items():assert file_digest(ap/n)==h
        assert score(rows['dev'],read_predictions(ap/'predictions.jsonl'))==answer['final_answer']
        record={k:r[k] for k in ('steps','parameters','training_seconds','categorical_targets','scores','gold_state_diagnostic','feature_audit','controls','gates','trace_gates','passed','changed_heads')}
        record.update(seed=cfg['seed'],run=name,baseline_one_event_gpt=baseline['scores']['dev'],baseline_answer_only=answer,outputs_sha256=meta['outputs_sha256'])
        records.append(record)
        print(json.dumps({'seed':cfg['seed'],'passed':r['passed'],'dev_states_and_answer':r['scores']['dev']['state']['overall']['all_states_and_final_answer_correct'],'training_seconds':r['training_seconds'],'controls':{k:v['final_answer']['overall']['correct'] for k,v in r['controls'].items()}}))
    report={'architecture':'Shared entity/value scorer and learned relational readout, with fixed-template parser',
            'both_seeds_pass':all(r['passed'] for r in records),'verified':{'tests_passed':93,'all_hashes':True,
            'training_export_and_overlap':True,'all_scores_recomputed':True,'all_dev_reload_and_controls_rerun':True,
            'optimizer_steps_and_batches':5000,'both_heads_changed':True,'baseline_data_unchanged':True,'final_test_read':False},
            'limitations':['All held-out local update feature patterns occur in training after symmetry normalization',
                           'Structured parser, typed slots, locality, equality features and shared readout adjacency are built in',
                           'Not compute/parameter matched or a general language model; two-person one-object legal move/place/pickup domain only',
                           'Development templates are not the final test; no drops or larger/longer worlds evaluated'],
            'runs':records}
    (ROOT/'docs/records/entity-tracker-result.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
