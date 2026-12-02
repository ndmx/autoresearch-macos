import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from run_support import load_config, validate_config, atomic_write, config_digest
from scripts.run_reconstructed import setup_run, supervise

ROOT = Path(__file__).resolve().parents[1]


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(ROOT / 'experiment.json')

    def test_rejects_unknown_nonfinite_and_invalid_shapes(self):
        cases = [('typo',1),('training_seconds',float('nan')),('seed',True)]
        for key,value in cases:
            candidate=copy.deepcopy(self.config);candidate[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate_config(candidate)
        for key,value in [('N_KV_HEAD',2),('DEVICE_BATCH_SIZE',8),('DROPOUT',1),('ADAM_BETAS',[0.9,float('nan')])]:
            candidate=copy.deepcopy(self.config);candidate['train'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate_config(candidate)

    def test_eval_tokens_follow_actual_microbatch_size(self):
        candidate=copy.deepcopy(self.config)
        candidate['train']['DEVICE_BATCH_SIZE']=1
        candidate['evaluation_tokens']=2048
        self.assertIs(validate_config(candidate),candidate)
        candidate['evaluation_tokens']=2049
        with self.assertRaises(ValueError):validate_config(candidate)

    def test_snapshot_uses_config_without_hidden_train_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ['train.py','prepare.py','run_support.py','uv.lock']:
                (root/name).write_bytes((ROOT/name).read_bytes())
            corpus=root/'data/test';corpus.mkdir(parents=True)
            (corpus/'train.txt').write_text('train')
            (corpus/'validation.txt').write_text('validation')
            from run_support import file_digest
            (corpus/'manifest.json').write_text(json.dumps({'outputs':{
                'train':{'file':'train.txt','sha256':file_digest(corpus/'train.txt')},
                'validation':{'file':'validation.txt','sha256':file_digest(corpus/'validation.txt')},
            }}))
            (corpus/'train.document-hashes.json').write_text('["train"]')
            (corpus/'validation.document-hashes.json').write_text('["validation"]')
            self.config['corpus']=str(corpus)
            self.config['train']['WEIGHT_DECAY']=0.123
            with patch('scripts.run_reconstructed.ROOT',root):
                folder,effective,metadata=setup_run(self.config)
            saved=load_config(folder/'experiment.json')
            self.assertEqual(saved['train']['WEIGHT_DECAY'],0.123)
            self.assertEqual(saved,effective)
            self.assertEqual(metadata['experiment_sha256'],config_digest(saved))
            self.assertEqual((folder/'train.py').read_bytes(),(root/'train.py').read_bytes())


class AtomicAndProcessTests(unittest.TestCase):
    def test_failed_write_preserves_previous_checkpoint_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'checkpoint.pt';path.write_bytes(b'previous')
            def broken(handle):
                handle.write(b'incomplete')
                raise OSError('simulated interruption')
            with self.assertRaises(OSError):atomic_write(path,broken)
            self.assertEqual(path.read_bytes(),b'previous')
            self.assertEqual(list(Path(tmp).iterdir()),[path])

    def test_supervisor_logs_output_and_returns_failure_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            log=Path(tmp)/'child.log'
            code,stopped,timed_out=supervise([sys.executable,'-u','-c','print("live output"); raise SystemExit(7)'],tmp,log,5)
            self.assertEqual(code,7)
            self.assertFalse(stopped or timed_out)
            self.assertIn('live output',log.read_text())

    def test_timeout_forwards_graceful_signal_and_reaps_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            script='import signal,time,sys; signal.signal(signal.SIGINT, lambda *_: sys.exit(130)); print("ready",flush=True); time.sleep(60)'
            code,stopped,timed_out=supervise([sys.executable,'-u','-c',script],tmp,Path(tmp)/'child.log',0.5)
            self.assertEqual(code,130)
            self.assertTrue(stopped and timed_out)


if __name__=='__main__':unittest.main()
