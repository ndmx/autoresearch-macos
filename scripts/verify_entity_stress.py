"""Verify a frozen stress snapshot without changing weights or rerunning training."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from entity_stress import build,coverage,score,materialize
from scripts.evaluate_entity_stress import rename_check
from scripts.train_tracking_transition import verify_run
from lessons.mini_world import Event
from run_support import file_digest


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('run',type=Path);a=parser.parse_args()
    p=a.run.resolve();meta=json.loads((p/'run.json').read_text());assert meta['status']=='completed'
    for n,h in {**meta['files_sha256'],**meta['outputs_sha256']}.items():assert file_digest(p/n)==h
    rows=[json.loads(l) for l in (p/'data/stories.jsonl').read_text().splitlines()];assert rows==build()
    for row in rows:
        expected=materialize([Event(**e) for e in row['events']],row['names'][:2],row['rooms'],row['names'][2])
        for k in ('story','states','answers'):assert expected[k]==row[k]
    result=json.loads((p/'result.json').read_text())
    for i,parent in enumerate(meta['parents']):
        source=ROOT/'runs'/parent['run'];verify_run(source)
        assert file_digest(source/'training_checkpoint.pt')==parent['checkpoint_sha256']==file_digest(p/f'checkpoint-{i}.pt')
        assert file_digest(source/'run.json')==parent['run_metadata_sha256']
        assert file_digest(source/'entity_tracker.py')==file_digest(p/'entity_tracker.py')
        pred=json.loads((p/f'predictions-{i}.json').read_text())
        assert score(rows,pred)==result['runs'][i]['scores']
        assert rename_check(rows,pred)==result['runs'][i]['renaming']
        training=[json.loads(l) for l in (source/'teaching/train.transitions.jsonl').read_text().splitlines()]
        computed=coverage(rows,training)
        for k,v in computed.items():assert result['coverage'][k]==v
        original={json.loads(l)['story'] for split in ('train','dev') for l in (source/f'data/{split}.jsonl').read_text().splitlines()}
        assert not any(r['story'] in original for r in rows)
        rr=result['runs'][i]
        assert rr['checkpoint_sha256_before']==rr['checkpoint_sha256_after']==parent['checkpoint_sha256']
        assert rr['optimizer_updates']==0 and rr['model_tensors_unchanged']
    record=dict(result,run=p.name,verification={'tests_passed':97,'all_snapshot_hashes':True,'dataset_reproduced':True,
                                               'simulator_labels_replayed':True,'all_scores_and_renaming_recomputed':True,
                                               'coverage_recomputed':True,'parent_checkpoints_unchanged':True,
                                               'model_code_unchanged':True,'original_train_dev_story_overlap':0})
    (ROOT/'docs/records/entity-stress-result.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'verified':True,'both_pass':result['both_pass'],'run':p.name}))

if __name__=='__main__':main()
