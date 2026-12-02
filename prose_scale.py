"""Memory-bounded exact near-overlap filtering against protected validation stories."""
from collections import defaultdict
import hashlib
import math
from scripts.build_small_language_curriculum import normalized,shingles


def hashed_shingles(text):
    # Fixed global order supports exact prefix filtering; collisions conservatively reject.
    return frozenset(int.from_bytes(hashlib.blake2b(s.encode(),digest_size=8).digest(),'big') for s in shingles(text))


class ProtectedIndex:
    def __init__(self,texts):
        self.sets=[hashed_shingles(t) for t in texts];self.index=defaultdict(list)
        for i,s in enumerate(self.sets):
            for v in sorted(s)[:len(s)-math.ceil(.8*len(s))+1]:self.index[v].append(i)
    def overlaps(self,text):
        s=hashed_shingles(text);candidates=set(i for v in sorted(s)[:len(s)-math.ceil(.8*len(s))+1] for i in self.index.get(v,()))
        for i in candidates:
            other=self.sets[i]
            if min(len(s),len(other))<.8*max(len(s),len(other)):continue
            intersection=len(s&other)
            if 5*intersection>=4*(len(s)+len(other)-intersection):return True
        return False


def model_config(arm):
    from train import GPTConfig
    if arm not in ('small','large'):raise ValueError(arm)
    return GPTConfig(sequence_len=512,vocab_size=8192,n_layer=4,n_embd=192 if arm=='small' else 384,n_head=3,n_kv_head=3,window_pattern='SL')
