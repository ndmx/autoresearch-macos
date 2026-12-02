import copy,json,sys,tempfile,unittest
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from tracking_workbench import check_actions,replay,load_cases,summarize,base_report,render,import_confirmation,batch
from tracker_guided_writer import track,plan,deliver
class WorkbenchTests(unittest.TestCase):
 def setUp(self):self.case=json.loads((ROOT/'examples/tracked-plan-location.json').read_text())
 def test_trace_moves_bag_not_outside_object(self):
  trace=replay(self.case);self.assertEqual(trace[0]['state']['bag_room'],'loft');self.assertEqual(trace[-1]['state']['bag_room'],'courtyard');self.assertEqual(trace[-1]['state']['object_room'],'loft');self.assertEqual(set(trace[-1]['changes']),{'bag_room'})
 def test_actions_reject_wrong_room_and_report_index(self):
  v=check_actions(self.case,[dict(op='retrieve',actor='Amira',room='courtyard')]);self.assertFalse(v['valid']);self.assertEqual(v['failed_index'],0)
 def test_actions_complete_only_once(self):
  actions=plan(track(self.case));self.assertTrue(check_actions(self.case,actions)['valid']);self.assertFalse(check_actions(self.case,actions*2)['valid']);self.assertFalse(check_actions(self.case,[])['valid'])
 def test_action_schema_rejects_silent_extra_fields(self):
  a=plan(track(self.case));a[0]['invented']=True;self.assertFalse(check_actions(self.case,a)['valid']);self.assertFalse(check_actions(self.case,{} )['valid'])
 def test_duplicate_ids_rejected(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'cases.json';p.write_text(json.dumps([self.case,self.case]));self.assertRaises(ValueError,load_cases,p)
 def test_fallback_never_becomes_review_success(self):
  r=base_report([self.case],['a','b']);r['cases'][0]['outputs']['a']=dict(draft='bad',delivery=deliver(self.case,'bad'),review=None)
  summarize(r);self.assertEqual(r['summary']['a']['canonical_accepted'],0);self.assertEqual(r['summary']['a']['reviewed'],0);self.assertEqual(r['transitions']['review_fixes'],[])
 def test_manual_regression_separate_from_grammar(self):
  r=base_report([self.case],['a','b']);out=dict(draft='bad',delivery=deliver(self.case,'bad'))
  r['cases'][0]['outputs']={'a':dict(out,review={'pass':True}),'b':dict(out,review={'pass':False})};summarize(r);self.assertEqual(r['transitions']['review_regressions'],[self.case['id']]);self.assertEqual(r['transitions']['canonical_losses'],[])
 def test_import_verifies_saved_evidence(self):
  r=import_confirmation();self.assertEqual(r['summary']['plan-1.7b']['human_correct'],28);self.assertEqual(r['summary']['plan-1.7b']['canonical_accepted'],19);self.assertEqual(len(r['transitions']['review_regressions']),1)
 def test_viewer_embedded_data_escapes_script_closure(self):
  r=base_report([self.case],['a','b']);r['cases'][0]['case']['story']='</script><script>alert(1)</script>'
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'index.html';render(r,p);self.assertNotIn('</script><script>alert(1)',p.read_text());self.assertIn('\\u003c/script',p.read_text())
 def test_batch_stops_after_first_process_failure(self):
  with tempfile.TemporaryDirectory() as t:
   inp=Path(t)/'cases.json';inp.write_text(json.dumps({'cases':[self.case]}));out=Path(t)/'report.json';args=SimpleNamespace(cases=inp,output=out,limit=1,writers=['parent-1.7b','plan-1.7b'])
   with patch('tracking_workbench.subprocess.run',return_value=SimpleNamespace(returncode=1,stderr='Swap growth cap exceeded',stdout='')) as call:
    with self.assertRaises(RuntimeError):batch(args)
    self.assertEqual(call.call_count,1)
   report=json.loads(out.read_text());self.assertEqual(report['status'],'failed');self.assertTrue(out.with_suffix('.html').exists());self.assertEqual(report['summary']['plan-1.7b']['completed'],0)
 def test_batch_persists_provenance_and_refuses_overwrite(self):
  with tempfile.TemporaryDirectory() as t:
   inp=Path(t)/'cases.json';inp.write_text(json.dumps({'cases':[self.case]}));out=Path(t)/'report.json';args=SimpleNamespace(cases=inp,output=out,limit=1,writers=['parent-1.7b','plan-1.7b'])
   result=dict(draft='bad',delivery=deliver(self.case,'bad'))
   with patch('tracking_workbench.subprocess.run',return_value=SimpleNamespace(returncode=0,stderr='',stdout=json.dumps(result))):batch(args)
   report=json.loads(out.read_text());self.assertEqual(report['status'],'completed');self.assertEqual(report['model_provenance']['plan-1.7b']['driver_cap_gib'],11);self.assertIsNone(report['cases'][0]['outputs']['plan-1.7b']['review'])
   with self.assertRaises(ValueError):batch(args)
if __name__=='__main__':unittest.main()
