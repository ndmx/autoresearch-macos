"""Validated experiment configuration and atomic local artifacts."""
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

TRAIN_TYPES = {
    'ASPECT_RATIO': int, 'HEAD_DIM': int, 'WINDOW_PATTERN': str,
    'TOTAL_BATCH_SIZE': int, 'EMBEDDING_LR': float, 'UNEMBEDDING_LR': float,
    'MATRIX_LR': float, 'SCALAR_LR': float, 'WEIGHT_DECAY': float,
    'ADAM_BETAS': list, 'MUON_BETA2': float, 'MUON_NS_STEPS': int,
    'WARMUP_RATIO': float, 'WARMDOWN_RATIO': float, 'FINAL_LR_FRAC': float,
    'GRAD_CLIP': float, 'SOFTCAP': float, 'LABEL_SMOOTHING': float,
    'MLP_RATIO': int, 'VE_GATE_CHANNELS': int, 'ROPE_BASE': float,
    'N_KV_HEAD': int, 'DROPOUT': float, 'SWIGLU': bool, 'EMA_DECAY': float,
    'PARALLEL_ATTN': bool, 'DEPTH': int, 'DEVICE_BATCH_SIZE': int,
    'MUON_MOMENTUM_INITIAL': float, 'MUON_MOMENTUM_FINAL': float,
    'MUON_MOMENTUM_WARMUP': int,
}
TOP_KEYS = {'schema_version','name','corpus','seed','training_seconds','evaluation_tokens','checkpoint_seconds','log_seconds','train'}

def validate_config(config):
    if not isinstance(config,dict) or set(config)!=TOP_KEYS:
        raise ValueError(f'Configuration must contain exactly: {sorted(TOP_KEYS)}')
    if type(config['schema_version']) is not int or config['schema_version']!=1:
        raise ValueError('Unsupported configuration schema')
    for key in ['name','corpus']:
        if not isinstance(config[key],str) or not config[key].strip():raise ValueError(f'{key} must be a nonempty string')
    for key in ['training_seconds','checkpoint_seconds','log_seconds']:
        value=config[key]
        if type(value) not in (int,float) or not math.isfinite(value) or value<=0:raise ValueError(f'{key} must be positive and finite')
    if type(config['seed']) is not int or not 0<=config['seed']<2**32:raise ValueError('seed must be an integer in [0, 2**32)')
    if type(config['evaluation_tokens']) is not int or config['evaluation_tokens']<=0:raise ValueError('evaluation_tokens must be a positive integer')
    train=config['train']
    if not isinstance(train,dict) or set(train)!=set(TRAIN_TYPES):raise ValueError('Unknown or missing training parameter')
    for key,typ in TRAIN_TYPES.items():
        value=train[key]
        if typ is float:
            if type(value) not in (int,float) or not math.isfinite(value) or value<0:raise ValueError(f'{key} must be finite and nonnegative')
        elif type(value) is not typ:
            raise ValueError(f'{key} must be {typ.__name__}')
        elif typ is int and value<=0:raise ValueError(f'{key} must be positive')
    betas=train['ADAM_BETAS']
    if len(betas)!=2 or any(type(v) not in (int,float) or not 0<=v<1 for v in betas):raise ValueError('ADAM_BETAS must contain two values in [0,1)')
    for key in ['DROPOUT','LABEL_SMOOTHING','EMA_DECAY','MUON_BETA2']:
        if train[key]>=1:raise ValueError(f'{key} must be below 1')
    for key in ['MUON_MOMENTUM_INITIAL','MUON_MOMENTUM_FINAL','FINAL_LR_FRAC']:
        if train[key]>1:raise ValueError(f'{key} must not exceed 1')
    if not train['WINDOW_PATTERN'] or set(train['WINDOW_PATTERN'])-set('SL'):raise ValueError('WINDOW_PATTERN must contain only S and L')
    if train['WARMDOWN_RATIO']<=0 or train['WARMUP_RATIO']+train['WARMDOWN_RATIO']>1:raise ValueError('Warmup and warmdown fractions must fit within the training budget')
    width=math.ceil(train['DEPTH']*train['ASPECT_RATIO']/train['HEAD_DIM'])*train['HEAD_DIM']
    heads=width//train['HEAD_DIM']
    if heads % min(train['N_KV_HEAD'],heads):raise ValueError('KV heads must divide attention heads')
    if train['HEAD_DIM']%2 or train['ROPE_BASE']<=0:raise ValueError('RoPE needs an even head dimension and positive base')
    micro=train['DEVICE_BATCH_SIZE']*2048
    if train['TOTAL_BATCH_SIZE']%micro:raise ValueError('TOTAL_BATCH_SIZE must be divisible by device batch size × 2048')
    if config['evaluation_tokens']%micro:raise ValueError('evaluation_tokens must be divisible by device batch size × 2048')
    return config

def load_config(path):
    return validate_config(json.loads(Path(path).read_text()))

def config_digest(config):
    return hashlib.sha256(json.dumps(config,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def file_digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as handle:
        for chunk in iter(lambda:handle.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def atomic_write(path, writer):
    path=Path(path)
    fd,temp=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as handle:
            writer(handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp,path)
    finally:
        if os.path.exists(temp):os.unlink(temp)

def atomic_json(path, value):
    payload=(json.dumps(value,indent=2,allow_nan=False)+'\n').encode()
    atomic_write(path,lambda handle:handle.write(payload))

def atomic_checkpoint(path,value):
    import torch
    atomic_write(path,lambda handle:torch.save(value,handle))
