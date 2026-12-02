"""Auditable optimizer continuation and predeclared learning-rate restart."""
import hashlib
import torch


def schedule(step):
    if not 0<=step<1024:raise ValueError('Continuation step outside fixed budget')
    if step<64:lr=.05+.20*step/63
    elif step<512:lr=.25
    else:lr=.05+.20*(1023-step)/511
    return lr,.95,.005*(1-step/1023)


def tree_digest(value):
    h=hashlib.sha256()
    def visit(x):
        if isinstance(x,torch.Tensor):
            h.update(str((str(x.dtype),tuple(x.shape))).encode());h.update(x.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
        elif isinstance(x,dict):
            h.update(b'dict')
            for k in sorted(x,key=repr):h.update(repr(k).encode());visit(x[k])
        elif isinstance(x,(list,tuple)):
            h.update(type(x).__name__.encode())
            for item in x:visit(item)
        else:h.update(repr(x).encode())
    visit(value);return h.hexdigest()


def restore_optimizer(optimizer,state):
    expected=tree_digest(state);optimizer.load_state_dict(state)
    actual=tree_digest(optimizer.state_dict())
    if expected!=actual:raise ValueError('Optimizer restore changed stored values/dtypes')
    steps=[int(v['step']) for v in optimizer.state_dict()['state'].values() if 'step' in v]
    if not steps or set(steps)!={1024}:raise ValueError('Expected trained parent optimizer at1024')
    return actual
