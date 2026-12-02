"""Independent inference arms; original runtime and default CLI stay unchanged."""
import json
from tracker_runtime import Extractor
from model_tools import ROOT
from run_support import file_digest
from entity_constraints import FinalEventConstraint
from tracker_service import GenerationError
from native_final import extract_final

class IndependentExtractor(Extractor):
    def __init__(self,arm):
        if arm not in ('baseline','constrained','copy'):raise ValueError('Unknown arm')
        super().__init__();self.arm=arm
        if arm=='copy':
            record=json.loads((ROOT/'docs/records/copying-training-pilot.json').read_text())
            if record['status']!='completed':raise ValueError('Incomplete copy adapter')
            path=ROOT/record['adapter']/'adapters.safetensors'
            if file_digest(path)!=record['adapter_sha256']:raise ValueError('Copy adapter hash mismatch')
            weights=self.mx.load(str(path));self.model.load_weights(list(weights.items()),strict=False);self.mx.eval(self.model.parameters());self.check()
            self.identity['adapter']=file_digest(path)
    def __call__(self,messages):
        # Ordinary decoding for baseline/copy and for non-extraction preservation.
        if self.arm!='constrained' or len(messages)!=2 or messages[0].get('role')!='system':return super().__call__(messages)
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler
        payload=json.loads(messages[1]['content']);entities={k:payload[k] for k in ['people','rooms','objects']}
        processor=FinalEventConstraint(self.tok,entities)
        ids=self.tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=True)
        budget=min(4096,40960-self.tokens)
        if budget<=0 or len(ids)+budget>8192:raise GenerationError('Context or story token limit')
        self.mx.random.seed(self.seed);chunks=[]
        for response in stream_generate(self.model,self.tok,ids,max_tokens=budget,sampler=make_sampler(temp=.6,top_p=.95,top_k=20),logits_processors=[processor]):
            chunks.append(response.text)
            if response.generation_tokens%16==0:self.check();self.mx.clear_cache()
        text=''.join(chunks);self.tokens+=response.generation_tokens
        self.generations.append(dict(messages=messages,text=text,tokens=response.generation_tokens,finish_reason=response.finish_reason,constrained_steps=processor.applied))
        self.check();self.mx.clear_cache()
        if response.finish_reason=='length':raise GenerationError('Response token limit')
        if not processor.applied:raise GenerationError('Final constraint never activated')
        try:return extract_final(text,True)
        except ValueError as exc:raise GenerationError(str(exc)) from exc
