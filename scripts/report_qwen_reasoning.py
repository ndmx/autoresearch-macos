"""Summarize frozen paired reasoning outputs without accessing confirmation cases."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest
from qwen_reasoning_data import score

def report():
 ap=argparse.ArgumentParser();ap.add_argument("--backend",choices=["torch","mlx"],default="torch");ap.add_argument("--tag",default="baseline");args=ap.parse_args();prefix="qwen-mlx" if args.backend=="mlx" else "qwen";memory_key="allocator_live_plus_cache_gib" if args.backend=="mlx" else "driver_gib"
 rows={r['id']:r for r in json.loads((ROOT/'data/qwen-reasoning-tasks-v1/development.json').read_text())};arms={};outputs={};evidence={}
 for mode in ['direct','thinking']:
  rec=ROOT/f'docs/records/{prefix}-{args.tag}-{mode}.json';r=json.loads(rec.read_text());p=ROOT/'runs'/r['run']/'run.json';assert file_digest(p)==r['sha256'];m=json.loads(p.read_text());assert m['status']=='completed' and len(m['outputs'])==24
  out={o['id']:dict(o,reviewed_score=score(rows[o['id']],o['text'],mode=='thinking')) for o in m['outputs']};outputs[mode]=out
  arms[mode]=dict(correct=sum(o['reviewed_score']['correct'] for o in out.values()),total=len(out),by_family={f:sum(o['reviewed_score']['correct'] for o in out.values() if o['family']==f) for f in ['tracking','arithmetic','planning']},generated_tokens=sum(o['tokens'] for o in out.values()),generation_seconds=sum(o['seconds'] for o in out.values()),truncated=sum(o['truncated'] for o in out.values()),format_errors=[o['id'] for o in out.values() if o['reviewed_score']['answer'] is None],memory_metric=memory_key,peak_memory_gib=max(v[memory_key] for v in m['memory']),peak_rss_gib=max(v['rss_gib'] for v in m['memory']),positive_swap_growth_mib=max(0,*[v['swap_growth_mib'] for v in m['memory']]))
  evidence[mode]=dict(path=str(p.relative_to(ROOT)),sha256=file_digest(p))
 result=dict(arms=arms,evidence=evidence,scorer_sha256=file_digest(ROOT/'scripts/qwen_reasoning_data.py'),thinking_fixes=[k for k in rows if not outputs['direct'][k]['reviewed_score']['correct'] and outputs['thinking'][k]['reviewed_score']['correct']],thinking_regressions=[k for k in rows if outputs['direct'][k]['reviewed_score']['correct'] and not outputs['thinking'][k]['reviewed_score']['correct']],limitations=['24 synthetic cases, one stochastic sample per mode; not a broad benchmark.','Tracking uses explicit relocation, not ownership or containment.','No weights updated.'])
 path=ROOT/f'docs/records/{prefix}-{args.tag}-comparison.json';assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':report()
