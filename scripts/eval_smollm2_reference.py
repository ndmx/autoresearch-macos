"""Pinned SmolLM2 inference-only story evaluation and measured MPS fit."""
import gc,hashlib,importlib.metadata,json,platform,resource,shutil,statistics,subprocess,sys,time,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest
SYSTEM='Continue the story in simple English. Return only the continuation, without repeating the beginning.'

def main():
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    torch.set_num_threads(4);assert torch.backends.mps.is_available()
    pack=ROOT/'data/smollm2-reference-v1';manifest=json.loads((pack/'download.json').read_text())
    for name,m in manifest['files'].items():assert file_digest(pack/name)==m['sha256'] and (pack/name).stat().st_size==m['bytes']
    baseline=ROOT/'docs/records/prose-scale-blind.json';prompts={s['prompt']:s['category'] for s in json.loads(baseline.read_text())};assert len(prompts)==24
    run=ROOT/'runs'/('smollm2-reference-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir();shutil.copy2(__file__,run/'source.py');shutil.copy2(ROOT/'docs/SMOLLM2_REFERENCE.md',run/'protocol.md')
    meta=dict(status='running',repo=manifest['repo'],revision=manifest['revision'],inputs={str(pack/n):m['sha256'] for n,m in manifest['files'].items()},source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),baseline_sha256=file_digest(baseline),environment={n:importlib.metadata.version(n) for n in ('torch','transformers','accelerate','tokenizers','safetensors')},platform=platform.platform(),python=sys.version,device='mps',dtype='float16',system=SYSTEM,swap_before=subprocess.check_output(['sysctl','vm.swapusage'],text=True).strip())
    memory=[];started=time.monotonic()
    def sample(phase):
        torch.mps.synchronize();v=dict(phase=phase,tensors=torch.mps.current_allocated_memory(),driver=torch.mps.driver_allocated_memory(),peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss);memory.append(v)
        assert v['driver']<=6*1024**3,'MPS driver comfort cap exceeded'
        assert time.monotonic()-started<900,'15-minute cap exceeded'
    def fingerprint(model):
        h=hashlib.sha256()
        for n,p in model.named_parameters():
            h.update(n.encode());a=p.detach().cpu();h.update(a.numpy().tobytes());del a
        return h.hexdigest()
    def encode(tok,prompt):
        messages=[dict(role='system',content=SYSTEM),dict(role='user',content=prompt)]
        text=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
        ids=tok(text,add_special_tokens=False,return_tensors='pt').to('mps');return text,ids
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        tok=AutoTokenizer.from_pretrained(pack,local_files_only=True,trust_remote_code=False)
        model,loading=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,trust_remote_code=False,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa',output_loading_info=True)
        loading={k:sorted(v) if isinstance(v,set) else v for k,v in loading.items()}
        assert not loading['missing_keys'] and not loading['unexpected_keys'] and not loading['mismatched_keys'],loading
        model.eval();assert all(p.dtype==torch.float16 for p in model.parameters());sample('loaded')
        before=fingerprint(model);sample('fingerprinted');meta.update(parameters=sum(p.numel() for p in model.parameters()),model_config=model.config.to_dict(),weights_before=before,parameter_breakdown=dict(token_embeddings=model.model.embed_tokens.weight.numel(),blocks=sum(p.numel() for p in model.model.layers.parameters()),final_norm=sum(p.numel() for p in model.model.norm.parameters())),loading_info=loading)
        assert model.lm_head.weight is model.model.embed_tokens.weight
        atomic_json(run/'run.json',meta);print('PARAMETERS',meta['parameters'],'MEMORY',memory[-1],flush=True)
        with torch.inference_mode():
            _,smoke=encode(tok,'A child looked out of the window.');smoke_output=model.generate(**smoke,max_new_tokens=8,do_sample=False,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id,use_cache=True);assert smoke_output.shape[1]>smoke.input_ids.shape[1];del smoke,smoke_output;sample('smoke')
            stories=[]
            for index,(prompt,category) in enumerate(prompts.items()):
                rendered,ids=encode(tok,prompt);prompt_len=ids.input_ids.shape[1];sample('before_generate');tick=time.monotonic()
                y=model.generate(**ids,max_new_tokens=96,do_sample=False,num_beams=1,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id,use_cache=True)
                torch.mps.synchronize();elapsed=time.monotonic()-tick;new=y[0,prompt_len:].tolist();sample('generated')
                replay=[];current=ids.input_ids;cache=None
                for _ in range(96):
                    out=model(current,past_key_values=cache,use_cache=True);cache=out.past_key_values;t=int(out.logits[0,-1].argmax());replay.append(t);del out
                    sample('replay_token')
                    if t==tok.eos_token_id:break
                    current=torch.tensor([[t]],device='mps')
                assert replay==new,'Independent cached replay differs'
                del cache,current
                audit=model(y,use_cache=False).logits[0,prompt_len-1:prompt_len-1+len(new)];audit_tokens=audit.argmax(-1).tolist();mismatches=[i for i,(a,b) in enumerate(zip(audit_tokens,new)) if a!=b];del audit
                completion=tok.decode(new,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                stories.append(dict(prompt=prompt,category=category,rendered_prompt=rendered,prompt_tokens=prompt_len,completion=completion,prefix60=' '.join(completion.split()[:60]),token_ids=new,ended_eos=bool(new and new[-1]==tok.eos_token_id),generation_seconds=elapsed,tokens_per_second=len(new)/elapsed,no_cache_argmax_mismatches=mismatches))
                del y,ids;torch.mps.empty_cache();sample('story_done');atomic_json(run/'stories.json',stories);print('VERIFIED',index+1,'TPS',round(stories[-1]['tokens_per_second'],1),'AUDIT_MISMATCHES',len(mismatches),'DRIVER',memory[-1]['driver'],flush=True)
        after=fingerprint(model);assert before==after;sample('final_fingerprint');meta.update(status='completed',weights_after=after,seconds=time.monotonic()-started,replayed_stories=len(stories),no_cache_argmax_mismatches=sum(len(s['no_cache_argmax_mismatches']) for s in stories),outputs_sha256=file_digest(run/'stories.json'),memory=memory,median_tokens_per_second=statistics.median(s['tokens_per_second'] for s in stories),swap_after=subprocess.check_output(['sysctl','vm.swapusage'],text=True).strip())
        del model;gc.collect();torch.mps.empty_cache();sample('released');meta['memory']=memory;atomic_json(run/'run.json',meta);atomic_json(ROOT/'docs/records/smollm2-reference-result.json',dict(run=run.name,**meta,stories=stories));print('COMPLETED',run,flush=True)
    except BaseException as e:
        meta.update(status='failed',error=repr(e),memory=memory);atomic_json(run/'run.json',meta);raise

if __name__=='__main__':main()
