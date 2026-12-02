"""Same generation settings in both arms; isolated, hash-checked adapter branch."""
import json
from model_tools import ROOT
from tracker_runtime import Extractor
from run_support import file_digest
from tracker_service import GenerationError
from native_final import extract_final

class ToolExtractor(Extractor):
    def __init__(self,arm='baseline', *, max_swap_growth_mib=128):
        if arm not in ('baseline','trained'):raise ValueError('Unknown arm')
        super().__init__(max_swap_growth_mib=max_swap_growth_mib)
        if arm=='trained':
            rec=json.loads((ROOT/'docs/records/tool-learning-training-pilot.json').read_text())
            if rec['status']!='completed':raise ValueError('Training incomplete')
            path=ROOT/rec['adapter']/'adapters.safetensors'
            if file_digest(path)!=rec['adapter_sha256']:raise ValueError('Adapter digest mismatch')
            from mlx.utils import tree_flatten
            weights=self.mx.load(str(path));live=dict(tree_flatten(self.model.parameters()))
            if set(weights)!={n for n in live if 'lora_' in n}:raise ValueError('Adapter keys mismatch')
            self.model.load_weights(list(weights.items()),strict=False);self.mx.eval(self.model.parameters())
            live=dict(tree_flatten(self.model.parameters()))
            if not all(bool(self.mx.array_equal(live[n],v)) for n,v in weights.items()):raise ValueError('Adapter reload mismatch')
            self.identity['adapter']=file_digest(path);self.check()
    def __call__(self,messages):
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler
        ids=self.tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=True)
        budget=min(4096,12288-self.tokens)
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
