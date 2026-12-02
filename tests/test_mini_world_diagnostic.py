import unittest
from scripts.build_mini_world import build, PEOPLE, ROOMS, OBJECTS
from scripts.diagnose_mini_world import transform


class DiagnosticTests(unittest.TestCase):
    def test_transformations_preserve_labels_and_leave_source_unchanged(self):
        import copy
        rows=[r for r in build(train_size=10,category_size=5) if r['split']=='dev' and r['category'] in ('familiar','long')]
        original=copy.deepcopy(rows)
        vocabulary={'people':PEOPLE,'rooms':ROOMS,'objects':OBJECTS}
        for row in rows:
            for variant in ('original','compact','prefix_16','suffix_16'):
                result=transform(row,vocabulary,variant)
                self.assertEqual(result['answer'],row['answer'])
                if variant.endswith('_16'):
                    self.assertEqual(len(result['events']),len(row['events'])+16)
                if variant=='compact':self.assertLessEqual(len(result['events']),len(row['events']))
        self.assertEqual(rows,original)
