"""Measured MPS cleanup at phase boundaries, never inside the update loop."""
import gc
import torch


def memory_reading():
    torch.mps.synchronize()
    return {'tensor_bytes': torch.mps.current_allocated_memory(),
            'driver_bytes': torch.mps.driver_allocated_memory()}


def clear_phase_cache(label):
    before = memory_reading()
    gc.collect()
    torch.mps.synchronize()
    torch.mps.empty_cache()
    after = memory_reading()
    return {'label': label, 'before': before, 'after': after}
