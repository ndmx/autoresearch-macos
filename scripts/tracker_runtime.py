"""Pinned, bounded MLX inference for the accepted direct-event adapter."""
import importlib.metadata,json,re,resource,subprocess,time
from pathlib import Path
from model_tools import ROOT
from run_support import file_digest
from native_final import extract_final
from tracker_service import GenerationError

def model_info():
    pack=ROOT/'data/qwen3-reasoning-mlx4-v1'
    manifest=json.loads((pack/'conversion.json').read_text())
    for f,v in manifest['files'].items():
        if file_digest(pack/f)!=v['sha256']:raise RuntimeError('Base model hash mismatch')
    accepted=json.loads((ROOT/'docs/records/direct-events-results.json').read_text())
    if not all(accepted['gates'].values()):raise RuntimeError('Adapter not accepted')
    adapter=ROOT/accepted['training']['adapter']
    if file_digest(adapter/'adapters.safetensors')!=accepted['training']['adapter_sha256']:raise RuntimeError('Adapter hash mismatch')
    config=json.loads((adapter/'adapter_config.json').read_text())
    expected=dict(fine_tune_type='lora',num_layers=28,lora_parameters=dict(rank=8,scale=2.,dropout=.05,keys=['self_attn.q_proj','self_attn.v_proj']))
    if config!=expected:raise RuntimeError('Adapter configuration mismatch')
    identity=dict(base_manifest=file_digest(pack/'conversion.json'),adapter=file_digest(adapter/'adapters.safetensors'),adapter_config=file_digest(adapter/'adapter_config.json'))
    return pack,adapter,identity

class Extractor:
    def __init__(self, *, max_swap_growth_mib=128):
        if type(max_swap_growth_mib) is not int or max_swap_growth_mib <= 0:
            raise ValueError('Swap growth limit must be a positive integer in MiB')
        self.max_swap_growth_mib = max_swap_growth_mib
        for name,version in [('mlx','0.29.3'),('mlx-lm','0.28.3'),('transformers','4.51.3')]:
            if importlib.metadata.version(name)!=version:raise RuntimeError('Use the documented pinned MLX runtime')
        self.start=time.monotonic();self.initial_swap=self.swap();self.memory=[]
        self.pack,self.adapter,self.identity=model_info()
        import mlx.core as mx
        from mlx_lm import load
        self.mx=mx;mx.set_memory_limit(11*2**30);mx.set_cache_limit(128*2**20)
        self.model,self.tok=load(str(self.pack),tokenizer_config={'trust_remote_code':False},adapter_path=str(self.adapter));self.check();self.reset()
    @staticmethod
    def swap():
        m=re.search(r'used = ([\d.]+)([MG])',subprocess.check_output(['sysctl','vm.swapusage'],text=True))
        return float(m[1])*(2**20 if m[2]=='M' else 2**30)
    def reset(self,seed=42):
        self.seed=seed;self.tokens=0;self.generations=[]
    def check(self):
        mx=self.mx;mx.synchronize();m=dict(active_gib=mx.get_peak_memory()/2**30,live_plus_cache_gib=(mx.get_active_memory()+mx.get_cache_memory())/2**30,rss_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**30,swap_growth_mib=(self.swap()-self.initial_swap)/2**20)
        self.memory.append(m)
        if max(m['active_gib'],m['live_plus_cache_gib'])>11 or m['rss_gib']>8 or m['swap_growth_mib']>self.max_swap_growth_mib or time.monotonic()-self.start>1200:raise RuntimeError('Resource limit reached; stopping without retry')
    def __call__(self,messages):
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler
        ids=self.tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=True)
        budget=min(4096,40960-self.tokens)
        if budget<=0 or len(ids)+budget>8192:raise GenerationError('Context or story token limit')
        self.mx.random.seed(self.seed);chunks=[]
        for response in stream_generate(self.model,self.tok,ids,max_tokens=budget,sampler=make_sampler(temp=.6,top_p=.95,top_k=20)):
            chunks.append(response.text)
            if response.generation_tokens%16==0:self.check();self.mx.clear_cache()
        text=''.join(chunks);self.tokens+=response.generation_tokens
        self.generations.append(dict(messages=messages,text=text,tokens=response.generation_tokens,finish_reason=response.finish_reason))
        self.check();self.mx.clear_cache()
        if response.finish_reason=='length':raise GenerationError('Response token limit')
        try:return extract_final(text,True)
        except ValueError as exc:raise GenerationError(str(exc)) from exc
