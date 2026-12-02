"""Bounded frozen decoding comparison with full replay and immutable provenance."""
import argparse
from datetime import datetime,timezone
import gc
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import time
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--replay');a=ap.parse_args()
    import torch
    import train
    from prepare import Tokenizer
    from story_decoding import generate,repetition
    from scripts.run_language_comparison import digest_state
    torch.set_num_threads(4)
    if a.replay:
        run=Path(a.replay).resolve();meta=json.loads((run/'run.json').read_text());assert meta['status']=='completed'
        for name,h in meta['outputs_sha256'].items():assert file_digest(run/name)==h,name
        cfg=json.loads((run/'source/config.json').read_text())
    else:
        cfg=json.loads((ROOT/'experiments/story-decoding-v1.json').read_text())
        parent=ROOT/'runs'/cfg['parent'];pm=json.loads((parent/'run.json').read_text());assert pm['status']=='completed'
        count=0
        for mapping,base in ((pm['inputs_sha256'],Path('/')),(pm['source_sha256'],parent),(pm['outputs_sha256'],parent)):
            for name,h in mapping.items():assert file_digest(base/name)==h,name;count+=1
        run=ROOT/'runs'/('story-decoding-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);(run/'source/scripts').mkdir(parents=True)
        sources=list(ROOT.glob('*.py'))+[ROOT/'scripts/run_story_decoding.py',ROOT/'scripts/run_language_comparison.py']
        for f in sources:shutil.copy2(f,run/'source'/f.relative_to(ROOT))
        shutil.copy2(ROOT/'experiments/story-decoding-v1.json',run/'source/config.json');shutil.copy2(ROOT/'docs/STORY_DECODING.md',run/'source/protocol.md')
        inputs={str(ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl'):file_digest(ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl')}
        for seed in cfg['model_seeds']:
            for name in ('checkpoint-1024.pt','evaluation-1024.json'):
                f=parent/f'large-{seed}'/name;inputs[str(f)]=file_digest(f)
        normalize=lambda s:' '.join(re.findall(r'[a-z]+',s.lower()))
        prompts=[normalize(p) for p in cfg['prompts']];overlap=[];checked=0
        for corpus in ('small-language-curriculum-v1','story-scale-v1'):
            for split in ('train','validation'):
                f=ROOT/'data'/corpus/(split+'.jsonl');inputs[str(f)]=file_digest(f)
                for line in f.open():
                    r=json.loads(line)
                    if r['group']!='stories':continue
                    checked+=1;text=normalize(r['text'])
                    for i,p in enumerate(prompts):
                        if p in text:overlap.append(dict(corpus=corpus,split=split,prompt_index=i,id=r['id']))
        assert not overlap,overlap
        meta=dict(status='running',parent_hashes_verified=count,inputs_sha256=inputs,current_source_sha256={str(f):file_digest(f) for f in sources},source_sha256={str(f.relative_to(run)):file_digest(f) for f in (run/'source').rglob('*') if f.is_file()},prompt_overlap=dict(checked_stories=checked,exact_normalized_substring_matches=overlap),prediction='Reduce repetition, but leave story-logic errors',python=sys.version,torch=torch.__version__)
        atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    for mapping,base in ((meta['inputs_sha256'],Path('/')),(meta['current_source_sha256'],Path('/')),(meta['source_sha256'],run)):
        for name,h in mapping.items():assert file_digest(base/name)==h,name
    tokenizer=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'));rows=[];memory=[];fingerprints={};started=time.monotonic()
    def sample(phase):
        torch.mps.synchronize();memory.append(dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory()))
    try:
        for seed in cfg['model_seeds']:
            path=ROOT/'runs'/cfg['parent']/f'large-{seed}';checkpoint=torch.load(path/'checkpoint-1024.pt',map_location='cpu',weights_only=False)
            with torch.device('meta'):model=train.GPT(train.GPTConfig(**checkpoint['model_config']))
            model.to_empty(device='mps');model.init_weights();model.load_state_dict(checkpoint['model_state_dict']);model.eval()
            before=digest_state(model);assert before==checkpoint['final_hash'];del checkpoint;gc.collect();torch.mps.empty_cache();sample(f'loaded-{seed}')
            for mode,sampling_seed in [('greedy',None)]+[('nucleus',s) for s in cfg['sampling_seeds']]:
                if time.monotonic()-started>900:raise TimeoutError('Inference budget exceeded')
                generated=generate(model,tokenizer,cfg['prompts'],mode,sampling_seed,cfg['max_new_tokens'],cfg['top_p'],cfg['temperature'])
                for i,r in enumerate(generated):
                    label=hashlib.sha256(f'decoding-review-v1:{seed}:{mode}:{sampling_seed}:{i}'.encode()).hexdigest()[:12]
                    rows.append(dict(label=label,model_seed=seed,mode=mode,sampling_seed=sampling_seed,prompt_index=i,**r))
                sample(f'{seed}-{mode}-{sampling_seed}');print('Generated',seed,mode,sampling_seed,flush=True)
            after=digest_state(model);assert before==after;fingerprints[str(seed)]=dict(before=before,after=after)
            del model;gc.collect();torch.mps.empty_cache();sample(f'released-{seed}')
        assert len(rows)==64
        for name,h in meta['inputs_sha256'].items():assert file_digest(name)==h,name
        for name,h in meta['current_source_sha256'].items():assert file_digest(name)==h,name
        if a.replay:
            saved=json.loads((run/'samples.json').read_text());assert saved==rows
            record=dict(run=run.name,all64_samples_and_token_ids_reproduced=True,unchanged_weights=fingerprints,parent_hashes_verified=meta['parent_hashes_verified'],input_source_output_hashes_verified=sum(len(meta[k]) for k in ('inputs_sha256','current_source_sha256','source_sha256','outputs_sha256')),prompt_overlap=meta['prompt_overlap'],seconds=time.monotonic()-started,memory=memory)
            atomic_json(ROOT/'docs/records/story-decoding-verification.json',record)
            print('REPLAY VERIFIED',len(rows),flush=True)
        else:
            atomic_json(run/'samples.json',rows);atomic_json(run/'weights.json',fingerprints);atomic_json(run/'memory.json',memory)
            atomic_json(ROOT/'docs/records/story-decoding-blind.json',sorted([dict(label=r['label'],prompt=r['prompt'],completion=r['completion']) for r in rows],key=lambda x:x['label']))
            atomic_json(ROOT/'docs/records/story-decoding-key.json',{r['label']:{k:r[k] for k in ('model_seed','mode','sampling_seed','prompt_index')} for r in rows})
            meta.update(status='completed',seconds=time.monotonic()-started,outputs_sha256={str(f.relative_to(run)):file_digest(f) for f in run.glob('*.json') if f.name!='run.json'});atomic_json(run/'run.json',meta)
            print('COMPLETED',run,flush=True)
    except BaseException as e:
        if not a.replay:meta.update(status='failed',error=repr(e));atomic_json(run/'run.json',meta)
        raise

if __name__=='__main__':main()
