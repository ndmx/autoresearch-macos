"""Frozen, inference-only published TinyStories reference; native tokenizer."""
import hashlib,json,re,sys,time,uuid,shutil,platform,importlib.metadata
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import file_digest,atomic_json

def main():
    import torch
    from transformers import AutoTokenizer,GPTNeoConfig,GPTNeoForCausalLM
    torch.set_num_threads(4)
    pack=ROOT/'data/tinystories-larger-reference-v1';manifest=json.loads((pack/'download.json').read_text())
    for n,m in manifest['files'].items():assert file_digest(pack/n)==m['sha256']
    baseline=ROOT/'docs/records/prose-scale-blind.json';rows=json.loads(baseline.read_text());prompts={}
    for r in rows:prompts[r['prompt']]=r['category']
    assert len(prompts)==24 and list(prompts.values()).count('fresh')==16
    run=ROOT/'runs'/('tinystories-larger-reference-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    shutil.copy2(__file__,run/'source.py');shutil.copy2(ROOT/'docs/TINYSTORIES_LARGER_REFERENCE.md',run/'protocol.md')
    metadata=dict(status='running',repo=manifest['repo'],revision=manifest['revision'],inputs={str(pack/n):m['sha256'] for n,m in manifest['files'].items()},baseline_sha256=file_digest(baseline),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),environment={n:importlib.metadata.version(n) for n in ('torch','transformers','tokenizers','numpy','safetensors')},python=sys.version,platform=platform.platform(),device='cpu',dtype='float32',max_new_tokens=96,threads=4)
    atomic_json(run/'run.json',metadata);print('RUN',run,flush=True)
    try:
        tok=AutoTokenizer.from_pretrained(pack,local_files_only=True,trust_remote_code=False)
        config=GPTNeoConfig.from_pretrained(pack,local_files_only=True);config._attn_implementation='eager'
        model=GPTNeoForCausalLM(config)
        state=torch.load(pack/'pytorch_model.bin',map_location='cpu',weights_only=True)
        # GPT-Neo versions differ in persistence of causal-mask buffers only.
        ignored={k:v for k,v in state.items() if k.endswith('.attn.attention.bias') or k.endswith('.attn.attention.masked_bias')}
        for k in ignored:
            assert k in dict(model.named_buffers()) and torch.equal(state[k],dict(model.named_buffers())[k]),k
            del state[k]
        # The published checkpoint stores its tied input/output matrix once.
        assert config.tie_word_embeddings and model.lm_head.weight is model.transformer.wte.weight
        if 'lm_head.weight' not in state:state['lm_head.weight']=state['transformer.wte.weight']
        model.load_state_dict(state,strict=True);del state
        model.eval();assert all(p.dtype==torch.float32 for p in model.parameters())
        def fingerprint():
            h=hashlib.sha256()
            for n,p in model.named_parameters():h.update(n.encode());h.update(p.detach().numpy().tobytes())
            return h.hexdigest()
        before=fingerprint();total=sum(p.numel() for p in model.parameters());token=model.transformer.wte.weight.numel();position=model.transformer.wpe.weight.numel()
        metadata.update(parameters=total,token_embedding_parameters=token,position_embedding_parameters=position,remaining_parameters=total-token-position,ignored_legacy_buffers=list(ignored),model_config=config.to_dict(),weights_before=before)
        atomic_json(run/'run.json',metadata);print('PARAMETERS',total,'TOKEN',token,'POSITION',position,flush=True)
        started=time.monotonic();outputs=[]
        with torch.inference_mode():
            for prompt,category in prompts.items():
                assert time.monotonic()-started<600,'Generation/replay exceeded 10-minute cap'
                ids=tok(prompt,return_tensors='pt',add_special_tokens=True);assert ids.input_ids[0,0].item()!=tok.bos_token_id
                y=model.generate(**ids,max_new_tokens=96,do_sample=False,num_beams=1,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id,use_cache=True)
                new=y[0,ids.input_ids.shape[1]:].tolist();seq=ids.input_ids.clone();manual=[]
                for _ in range(96):
                    assert time.monotonic()-started<600,'Generation/replay exceeded 10-minute cap'
                    t=int(model(seq,use_cache=False).logits[0,-1].argmax());manual.append(t)
                    if t==tok.eos_token_id:break
                    seq=torch.cat([seq,torch.tensor([[t]])],dim=1)
                assert manual==new,'Cached and no-cache token sequences differ'
                completion=tok.decode(new,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                outputs.append(dict(prompt=prompt,category=category,completion=completion,prefix60=' '.join(completion.split()[:60]),token_ids=new,prompt_tokens=ids.input_ids.shape[1],ended_eos=bool(new and new[-1]==tok.eos_token_id)))
                atomic_json(run/'stories.json',outputs);print('VERIFIED',len(outputs),category,flush=True)
        after=fingerprint();assert before==after
        metadata.update(status='completed',weights_after=after,seconds=time.monotonic()-started,replayed_stories=len(outputs),outputs_sha256=file_digest(run/'stories.json'))
        atomic_json(run/'run.json',metadata);atomic_json(ROOT/'docs/records/tinystories-larger-reference-result.json',dict(run=run.name,**metadata,stories=outputs));print('COMPLETED',run,flush=True)
    except BaseException as e:
        metadata.update(status='failed',error=repr(e));atomic_json(run/'run.json',metadata);raise

if __name__=='__main__':main()
