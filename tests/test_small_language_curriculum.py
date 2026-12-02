import unittest
from scripts.build_small_language_curriculum import select_stories, arithmetic

class SmallLanguageTests(unittest.TestCase):
    def test_incomplete_tail_and_near_duplicate(self):
        text=' '.join('word'+str(i) for i in range(90))+'.'
        similar=text.replace('word40','replacement')
        raw=(text+'<|endoftext|>'+similar+'<|endoftext|>'+text).encode()
        rows,audit=select_stories(raw)
        self.assertEqual(len(rows),1)
        self.assertEqual(audit['complete_source_records'],2)
        self.assertEqual(audit['rejected']['near_duplicate'],1)

    def test_arithmetic_split_and_answers(self):
        rows=arithmetic();splits={}
        for r in rows:
            expected=r['a']+r['b'] if r['operation']=='add' else r['a']-r['b']
            self.assertEqual(r['answer'],expected)
            key=(r['a'],r['b'])
            self.assertEqual(splits.setdefault(key,r['split']),r['split'])
        self.assertEqual(len(rows),1200)

if __name__=='__main__':unittest.main()
