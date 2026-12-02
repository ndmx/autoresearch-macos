"""Read-only regeneration of raw selections, dedup, split membership and tokens."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_story_scale import PATH,SIZE,WINDOW,complete_records,acceptable,near_unique,normalized,shingles,REVISION
from run_support import file_digest,atomic_json
from prepare import Tokenizer


def main():
    m=json.loads((PATH/'manifest.json').read_text())
    assert file_digest(ROOT/'scripts/build_story_scale.py')==m['builder_sha256']
    assert file_digest(ROOT/'scripts/build_small_language_curriculum.py')==m['selection_helper_sha256']
    for name,h in m['files_sha256'].items():assert file_digest(PATH/name)==h,name
    protected=[]
    for split in ('train','validation'):
        protected.extend(r for r in map(json.loads,(ROOT/'data/small-language-curriculum-v1'/f'{split}.jsonl').open()) if r['group']=='stories')
    seen={r['id'] for r in protected};rows=[]
    for i in range(64):
        raw=(PATH/'raw'/f'window-{i:02d}.bin').read_bytes();info=json.loads((PATH/'raw'/f'window-{i:02d}.json').read_text())
        assert len(raw)==WINDOW and info['start']==((SIZE-WINDOW)*i)//63
        assert info['end']==info['start']+WINDOW-1 and info['status']==206
        assert hashlib.sha256(raw).hexdigest()==info['sha256']
        for position,text in enumerate(complete_records(raw)):
            if acceptable(text):continue
            key=hashlib.sha256(normalized(text).encode()).hexdigest()
            if key in seen:continue
            seen.add(key);rows.append(dict(id=key,text=text,group='stories',source_window=i,record_in_window=position,source_revision=REVISION))
    all_rows=protected+rows;sets=[shingles(r['text']) for r in all_rows]
    retained,rejected=near_unique(sets,len(protected));del sets
    assert [list(x) for x in rejected]==json.loads((PATH/'dedup-rejections.json').read_text())
    rows=[all_rows[i] for i in retained if i>=len(protected)];del all_rows
    rows.sort(key=lambda r:hashlib.sha256(('story-scale-v1:'+r['id']).encode()).hexdigest())
    tokenizer=Tokenizer.from_directory(str(ROOT/'data/reconstructed-v1/cache/tokenizer'))
    assert file_digest(ROOT/'data/reconstructed-v1/cache/tokenizer/tokenizer.pkl')==m['tokenizer_sha256']
    for split,expected in [('validation',rows[:2000]),('train',rows[2000:52000])]:
        for r in expected:r['split']=split
        actual=list(map(json.loads,(PATH/f'{split}.jsonl').open()));assert actual==expected
        ids=np.load(PATH/f'{split}.stories.tokens.npy',mmap_mode='r');offsets=np.load(PATH/f'{split}.stories.offsets.npy')
        assert len(offsets)==len(actual)+1 and offsets[0]==0 and offsets[-1]==len(ids)
        for r,a,b in zip(actual,offsets[:-1],offsets[1:]):assert ids[a:b].tolist()==tokenizer.encode(r['text'],prepend=tokenizer.get_bos_token_id())
    report=dict(verified=True,manifest_sha256=file_digest(PATH/'manifest.json'),files_verified=len(m['files_sha256']),raw_bytes=64*WINDOW,train_records=50000,validation_records=2000,checks=['all raw ranges and file hashes','source selection regenerated','exact prefix-Jaccard dedup replay','old pilot protection','split membership reproduced','all52000 token records reproduced'],limitations=['Lexical near dedup is not semantic independence.','Byte windows not uniform story sampling.','Source prose quality only spot checked.'])
    atomic_json(ROOT/'docs/records/story-scale-verification.json',report);print(json.dumps(report),flush=True)

if __name__=='__main__':main()
