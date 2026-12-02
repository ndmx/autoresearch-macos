import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from tool_learning import BoundTools,parse_action,run_loop,initial_messages
from tracker_service import GenerationError
class ToolLearningTests(unittest.TestCase):
    def run_actions(self,actions,tools=None,budget=2):
        seq=iter(actions);return run_loop('question',None,lambda _:next(seq),tools or BoundTools(),budget)
    def test_calculator_then_answer(self):
        seen=[]
        def gen(msgs):
            seen.append(msgs)
            return '{"tool":"calculator","arguments":{"expression":"9*8"}}' if len(seen)==1 else '{"answer":"72"}'
        r=run_loop('9 times 8',None,gen,BoundTools());self.assertEqual(r['answer'],'72');self.assertEqual(r['trace'][0]['result']['result']['value'],'72');self.assertIn('72',seen[-1][-1]['content'])
    def test_clarification_no_dispatch(self):
        r=self.run_actions(['{"clarify":{"field":"entity","question":"Which object?"}}']);self.assertEqual(r['trace'],[])
    def test_duplicate_and_extra_rejected(self):
        for s in ['{"answer":"a","answer":"b"}','{"answer":"a","tool":"calculator"}','{"tool":"shell","arguments":{}}','{"answer":null}']:
            with self.assertRaises(ValueError):parse_action(s)
    def test_budget_prevents_third_call(self):
        call='{"tool":"calculator","arguments":{"expression":"1+2"}}';r=self.run_actions([call]*3);self.assertEqual(r['status'],'call_budget');self.assertEqual(len(r['trace']),2)
    def test_error_is_not_success(self):
        r=self.run_actions(['{"tool":"calculator","arguments":{"expression":"1/0"}}','{"answer":"3"}']);self.assertFalse(r['trace'][0]['result']['ok']);self.assertEqual(r['answer'],'3')
    def test_no_solver_fallback(self):
        r=self.run_actions(['{"answer":"wrong"}']);self.assertEqual(r['answer'],'wrong');self.assertEqual(r['trace'],[])
    def test_unbound_history(self):
        r=BoundTools().dispatch(dict(tool='history',arguments=dict(kind='location',entity='key')));self.assertFalse(r['ok'])
    def test_arbitrary_path_rejected(self):
        r=BoundTools().dispatch(dict(tool='calculator',arguments=dict(expression='2+2',path='/tmp/x')));self.assertFalse(r['ok'])
    def test_reference_not_in_prompt(self):
        c=dict(people=['A'],rooms=['room'],objects=['key'],committed_steps=1,expected='SECRET',sentences=['SECRET'])
        self.assertNotIn('SECRET',str(initial_messages('Where?',c)))
    def test_generation_failure(self):
        def bad(_):raise GenerationError('cap')
        self.assertEqual(run_loop('q',None,bad,BoundTools())['status'],'generation_failed')
    def test_invalid_expression_is_tool_error(self):
        r=BoundTools().dispatch(dict(tool="calculator",arguments=dict(expression="2+")));self.assertFalse(r["ok"])
    def test_generated_data_oracles_and_isolation(self):
        from model_tools import ROOT
        data=ROOT/'data/tool-learning-v1'
        if not data.exists():self.skipTest('Local generated data absent')
        train=json.loads((data/'train_cases.json').read_text());ev=json.loads((data/'eval.json').read_text())
        self.assertEqual(len(json.loads((data/'train.json').read_text())),352)
        self.assertFalse({r['question'] for r in train}&{r['question'] for r in ev})
        for row in train+ev:
            if 'request' not in row:continue
            t=BoundTools(row.get('task'),ROOT/row['journal'] if row.get('journal') else None)
            result=t.dispatch(row['request']);self.assertTrue(result['ok'])
            value=result['result'];expected='unknown' if value.get('status')=='unknown' else ('unheld' if value.get('status')=='unheld' else str(value['value']))
            self.assertEqual(expected,row['expected'])
            public=initial_messages(row['question'],row.get('context'))
            if row['category']=='history':self.assertNotIn('sentences',public[-1]['content'])
    def test_zero_budget(self):
        r=self.run_actions(['{"tool":"calculator","arguments":{"expression":"2+2"}}'],budget=0);self.assertEqual(r['trace'],[])
if __name__=='__main__':unittest.main()
