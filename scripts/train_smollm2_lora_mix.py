"""Bounded LoRA smoke/pilot, with unchanged-parent controls and immutable evidence."""
import argparse,gc,hashlib,importlib.metadata,json,math,random,re,resource,shutil,subprocess,sys,time,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_support import atomic_json,file_digest

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['smoke','pilot'],required=True);ap.add_argument('--seed',type=int,default=42);args=ap.parse_args()
    record_path=ROOT/f'docs/records/smollm2-lora-mix-seed{args.seed}-{args.phase}.json'
    assert not record_path.exists(), 'Preserve existing seed record; choose a new explicit run design'
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import LoraConfig,get_peft_model,get_peft_model_state_dict,set_peft_model_state_dict
    from safetensors.torch import load_file
    torch.set_num_threads(4);torch.manual_seed(args.seed);random.seed(args.seed)
    assert torch.backends.mps.is_available()
    data_path=ROOT/'docs/records/smollm2-lora-mix-data.json';data=json.loads(data_path.read_text())
    if args.phase=='pilot':
        smoke=json.loads((ROOT/'docs/records/smollm2-lora-mix-seed42-smoke.json').read_text());assert smoke['status']=='completed' and smoke['data_sha256']==file_digest(data_path)
    pack=ROOT/'data/smollm2-reference-v1';manifest=json.loads((pack/'download.json').read_text())
    for name,m in manifest['files'].items():assert file_digest(pack/name)==m['sha256']
    run=ROOT/'runs'/(f'smollm2-lora-mix-seed{args.seed}-'+args.phase+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]);run.mkdir()
    for src,dest in [(Path(__file__),'source.py'),(ROOT/'docs/SMOLLM2_LORA_MIX.md','protocol.md'),(data_path,'data.json'),(ROOT/'scripts/build_smollm2_lora_mix.py','build_data.py'),(ROOT/'scripts/check_smollm2_tracking_cases.py','check_cases.py')]:shutil.copy2(src,run/dest)
    started=time.monotonic();memory=[]
    def swap():
        raw=subprocess.check_output(['sysctl','vm.swapusage'],text=True).strip();m=re.search(r'used = ([\d.]+)([MG])',raw);assert m
        return {'raw':raw,'bytes':float(m[1])*(1024**2 if m[2]=='M' else 1024**3)}
    meta=dict(status='running',run=run.name,phase=args.phase,seed=args.seed,revision=manifest['revision'],data_sha256=file_digest(data_path),source_sha256=file_digest(run/'source.py'),protocol_sha256=file_digest(run/'protocol.md'),environment={n:importlib.metadata.version(n) for n in ['torch','transformers','accelerate','peft']},swap_before=swap(),memory=memory)
    def sample(phase):
        torch.mps.synchronize();v=dict(phase=phase,driver=torch.mps.driver_allocated_memory(),tensor=torch.mps.current_allocated_memory(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,swap=swap());memory.append(v)
        assert v['driver']<=8*1024**3,'Driver cap exceeded'
        assert v['rss']<=10*1024**3,'RSS cap exceeded'
        assert v['swap']['bytes']-meta['swap_before']['bytes']<=512*1024**2,'Swap growth cap exceeded'
        assert time.monotonic()-started<(300 if args.phase=='smoke' else 1800),'Time cap exceeded'
    def fingerprint(model,trainable):
        h=hashlib.sha256()
        for name,p in model.named_parameters():
            if p.requires_grad==trainable:h.update(name.encode());h.update(p.detach().cpu().numpy().tobytes())
        return h.hexdigest()
    atomic_json(run/'run.json',meta);print('RUN',run,flush=True)
    try:
        tok=AutoTokenizer.from_pretrained(pack,local_files_only=True)
        base=AutoModelForCausalLM.from_pretrained(pack,local_files_only=True,trust_remote_code=False,torch_dtype=torch.float16,device_map={'':'mps'},attn_implementation='sdpa')
        model=get_peft_model(base,LoraConfig(r=8,lora_alpha=16,lora_dropout=.05,target_modules=['q_proj','v_proj'],bias='none',task_type='CAUSAL_LM'))
        trainable=[p for p in model.parameters() if p.requires_grad]
        assert all('lora_' in n for n,p in model.named_parameters() if p.requires_grad)
        assert all(p.dtype==torch.float32 for p in trainable)
        meta['trainable_parameters']=sum(p.numel() for p in trainable);meta['frozen_parameters']=sum(p.numel() for p in model.parameters() if not p.requires_grad)
        meta['base_before']=fingerprint(model,False);meta['adapter_before']=fingerprint(model,True);sample('loaded')
        def encode(row):
            return tok.apply_chat_template([dict(role='system',content=row['system']),dict(role='user',content=row['prompt'])],tokenize=True,add_generation_prompt=True)
        training=[]
        for row in data['train']:
            prefix=encode(row);target=tok.encode(row['answer'],add_special_tokens=False)+[tok.eos_token_id];ids=prefix+target;assert len(ids)<=256
            training.append((ids,[-100]*len(prefix)+target))
        meta['max_training_tokens']=max(len(t[0]) for t in training)
        def evaluate(rows,max_tokens,label):
            model.eval();result=[]
            with torch.inference_mode():
                for i,row in enumerate(rows):
                    prompt=encode(row);ids=torch.tensor([prompt],device='mps');out=model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=max_tokens,pad_token_id=tok.eos_token_id,eos_token_id=tok.eos_token_id,use_cache=True)
                    new=out[0,len(prompt):].tolist();result.append(dict(**row,completion=tok.decode(new,skip_special_tokens=True),token_ids=new));del ids,out
                    sample(label);atomic_json(run/(label+'.json'),result)
            print(label,'completed',len(result),flush=True);return result
        if args.phase=='pilot':
            with model.disable_adapter():
                evaluate(data['evaluation'],24,'parent_tracking');evaluate(data['retention'],96,'parent_retention')
            gc.collect();torch.mps.empty_cache();sample('parent_done')
        if args.phase=='pilot':
            prior_path=ROOT/('docs/records/smollm2-lora-pilot.json' if args.seed==42 else 'docs/records/smollm2-lora-seed43-pilot.json')
            prior=json.loads(prior_path.read_text());old_adapter=ROOT/'runs'/prior['run']/'adapter/adapter_model.safetensors'
            assert file_digest(old_adapter)==prior['adapter_file_sha256']
            initial={n:t.detach().cpu().clone() for n,t in get_peft_model_state_dict(model).items()}
            old=load_file(old_adapter);assert set(old)==set(initial)
            set_peft_model_state_dict(model,old);assert fingerprint(model,True)==prior['adapter_after']
            meta['old_control_run']=prior['run'];meta['old_control_sha256']=file_digest(old_adapter)
            evaluate(data['evaluation'],24,'old_tracking');evaluate(data['retention'],96,'old_retention')
            set_peft_model_state_dict(model,initial);assert fingerprint(model,True)==meta['adapter_before']
            del initial,old;gc.collect();torch.mps.empty_cache();sample('old_control_restored')
        meta['training_tokens_presented']=0
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False});model.config.use_cache=False;model.train()
        optimizer=torch.optim.AdamW(trainable,lr=2e-4,weight_decay=0,foreach=False);rng=random.Random(args.seed);order=[];losses=[]
        updates=2 if args.phase=='smoke' else 80
        for step in range(updates):
            optimizer.zero_grad(set_to_none=True);step_loss=0
            for micro in range(2):
                if args.phase=='smoke':idx=max(range(len(training)),key=lambda i:len(training[i][0]))
                else:
                    if not order:order=list(range(len(training)));rng.shuffle(order)
                    idx=order.pop()
                ids,labels=training[idx];meta['training_tokens_presented']+=len(ids);x=torch.tensor([ids],device='mps');y=torch.tensor([labels],device='mps')
                out=model(input_ids=x,labels=y,use_cache=False);loss=out.loss;assert torch.isfinite(loss).item(),'Nonfinite loss'
                step_loss+=float(loss.detach())/2;(loss/2).backward();del out,loss,x,y;sample('backward')
            norm=torch.nn.utils.clip_grad_norm_(trainable,1.0,error_if_nonfinite=True)
            assert all(p.grad is None or torch.isfinite(p.grad).all().item() for p in trainable)
            optimizer.step();sample('optimizer');losses.append(dict(step=step+1,loss=step_loss,grad_norm=float(norm)));atomic_json(run/'losses.json',losses)
            if step<2 or (step+1)%10==0:print('STEP',step+1,'LOSS',round(step_loss,4),'DRIVER_GIB',round(memory[-1]['driver']/1024**3,3),flush=True)
        optimizer.zero_grad(set_to_none=True);del optimizer;model.gradient_checkpointing_disable();model.eval();model.config.use_cache=True;gc.collect();torch.mps.empty_cache();sample('trained')
        meta['base_after']=fingerprint(model,False);meta['adapter_after']=fingerprint(model,True)
        assert meta['base_before']==meta['base_after'];assert meta['adapter_before']!=meta['adapter_after']
        model.save_pretrained(run/'adapter',safe_serialization=True)
        saved=load_file(run/'adapter/adapter_model.safetensors');live=get_peft_model_state_dict(model)
        assert set(saved)==set(live)
        assert all(torch.equal(saved[n],live[n].detach().cpu()) for n in saved);del saved,live
        meta['adapter_file_sha256']=file_digest(run/'adapter/adapter_model.safetensors')
        if args.phase=='pilot':
            evaluate(data['evaluation'],24,'adapter_tracking');evaluate(data['retention'],96,'adapter_retention');evaluate(data['train'][:16],24,'adapter_train_sample')
        meta.update(status='completed',steps=updates,losses=losses,seconds=time.monotonic()-started,swap_after=swap(),memory=memory)
        atomic_json(run/'run.json',meta);atomic_json(record_path,meta);print('COMPLETED',run,flush=True)
    except BaseException as e:
        meta.update(status='failed',error=repr(e),seconds=time.monotonic()-started,memory=memory);atomic_json(run/'run.json',meta);atomic_json(record_path,meta);raise
if __name__=='__main__':main()
