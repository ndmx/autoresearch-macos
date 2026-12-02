import unittest
import numpy as np
from document_data import packed_batches,weighted_records
from scripts.build_mixed_corpus import structured_text,bible_split


class DocumentDataTests(unittest.TestCase):
    def test_long_record_tail_and_cross_row_targets_preserved(self):
        def records():
            yield 'x',np.arange(31)
            while True:yield 'x',np.arange(31,41)
        batches=packed_batches(records(),2,4)
        xs=[];ys=[]
        for _ in range(4):
            x,y=next(batches);xs.extend(x.ravel());ys.extend(y.ravel())
        self.assertEqual(xs,list(range(32)))
        self.assertEqual(ys,list(range(1,33)))

    def test_weighted_stream_repeatable_and_token_balanced(self):
        pools={'a':[np.arange(10)],'b':[np.arange(30)]};weights={'a':.25,'b':.75}
        a=weighted_records(pools,weights,42);b=weighted_records(pools,weights,42);counts={'a':0,'b':0}
        for _ in range(100):
            group,tokens=next(a);other,copy=next(b)
            self.assertEqual(group,other);np.testing.assert_equal(tokens,copy);counts[group]+=len(tokens)
        self.assertAlmostEqual(counts['a']/sum(counts.values()),.25,delta=.02)

    def test_blank_lines_and_qa_kept_together(self):
        row={'question':'What?\n\nExplain.','answer':'First.\n\nSecond.'}
        self.assertEqual(structured_text(row,{'fields':['question','answer']}),'User: What?\n\nExplain.\n\nAssistant: First.\n\nSecond.')

    def test_conversations_keep_order_and_roles(self):
        row={'messages':[{'role':'user','content':'Hi'},{'role':'assistant','content':'Hello\n\nAgain'}]}
        self.assertEqual(structured_text(row,{'fields':['messages']}),'User: Hi\n\nAssistant: Hello\n\nAgain')

    def test_parallel_chapter_split_has_no_translation_input(self):
        self.assertEqual(bible_split(1,1,{(1,1)}),'validation')
        self.assertEqual(bible_split(1,2,{(1,1)}),'train')

    def test_empty_pool_rejected(self):
        with self.assertRaises(ValueError):next(weighted_records({'a':[]},{'a':1}))

if __name__=='__main__':unittest.main()
