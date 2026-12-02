import unittest
import torch
from scripts.measure_mini_world_memory import memory_hook


class MemoryInstrumentationTests(unittest.TestCase):
    def test_hook_records_shape_without_replacing_output(self):
        records = []
        def sample(*args):
            records.append(args)
            return {'measurement': 123}
        model = torch.nn.Linear(3, 2)
        x = torch.ones(4, 3)
        expected = model(x)
        handle = model.register_forward_hook(memory_hook(sample))
        actual = model(x)
        self.assertTrue(torch.equal(actual, expected))
        self.assertEqual(records, [('forward', True, [4, 3])])
        actual.sum().backward()
        self.assertIsNotNone(model.weight.grad)
        handle.remove()
