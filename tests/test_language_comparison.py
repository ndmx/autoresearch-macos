import unittest
from scripts.run_language_comparison import schedule, first_line, score_tasks

class LanguageComparisonTests(unittest.TestCase):
    def test_schedule_has_fixed_endpoints(self):
        self.assertEqual(schedule(0,256),(1.0,.8,.02))
        for actual, expected in zip(schedule(255,256),(.05,.95,0.0)): self.assertAlmostEqual(actual,expected)
    def test_cannot_find_lucky_answer_inside_prose(self):
        rows=[dict(id='a',group='arithmetic',answer=7),dict(id='b',group='arithmetic',answer=7)]
        scores,_=score_tasks(rows,['The answer is 7',' 7\nextra'],{'a','b'})
        self.assertEqual(scores['arithmetic_primary']['correct'],1)
    def test_counterfactual_pair_requires_both(self):
        rows=[dict(id=str(i),group='tracking',category='familiar',problem_group='p',answer='hall') for i in range(2)]
        scores,_=score_tasks(rows,['hall','kitchen'],set())
        self.assertEqual(scores['tracking_all']['correct'],1)
        self.assertEqual(scores['tracking_pairs']['correct'],0)
    def test_missing_output_rejected(self):
        with self.assertRaises(ValueError):score_tasks([dict(id='a')],[],set())
