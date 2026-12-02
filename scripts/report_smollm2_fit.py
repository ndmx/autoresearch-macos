"""Break diagnostic accuracy and target-only loss down by event, task and split."""
import json
from pathlib import Path
from report_smollm2_lora import summarize,digest
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
def stats(rows):
 s=summarize(rows);s.pop('scored');s['token_nll']=sum(r['nll']*r['target_tokens'] for r in rows)/sum(r['target_tokens'] for r in rows);return s

def main():
 m=json.loads((REC/'smollm2-fit-diagnostic.json').read_text());assert m['status']=='completed';run=ROOT/'runs'/m['run']
 assert digest(run/'source.py')==m['source_sha256'] and digest(run/'data.json')==m['data_sha256']
 full={};summary={}
 for seed in ['42','43']:
  full[seed]={};summary[seed]={}
  for split in ['train','evaluation']:
   rows=json.loads((run/f'seed{seed}-{split}.json').read_text());full[seed][split]=rows
   summary[seed][split]=dict(all=stats(rows),by_task={t:stats([r for r in rows if r['task']==t]) for t in ['location','holder']},by_category={c:stats([r for r in rows if r['category']==c]) for c in sorted({r['category'] for r in rows})},by_category_task={c:{t:stats([r for r in rows if r['category']==c and r['task']==t]) for t in ['location','holder']} for c in sorted({r['category'] for r in rows})})
 result=dict(run=m['run'],summary=summary,groups={s:m['seeds'][s]['groups'] for s in ['42','43']},report_sha256=digest(Path(__file__)),raw_record_sha256=digest(REC/'smollm2-fit-diagnostic.json'))
 (REC/'smollm2-fit-summary.json').write_text(json.dumps(result,indent=2)+'\n');(REC/'smollm2-fit-outputs.json').write_text(json.dumps(dict(run=m['run'],seeds=full),indent=2)+'\n')
 for seed in ['42','43']:
  for split in ['train','evaluation']:
   print(seed,split,{g:{k:v[k] for k in ['semantic','total','token_nll']} for g,v in result['groups'][seed][split].items()})
if __name__=='__main__':main()
