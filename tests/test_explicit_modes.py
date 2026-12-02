import sys,json,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from explicit_modes import run_explicit,validate_request,missing_field
from tool_learning import BoundTools
class ExplicitTests(unittest.TestCase):
    def test_ordinary_uses_only_original(self):
        seen=[]
        def original(msgs):seen.extend(msgs);return 'hello'
        def forbidden(_):self.fail('Specialist invoked')
        r=run_explicit(dict(mode='ordinary',prompt='Repeat hello'),None,original,forbidden,BoundTools());self.assertEqual(r['answer'],'hello');self.assertEqual(seen,[dict(role='user',content='Repeat hello')]);self.assertFalse(r['trace'])
    def test_tool_uses_only_specialist(self):
        def forbidden(_):self.fail('Original invoked')
        r=run_explicit(dict(mode='tool',tool='calculator',prompt='6*7'),None,forbidden,lambda _:'{"tool":"calculator","arguments":{"expression":"6*7"}}',BoundTools());self.assertEqual(r['answer'],'42');self.assertEqual(r['source'],'host_rendered_tool_value')
    def test_missing_entity_does_not_execute(self):
        class Never:
            def dispatch(self,_):raise AssertionError('Should not execute')
        r=run_explicit(dict(mode='tool',tool='history',prompt='Where?'),None,None,lambda _:'{"tool":"history","arguments":{"kind":"location"}}',Never());self.assertEqual(r['clarify']['field'],'entity');self.assertEqual(r['source'],'host_schema_clarification')
    def test_model_clarification(self):
        r=run_explicit(dict(mode='tool',tool='calculator',prompt='Use 2 and 3'),None,None,lambda _:'{"clarify":{"field":"operation","question":"Which operation?"}}',BoundTools());self.assertEqual(r['source'],'model_clarification')
    def test_tool_mode_never_accepts_guessed_answer(self):
        r=run_explicit(dict(mode='tool',tool='calculator',prompt='2+2'),None,None,lambda _:'{"answer":"4"}',BoundTools());self.assertEqual(r['status'],'invalid_proposal')
    def test_wrong_tool_blocked(self):
        r=run_explicit(dict(mode='tool',tool='history',prompt='Where?'),None,None,lambda _:'{"tool":"calculator","arguments":{"expression":"1+1"}}',BoundTools());self.assertEqual(r['status'],'invalid_proposal')
    def test_no_evaluation_fields(self):
        with self.assertRaises(ValueError):validate_request(dict(mode='tool',tool='calculator',prompt='q',expected='4'))
    def test_requires_tool_selection(self):
        with self.assertRaises(ValueError):validate_request(dict(mode='tool',prompt='q'))
    def test_ordinary_forbids_tool(self):
        with self.assertRaises(ValueError):validate_request(dict(mode='ordinary',tool='history',prompt='q'))
    def test_required_fields(self):
        self.assertEqual(missing_field(dict(tool='calculator',arguments={})), 'operation')
        self.assertEqual(missing_field(dict(tool='history',arguments=dict(kind='location',entity='key',at_step=None))), 'time')
        self.assertEqual(missing_field(dict(tool='history',arguments=dict(kind='previous_holder',entity='key'))), 'entity')
    def test_unknown_fields_rejected(self):
        with self.assertRaises(ValueError):missing_field(dict(tool='history',arguments=dict(kind='location',entity='key',path='/tmp/elsewhere')))
    def test_schema_cannot_detect_invented_but_valid_args(self):
        self.assertIsNone(missing_field(dict(tool='calculator',arguments=dict(expression='2+3'))))
    def test_all_gold_history_uses_state_not_status(self):
        from explicit_modes_data import independent_history
        from model_tools import ROOT
        from combined_tools import render_value
        path=ROOT/'data/explicit-modes-v1/eval.json'
        if not path.exists():self.skipTest('Generated local data absent')
        rows=json.loads(path.read_text())
        for r in rows:
            if r['category']!='history':continue
            expected=independent_history(r['task'],r['request']['arguments']);self.assertEqual(r['expected'],expected)
            self.assertEqual(render_value(BoundTools(r['task'],ROOT/r['journal']).dispatch(r['request'])),expected)
if __name__=='__main__':unittest.main()
