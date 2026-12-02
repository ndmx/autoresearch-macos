import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from tool_eval_tasks import build,correct,shortest_paths,metrics
from model_tools import calculate,route
class EvalTests(unittest.TestCase):
 def test_frozen_construction(self):
  rows=build();self.assertEqual(rows,build());self.assertEqual(len(rows),60)
  for r in rows:
   self.assertTrue(correct(r,','.join(r['paths'][0]) if r['category']=='route' else r['expected']))
   if r['category']=='arithmetic':self.assertEqual(calculate(r['expression'])['value'],r['expected'])
   if r['category']=='route':
    self.assertFalse(correct(r,','.join(r['candidate'])))
    for p in r['paths']:self.assertTrue(route(dict(mode='check',edges=[list(e) for e in r['edges']],start=r['start'],goal=r['goal'],path=p))['valid'])
 def test_scoring(self):
  self.assertTrue(correct(dict(category='arithmetic',expected='1/2'),'0.5'))
  self.assertFalse(correct(dict(category='arithmetic',expected='1/2'),'The answer is 0.5'))
  self.assertFalse(correct(dict(category='arithmetic',expected='1/2'),'1/0'))
  self.assertEqual(shortest_paths([('A','B'),('B','A')],'A','C'),[])
 def test_verified_path_must_match_final(self):
  row={'category':'route','paths':[['A','C']]}
  event={'kind':'tool','request':{'tool':'route','arguments':{'mode':'check','path':['A','C']}},'response':{'ok':True,'result':{'valid':True}}}
  result={'trace':[event],'answer':'A,C'}
  self.assertTrue(metrics(row,result)['final_route_verified'])
  result['answer']='A,B,C';self.assertFalse(metrics(row,result)['final_route_verified'])
 def test_failed_call_is_not_successful_selection(self):
  row={'category':'tracking','expected':'hall'}
  result={'answer':None,'trace':[{'kind':'tool','request':{'tool':'world_state','arguments':{}},'response':{'ok':False}}]}
  m=metrics(row,result);self.assertTrue(m['selected_relevant']);self.assertFalse(m['successful_relevant']);self.assertEqual(m['invalid_calls'],1)
if __name__=='__main__':unittest.main()

