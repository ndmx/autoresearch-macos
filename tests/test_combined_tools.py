import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from combined_tools import run_combined,render_value,parse_route,routing_messages
from tool_learning import BoundTools
class CombinedTests(unittest.TestCase):
    def test_exact_calculator(self):
        r=run_combined('6*5',None,lambda _: '{"route":"calculator"}',lambda _: '{"tool":"calculator","arguments":{"expression":"6*5"}}',BoundTools());self.assertEqual(r['answer'],'30');self.assertEqual(r['source'],'host_rendered_tool_value')
    def test_clarify_never_calls_specialist(self):
        def bad(_):self.fail('Specialist called')
        r=run_combined('Where is it?',None,lambda _: '{"clarify":{"field":"entity","question":"Which entity?"}}',bad,BoundTools());self.assertEqual(r['trace'],[])
    def test_direct(self):
        r=run_combined('Repeat hi',None,lambda _: '{"answer":"hi"}',None,BoundTools());self.assertEqual(r['answer'],'hi')
    def test_wrong_tool_blocked(self):
        r=run_combined('q',None,lambda _: '{"route":"history"}',lambda _: '{"tool":"calculator","arguments":{"expression":"2+2"}}',BoundTools());self.assertEqual(r['status'],'invalid_specialist_action');self.assertEqual(r['trace'],[])
    def test_no_answer_fallback(self):
        r=run_combined('q',None,lambda _: '{"route":"calculator"}',lambda _: '{"answer":"4"}',BoundTools());self.assertEqual(r['status'],'invalid_specialist_action')
    def test_tool_error_not_answer(self):
        r=run_combined('q',None,lambda _: '{"route":"calculator"}',lambda _: '{"tool":"calculator","arguments":{"expression":"1/0"}}',BoundTools());self.assertEqual(r['status'],'tool_error');self.assertNotIn('answer',r)
    def test_unheld_not_earlier_holder(self):
        r=dict(ok=True,source='validated_journal_replay',result=dict(status='unheld',value=None,evidence=[dict(sentence='Leo held key')]))
        self.assertEqual(render_value(r),'unheld')
    def test_switch_error_does_not_relabel_previous_generation(self):
        from combined_runtime import SwitchingExtractor
        from unittest.mock import patch
        from tracker_service import GenerationError
        engine=object.__new__(SwitchingExtractor);engine.generations=[dict(adapter='baseline')]
        engine.select=lambda arm:setattr(engine,'active',arm)
        with patch('combined_runtime.ToolExtractor.__call__',side_effect=GenerationError('context cap')):
            with self.assertRaises(GenerationError):engine.generate('trained',[])
        self.assertEqual(engine.generations,[dict(adapter='baseline')])
    def test_real_history_held_result(self):
        import tempfile
        from tracker_journal import run_journal
        from direct_events import sentence_event
        from tracker_history import HistoryTool
        task=dict(people=['Leo'],rooms=['hall'],objects=['key'],sentences=['Leo moves to the hall.','The key is in the hall.','Leo picks up the key.'])
        events=iter(sentence_event(s,task) for s in task['sentences'])
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'journal.json';run_journal(task,lambda _:json.dumps(next(events)),path,dict(source='test'))
            result=HistoryTool(task,path).dispatch(dict(tool='history',arguments=dict(kind='holder',entity='key')))
            self.assertEqual(render_value(result),'Leo')
    def test_held_renders_person(self):
        self.assertEqual(render_value(dict(ok=True,source='validated_journal_replay',result=dict(status='held',value='Maya'))),'Maya')
    def test_unknown_distinct_from_unheld(self):
        self.assertEqual(render_value(dict(ok=True,source='validated_journal_replay',result=dict(status='unknown',value=None))),'unknown')
    def test_failed_result_cannot_render(self):
        with self.assertRaises(ValueError):render_value(dict(ok=False,result=dict(value='4')))
    def test_strict_route(self):
        for text in ['{"route":"shell"}','{"route":"history","route":"calculator"}','{"tool":"calculator","arguments":{}}']:
            with self.assertRaises(ValueError):parse_route(text)
    def test_prompt_has_no_labels(self):
        c=dict(people=['A'],rooms=['B'],objects=['C'],committed_steps=1,expected='SECRET',sentences=['SECRET'])
        self.assertNotIn('SECRET',str(routing_messages('question',c)))
if __name__=='__main__':unittest.main()
