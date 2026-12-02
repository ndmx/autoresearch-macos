"""Final-answer token trie; candidate construction sees entity lists only."""
import json
from itertools import product


def candidates(entities):
    result=[]
    for action,left,right in [('move','people','rooms'),('place','objects','rooms'),('pick_up','people','objects'),('drop','people','objects')]:
        for subject,target in product(entities[left],entities[right]):
            result.append(dict(action=action,subject=subject,target=target))
    return result

class FinalEventConstraint:
    def __init__(self,tokenizer,entities):
        closing=tokenizer.encode('</think>',add_special_tokens=False)
        if len(closing)!=1:raise ValueError('Expected native single-token closing delimiter')
        self.close=closing[0];self.eos=tokenizer.eos_token_id;self.trie={};self.initial_count=None;self.applied=0
        for event in candidates(entities):
            suffix=tokenizer.encode('\n\n'+json.dumps(event),add_special_tokens=False)+[tokenizer.eos_token_id]
            node=self.trie
            for token in suffix:node=node.setdefault(token,{})
    def allowed(self,tokens):
        if self.initial_count is None:self.initial_count=len(tokens)
        generated=tokens[self.initial_count:]
        if self.close not in generated:return None
        tail=generated[generated.index(self.close)+1:];node=self.trie
        for token in tail:
            if token not in node:raise ValueError('Generated prefix escaped constraint trie')
            node=node[token]
        # MLX prefetches one step before the consumer observes EOS.
        if not node:return [self.eos]
        return list(node)
    def __call__(self,tokens,logits):
        allowed=self.allowed(tokens.tolist())
        if allowed is None:return logits
        import mlx.core as mx
        self.applied+=1;out=mx.full(logits.shape,-mx.inf,dtype=logits.dtype);idx=mx.array(allowed);out[:,idx]=logits[:,idx];return out
