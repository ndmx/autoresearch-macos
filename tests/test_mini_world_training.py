from types import SimpleNamespace
import unittest
import torch

from mini_world_data import batch, encode_example, generate_answers, prompt_text, shuffled_batches


class Tokenizer:
    enc = SimpleNamespace(encode_single_token=lambda _: 2)
    def get_bos_token_id(self):
        return 0
    def encode(self, text, prepend=None):
        result = [ord(c) + 3 for c in text]
        return result if prepend is None else [prepend] + result
    def decode(self, ids):
        return ''.join(chr(i - 3) for i in ids)


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tokenizer = Tokenizer()
        self.row = {'id': 'a', 'story': 'Maya moves.', 'question': 'Where is the key?',
                    'answer': 'hall', 'category': 'SECRET', 'events': 'SECRET'}
        self.example = encode_example(self.row, self.tokenizer, 256, 16)

    def test_shift_mask_and_stop_target(self):
        example = self.example
        n = len(example['prompt'])
        self.assertEqual(example['y'][:n-1], [-1] * (n-1))
        self.assertEqual(example['y'][n-1:], self.tokenizer.encode(' hall') + [2])
        self.assertEqual(example['x'][:n], example['prompt'])
        self.assertEqual(example['x'][n:], self.tokenizer.encode(' hall'))
        self.assertNotIn('SECRET', prompt_text(self.row))
        changed = dict(self.row, answer='garden', id='different', category='anything')
        self.assertEqual(prompt_text(changed), prompt_text(self.row))

    def test_padding_loss_and_context_rejection(self):
        shorter = dict(self.example, x=[0, 3], y=[-1, 2])
        x, y = batch([self.example, shorter], 0, 'cpu')
        self.assertTrue((y[1, 2:] == -1).all())
        logits = torch.randn(*x.shape, 300, requires_grad=True)
        loss = torch.nn.functional.cross_entropy(logits.flatten(0, 1), y.flatten(), ignore_index=-1)
        reference = torch.nn.functional.cross_entropy(logits[y != -1], y[y != -1])
        self.assertTrue(torch.allclose(loss, reference))
        loss.backward()
        self.assertTrue((logits.grad[y == -1] == 0).all())
        with self.assertRaises(ValueError):
            encode_example(self.row, self.tokenizer, 10, 16)
        with self.assertRaises(ValueError):
            encode_example(self.row, self.tokenizer, 256, 2)

    def test_shuffle_covers_each_epoch_reproducibly(self):
        items = list(range(12))
        first = shuffled_batches(items, 4, 42)
        second = shuffled_batches(items, 4, 42)
        batches = [next(first) for _ in range(6)]
        self.assertEqual(batches, [next(second) for _ in range(6)])
        self.assertEqual(sorted(sum(batches[:3], [])), items)
        self.assertEqual(sorted(sum(batches[3:], [])), items)
        self.assertNotEqual(batches[:3], batches[3:])

    def test_generation_reads_last_real_token_and_its_own_output(self):
        class Model:
            config = SimpleNamespace(sequence_len=50)
            def eval(self):
                pass
            def __call__(self, x):
                logits = torch.full((*x.shape, 128), -10.)
                # Prompt 5 -> 'h' -> stop. Prompt 6 -> 'i' -> stop.
                for b in range(x.shape[0]):
                    for t in range(x.shape[1]):
                        token = {5: ord('h')+3, 6: ord('i')+3}.get(int(x[b,t]), 2)
                        logits[b,t,token] = 10
                return logits
        examples = [{'id': 'a', 'prompt': [0, 5]}, {'id': 'b', 'prompt': [0, 0, 6]}]
        self.assertEqual(generate_answers(Model(), examples, self.tokenizer, 'cpu', 4), {'a':'h','b':'i'})

    def test_real_gpt_padding_preserves_supervised_logits(self):
        import train
        torch.manual_seed(1)
        model = train.GPT(train.GPTConfig(sequence_len=32, vocab_size=20, n_layer=1,
                                         n_head=2, n_kv_head=2, n_embd=32, window_pattern='L'))
        model.init_weights(); model.float(); model.eval()
        with torch.no_grad():
            single = model(torch.tensor([[1, 3, 5]]))
            padded = model(torch.tensor([[1, 3, 5, 0, 0], [1, 4, 5, 6, 7]]))
        self.assertTrue(torch.allclose(single[0], padded[0,:3], atol=1e-6))


if __name__ == '__main__':
    unittest.main()
