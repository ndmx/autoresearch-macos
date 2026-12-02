"""One frozen base with two verified adapter sets and no persistent prompt cache."""
import json
from tool_learning_runtime import ToolExtractor
from model_tools import ROOT
from run_support import file_digest

class SwitchingExtractor(ToolExtractor):
    def __init__(self):
        super().__init__('baseline')
        from mlx.utils import tree_flatten
        self.flatten=tree_flatten
        baseline=self.mx.load(str(self.adapter/'adapters.safetensors'))
        rec=json.loads((ROOT/'docs/records/tool-learning-training-pilot.json').read_text())
        path=ROOT/rec['adapter']/'adapters.safetensors'
        assert rec['status']=='completed' and file_digest(path)==rec['adapter_sha256']
        assert rec['parent_adapter_sha256']==self.identity['adapter']
        trained=self.mx.load(str(path))
        live=dict(tree_flatten(self.model.parameters()));keys={n for n in live if 'lora_' in n}
        assert set(baseline)==set(trained)==keys
        self.weights=dict(baseline=baseline,trained=trained);self.mx.eval(self.weights)
        self.identities=dict(baseline=self.identity['adapter'],trained=rec['adapter_sha256'])
        self.active=None;self.switches=[];self.select('baseline')
    def select(self,arm):
        if arm not in self.weights:raise ValueError('Unknown adapter')
        if self.active==arm:return
        weights=self.weights[arm];self.model.load_weights(list(weights.items()),strict=False);self.mx.eval(self.model.parameters())
        live=dict(self.flatten(self.model.parameters()))
        assert all(bool(self.mx.array_equal(live[n],v)) for n,v in weights.items())
        self.active=arm;self.identity['adapter']=self.identities[arm];self.switches.append(arm);self.mx.clear_cache();self.check()
    def generate(self,arm,messages):
        self.select(arm);before=len(self.generations)
        try:return super().__call__(messages)
        finally:
            if len(self.generations)>before:self.generations[-1]['adapter']=self.active
