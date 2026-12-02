"""Explicit embedding precision, exact restore checks, and update-rounding audit."""
import torch


def embeddings(model):
    return {'transformer.wte.weight':model.transformer.wte.weight,**{f'value_embeds.{k}.weight':v.weight for k,v in model.value_embeds.items()}}


def configure(model,precision):
    if precision not in ('bf16','fp32'):raise ValueError(precision)
    dtype=torch.bfloat16 if precision=='bf16' else torch.float32
    model.transformer.wte.to(dtype=dtype)
    for v in model.value_embeds.values():v.to(dtype=dtype)


def restore(optimizer,saved):
    optimizer.load_state_dict(saved)
    current=optimizer.state_dict()
    assert current['param_groups']==saved['param_groups']
    for i,s in saved['state'].items():
        for name,v in s.items():
            a=current['state'][i][name]
            if isinstance(v,torch.Tensor):assert torch.equal(a.detach().cpu().float(),v.float())
            else:assert a==v
    assert {s['step'] for s in current['state'].values() if 'step' in s}=={2048}


def before_audit(model,optimizer):
    from train import adamw_step_fused
    result={}
    for name,p in embeddings(model).items():
        group=next(g for g in optimizer.param_groups if any(q is p for q in g['params']))
        assert group['kind']=='adamw' and group['weight_decay']==0
        s=optimizer.state[p];before=p.detach().clone();shadow=before.float().clone()
        m=s['exp_avg'].float().clone();v=s['exp_avg_sq'].float().clone()
        scalar=lambda x:torch.tensor(float(x),dtype=torch.float32,device='cpu')
        with torch.no_grad():adamw_step_fused(shadow,p.grad.float(),m,v,scalar(s['step']+1),scalar(group['lr']),scalar(group['betas'][0]),scalar(group['betas'][1]),scalar(group['eps']),scalar(group['weight_decay']))
        result[name]=dict(before=before,shadow=shadow,active_gradient=int((p.grad!=0).sum().item()))
    return result


def after_audit(model,record):
    result={}
    for name,p in embeddings(model).items():
        r=record[name];before=r['before'];shadow=r['shadow'];wanted=shadow!=before.float();changed=p.detach()!=before
        result[name]=dict(elements=p.numel(),active_gradient=r['active_gradient'],fp32_shadow_changed=int(wanted.sum().item()),actual_changed=int(changed.sum().item()),unchanged_despite_fp32_change=int((wanted&~changed).sum().item()),erased_by_storage_cast_alone=int((wanted&(shadow.to(before.dtype).float()==before.float())).sum().item()),max_actual_shadow_difference=float((p.detach().float()-shadow).abs().max().item()))
    return result


def movement(model,before):
    return {n:dict(elements=p.numel(),changed=int((p.detach()!=before[n]).sum().item())) for n,p in embeddings(model).items()}
