"""Reconstruct fixed-seed token exposure for old and revised80-update recipes."""
import json,random
from pathlib import Path
from transformers import AutoTokenizer
ROOT=Path(__file__).resolve().parents[1]
tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-reference-v1',local_files_only=True)
result={}
for label,name in [('old','smollm2-lora-data.json'),('revised','smollm2-lora-mix-data.json')]:
    rows=json.loads((ROOT/'docs/records'/name).read_text())['train'];lengths=[];targets=[]
    for row in rows:
        prompt=tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True)
        target=tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id];lengths.append(len(prompt)+len(target));targets.append(len(target))
    result[label]={'max_tokens':max(lengths),'mean_tokens':sum(lengths)/len(lengths),'seeds':{}}
    for seed in [42,43]:
        rng=random.Random(seed);order=[];indices=[]
        for _ in range(160):
            if not order:order=list(range(len(rows)));rng.shuffle(order)
            indices.append(order.pop())
        result[label]['seeds'][str(seed)]={'input_tokens_presented':sum(lengths[i] for i in indices),'target_tokens_presented':sum(targets[i] for i in indices)}
(ROOT/'docs/records/smollm2-lora-mix-token-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
