"""Construct auditable, selectively masked STOP/CONTINUE examples."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def encode(tok,row):
 messages=([dict(role='system',content=row['system'])] if row.get('system') else [])+[dict(role='user',content=row['prompt'])]
 prompt=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=row['kind']!='prose')
 if row['kind']=='prose':return prompt+tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id],len(prompt)
 native=tok.encode(row['reasoning_prefix'],add_special_tokens=False)
 assert len(native)>=128 and row['reasoning_prefix'].startswith('<think>') and '</think>' not in row['reasoning_prefix']
 if row['kind']=='continue':return prompt+native,len(prompt)+len(native)-64
 target=tok.encode('\n</think>\n\nAnswer: '+row['answer'],add_special_tokens=False)+[tok.eos_token_id]
 return prompt+native+target,len(prompt)+len(native)

def build():
 from transformers import AutoTokenizer
 p=ROOT/'data/qwen-stopping-v1';assert not (p/'train.json').exists()
 record=json.loads((ROOT/'docs/records/qwen-stopping-parent-teacher.json').read_text());source=ROOT/'runs'/record['run']/'run.json';assert file_digest(source)==record['sha256']
 run=json.loads(source.read_text());assert run['status']=='completed';outputs={o['id']:o for o in run['outputs']}
 audit=json.loads((p/'review.json').read_text());assert audit['teacher_sha256']==record['sha256'] and set(outputs)=={r['id'] for r in audit['rows']}
 tasks={r['id']:r for r in json.loads((p/'teacher.json').read_text())};tok=AutoTokenizer.from_pretrained(ROOT/'data/qwen3-reasoning-mlx4-v1',local_files_only=True)
 rows=[];counts={f:0 for f in ['arithmetic','tracking','planning']};lengths=[]
 for review in audit['rows']:
  if not review['accepted']:continue
  o=outputs[review['id']];r=tasks[review['id']];assert o['correct'] and not o['truncated']
  prefix=o['text'][:review['cut_char']];assert hashlib.sha256(prefix.encode()).hexdigest()==review['prefix_sha256']
  assert review['continue_boundary_checked'] and review['note']
  for kind in ['stop','continue']:
   row=dict(id=r['id']+'-'+kind,teacher_id=r['id'],kind=kind,prompt=r['prompt'],reasoning_prefix=prefix,answer=r['answer'],family=r['family'])
   ids,offset=encode(tok,row);assert len(ids)<=1536 and offset<len(ids);rows.append(row)
  counts[r['family']]+=1;lengths.append(len(tok.encode(prefix,add_special_tokens=False)))
 assert min(counts.values())>=3 and sum(counts.values())>=12 and max(lengths)-min(lengths)>=128
 prose=[r for r in json.loads((ROOT/'docs/records/plan-sft-data.json').read_text())['train'] if r['kind']=='prose'][:32];assert len(prose)==32
 rows.extend(dict(id=r['id'],kind='prose',system=r['system'],prompt=r['prompt'],answer=r['answer']) for r in prose)
 atomic_json(p/'train.json',rows);atomic_json(ROOT/'docs/records/qwen-stopping-data.json',dict(teacher_sha256=record['sha256'],review_sha256=file_digest(p/'review.json'),train_sha256=file_digest(p/'train.json'),counts=counts,prose=32,prefix_token_lengths=lengths,max_training_tokens=max(len(encode(tok,r)[0]) for r in rows),examples=len(rows),passes=3,max_updates=(3*len(rows)+3)//4))
 print('DATA',len(rows),counts,'prefix range',min(lengths),max(lengths))
if __name__=='__main__':build()
