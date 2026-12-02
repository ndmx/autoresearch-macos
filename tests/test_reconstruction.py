import json
import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pyarrow as pa
import pyarrow.parquet as pq

import prepare
from scripts.rebuild_corpus import build
from scripts.run_reconstructed import with_constants


class ReconstructionTests(unittest.TestCase):
    def test_explicit_splits_keep_whole_training_and_validation_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            train=Path(tmp)/'train.txt';val=Path(tmp)/'val.txt'
            train.write_text('training-only ending');val.write_text('held-out document')
            with patch.object(prepare,'CUSTOM_CORPUS',str(train)), patch.object(prepare,'CUSTOM_VALIDATION_CORPUS',str(val)):
                self.assertEqual(list(prepare.text_iterator()),['training-only ending'])
                self.assertEqual(next(prepare._document_batches('train'))[0],['training-only ending'])
                self.assertEqual(next(prepare._document_batches('val'))[0],['held-out document'])

    def test_missing_explicit_validation_file_fails_before_training(self):
        with tempfile.TemporaryDirectory() as tmp:
            train=Path(tmp)/'train.txt';train.write_text('valid training data')
            with patch.object(prepare,'CUSTOM_CORPUS',str(train)), patch.object(prepare,'CUSTOM_VALIDATION_CORPUS',str(Path(tmp)/'missing.txt')):
                with self.assertRaisesRegex(FileNotFoundError,'Validation corpus'):
                    prepare.train_tokenizer()

    def test_snapshot_overrides_only_requested_top_level_constants(self):
        source='DEPTH = 5  # original\nX = 3\ndef f():\n    DEPTH = 9\n    return DEPTH\n'
        result=with_constants(source,{'DEPTH':4})
        namespace={};exec(result,namespace)
        self.assertEqual(namespace['DEPTH'],4)
        self.assertEqual(namespace['X'],3)
        self.assertEqual(namespace['f'](),9)
        with self.assertRaises(ValueError):with_constants(source,{'MISSING':4})

    def test_rebuild_is_repeatable_deduplicated_and_disjoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source.parquet'
            pq.write_table(pa.table({'text':[f'document {i}' for i in range(40)]+['document 1']}),source)
            recipe=root/'recipe.json'
            recipe.write_text(json.dumps({'seed':'fixed','sources':[{'repo':'fixture','revision':'fixed','file':'source.parquet','fields':['text'],'max_rows':41}]}))
            with patch('scripts.rebuild_corpus.hf_hub_download',return_value=str(source)):
                build(recipe,root/'a');build(recipe,root/'b')
                with self.assertRaises(FileExistsError):build(recipe,root/'a')
            for name in ['train.txt','validation.txt','manifest.json']:
                self.assertEqual((root/'a'/name).read_bytes(),(root/'b'/name).read_bytes())
            train=set(json.loads((root/'a/train.document-hashes.json').read_text()))
            val=set(json.loads((root/'a/validation.document-hashes.json').read_text()))
            self.assertFalse(train & val)
            self.assertEqual(len(train | val),40)


class CurrentAnalysisTests(unittest.TestCase):
    def execute_notebook(self, root):
        notebook=json.loads((Path(__file__).resolve().parents[1]/'analysis.ipynb').read_text())
        namespace={}
        with patch.dict(os.environ, {'AUTORESEARCH_ROOT':str(root)}), contextlib.redirect_stdout(io.StringIO()):
            for cell in notebook['cells']:
                if cell['cell_type']=='code':
                    exec(compile(''.join(cell['source']),'analysis.ipynb','exec'),namespace)
        return namespace

    def test_notebook_orders_recorded_history_and_reads_corpus_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);records=root/'docs/records';records.mkdir(parents=True)
            (records/'experiments.json').write_text(json.dumps([
                {'committed_at':'2026-03-17T12:00:00Z','experiment':2,'phase_explicit':1,'val_bpb':0.9},
                {'committed_at':'2026-03-12T12:00:00Z','experiment':1,'phase_explicit':1,'val_bpb':1.0},
            ]))
            (records/'corpus-manifest.json').write_text(json.dumps({'outputs':{
                'train':{'documents':19,'bytes':100,'sha256':'train-hash'},
                'validation':{'documents':1,'bytes':10,'sha256':'val-hash'},
            },'sources':[]}))
            namespace=self.execute_notebook(root)
        self.assertEqual(namespace['history_df']['experiment'].tolist(),[1,2])
        self.assertEqual(namespace['corpus_table']['documents'].sum(),20)

    def test_current_notebook_handles_no_runs_without_missing_tsv(self):
        with tempfile.TemporaryDirectory() as tmp:
            namespace=self.execute_notebook(Path(tmp))
        self.assertTrue(namespace['df'].empty)
        self.assertTrue(namespace['comparison_table'].empty)

    def test_current_notebook_separates_budgets_and_excludes_failed_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name,score,budget,status in [('baseline',1.5,300,'completed'),('improved',1.4,300,'completed'),('different-budget',0.5,600,'completed'),('failed',0.1,300,'failed'),('different-seed',0.2,300,'completed'),('resumed',0.3,300,'completed')]:
                folder=root/'runs'/name;folder.mkdir(parents=True)
                (folder/'run.json').write_text(json.dumps({
                    'seed':43 if name=='different-seed' else 42,'runner_schema':2,'resumed':name=='resumed',
                    'status':status,'metrics':{'val_bpb':score,'num_steps':10},
                    'prepare_overrides':{'TIME_BUDGET':budget,'EVAL_TOKENS':65536},
                    'corpus_manifest_sha256':'same-corpus','tokenizer_sha256':{'tokenizer.pkl':'same-tokenizer'},
                    'source_sha256':{'prepare.py':'same-loader'},'packages':{'torch':'2.6.0'},'platform':'test',
                }))
            namespace=self.execute_notebook(root)
        self.assertEqual(len(namespace['df']),6)
        table=namespace['comparison_table']
        self.assertEqual(len(table),1)
        self.assertEqual(table.iloc[0]['best_run'],'improved')
        self.assertEqual(table.iloc[0]['runs'],2)


if __name__=='__main__':unittest.main()
