import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from continue_project_memory import schedule, inherit_outputs
from project_memory_data import build_cases

class ContinuationTests(unittest.TestCase):
    def setUp(self):
        self.cases=build_cases()[1]
        self.slots=schedule(self.cases,[])
    def test_skips_saved_and_restarts_interrupted_slot(self):
        saved=[dict(id=i,arm=a) for i,a in self.slots[:3]]
        remaining=schedule(self.cases,saved)
        self.assertEqual(len(remaining),45)
        self.assertEqual(remaining[0],('Cedar-02','raw'))
        self.assertFalse(set(remaining)&set(self.slots[:3]))
    def test_rejects_duplicate_reordered_and_unknown(self):
        for slots in [self.slots[:1]*2,self.slots[1:3],[('unknown','raw')]]:
            with self.assertRaises(ValueError):schedule(self.cases,[dict(id=i,arm=a) for i,a in slots])
    def test_complete_has_no_work(self):
        self.assertEqual(schedule(self.cases,[dict(id=i,arm=a) for i,a in self.slots]),[])

    def test_continuation_does_not_mutate_parent_before_finalization(self):
        parent={'outputs':[dict(id=i,arm=a,result={'answer':'saved'}) for i,a in self.slots[:3]]}
        outputs=inherit_outputs(parent)
        outputs.extend(dict(id=i,arm=a) for i,a in schedule(self.cases,outputs))
        self.assertEqual(len(outputs),48)
        self.assertEqual(outputs[:3],parent['outputs'])
        self.assertEqual(len(parent['outputs']),3)
        outputs[0]['result']['answer']='mutated'
        self.assertEqual(parent['outputs'][0]['result']['answer'],'saved')
