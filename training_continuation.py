"""Versioned same-experiment continuation, including optimizer, batches and RNG."""
import copy
import random
import torch
from run_support import config_digest


class StatefulBatches:
    def __init__(self, examples, batch_size, seed):
        if not examples or batch_size<1:
            raise ValueError('Nonempty dataset and positive batch size required')
        self.examples=examples; self.batch_size=batch_size; self.rng=random.Random(seed)
        self.order=[]; self.position=0; self.batches_seen=0
        self.identity=config_digest([e['id'] for e in examples])

    def __next__(self):
        if self.position>=len(self.order):
            self.order=list(range(len(self.examples))); self.rng.shuffle(self.order); self.position=0
        end=min(self.position+self.batch_size,len(self.order))
        selected=[self.examples[i] for i in self.order[self.position:end]]
        self.position=end; self.batches_seen+=1
        return selected

    def state_dict(self):
        return {'identity':self.identity,'batch_size':self.batch_size,'order':self.order.copy(),
                'position':self.position,'batches_seen':self.batches_seen,'rng':self.rng.getstate()}

    def load_state_dict(self,state):
        if state['identity']!=self.identity or state['batch_size']!=self.batch_size:
            raise ValueError('Batch dataset/order or size changed')
        order=state['order']; position=state['position']
        if (order and sorted(order)!=list(range(len(self.examples)))) or not 0<=position<=len(order):
            raise ValueError('Invalid batch cursor')
        if position!=len(order) and position%self.batch_size:
            raise ValueError('Cursor is not on a batch boundary')
        self.order=order.copy(); self.position=position; self.batches_seen=state['batches_seen']
        self.rng.setstate(state['rng'])


def cpu_tree(value):
    if isinstance(value,torch.Tensor):return value.detach().cpu().clone()
    if isinstance(value,dict):return {k:cpu_tree(v) for k,v in value.items()}
    if isinstance(value,list):return [cpu_tree(v) for v in value]
    if isinstance(value,tuple):return tuple(cpu_tree(v) for v in value)
    return copy.deepcopy(value)


def capture(model, optimizer, batches, identity, steps, supervised_tokens, device):
    if batches.batches_seen!=steps:raise ValueError('Update count differs from batch cursor')
    return {'schema':1,'identity':identity,'steps':steps,'supervised_tokens':supervised_tokens,
            'model_state_dict':cpu_tree(model.state_dict()),'optimizer_state_dict':cpu_tree(optimizer.state_dict()),
            'batch_state':batches.state_dict(),'torch_rng':torch.get_rng_state(),
            'python_rng':random.getstate(),'mps_rng':torch.mps.get_rng_state().cpu() if device=='mps' else None,
            'device':device}


def restore(saved, model, optimizer, batches, identity, device):
    if saved.get('schema')!=1 or saved.get('identity')!=identity or saved.get('device')!=device:
        raise ValueError('Continuation requires identical model/data/target/optimizer/source/device')
    if saved['steps']!=saved['batch_state']['batches_seen']:
        raise ValueError('Inconsistent checkpoint cursor')
    model.load_state_dict(saved['model_state_dict'],strict=True)
    optimizer.load_state_dict(saved['optimizer_state_dict'])
    batches.load_state_dict(saved['batch_state'])
    torch.set_rng_state(saved['torch_rng'])
    random.setstate(saved['python_rng'])
    if device=='mps':torch.mps.set_rng_state(saved['mps_rng'])
    return saved['steps'],saved['supervised_tokens']
