"""Freeze new confirmation pairs before the bounded continuation runs."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_smollm2_lora_data import build,questions
from build_smollm2_lora_mix import contrasts
from check_smollm2_tracking_cases import check
p=ROOT/'docs/records/smollm2-continuation-confirmation.json';assert not p.exists()
cases=build(38101,4)+build(39101,4,True)+contrasts(48101,4)+contrasts(49101,4,True)
seen=[]
for name in ['smollm2-lora-data.json','smollm2-lora-mix-data.json']:
 d=json.loads((ROOT/'docs/records'/name).read_text());seen += d['train_cases']+d['eval_cases']
seen += json.loads((ROOT/'docs/records/smollm2-tracking-cases.json').read_text())['cases']
assert len({c['story'] for c in cases})==32 and not {c['story'] for c in cases}&{c['story'] for c in seen}
for c in cases:check(c)
p.write_text(json.dumps(dict(cases=cases,questions=questions(cases)),indent=2)+'\n');print('Frozen32 fresh stories/64 questions; replayed labels; no exact overlap with prior cases.')
