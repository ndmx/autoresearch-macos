"""Exercise real resource guards with synthetic measurements; no GPU needed."""
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from tracker_runtime import Extractor
from tool_learning_runtime import ToolExtractor


class ResourceLimitTests(unittest.TestCase):
    def engine(self, swap_mib, limit=512, active_gib=2):
        engine = Extractor.__new__(Extractor)
        engine.max_swap_growth_mib = limit
        engine.initial_swap = 0
        engine.memory = []
        engine.start = time.monotonic()
        engine.swap = lambda: swap_mib * 2**20
        engine.mx = SimpleNamespace(synchronize=lambda: None,
                                    get_peak_memory=lambda: active_gib * 2**30,
                                    get_active_memory=lambda: 1 * 2**30,
                                    get_cache_memory=lambda: 0)
        return engine

    def check(self, engine, rss_gib=1):
        with patch('tracker_runtime.resource.getrusage',
                   return_value=SimpleNamespace(ru_maxrss=rss_gib * 2**30)):
            engine.check()

    def test_previous_failure_now_allowed(self):
        self.check(self.engine(156.12))

    def test_boundary_allowed_and_excess_stops(self):
        self.check(self.engine(512))
        with self.assertRaises(RuntimeError):
            self.check(self.engine(513))

    def test_authorized_two_point_five_gib_limit(self):
        self.check(self.engine(1703.69, limit=2560))
        self.check(self.engine(2560, limit=2560))
        with self.assertRaises(RuntimeError):
            self.check(self.engine(2561, limit=2560))

    def test_legacy_limit_preserved(self):
        with self.assertRaises(RuntimeError):
            self.check(self.engine(156.12, limit=128))

    def test_other_guards_still_stop(self):
        with self.assertRaises(RuntimeError):
            self.check(self.engine(0, active_gib=12))
        with self.assertRaises(RuntimeError):
            self.check(self.engine(0), rss_gib=9)
        engine = self.engine(0)
        engine.start -= 1201
        with self.assertRaises(RuntimeError):
            self.check(engine)

    def test_tool_runtime_forwards_override_and_default(self):
        with patch.object(Extractor, '__init__', return_value=None) as parent:
            ToolExtractor('baseline', max_swap_growth_mib=512)
            parent.assert_called_once_with(max_swap_growth_mib=512)
        with patch.object(Extractor, '__init__', return_value=None) as parent:
            ToolExtractor('baseline')
            parent.assert_called_once_with(max_swap_growth_mib=128)

    def test_invalid_limits_rejected_before_loading_model(self):
        for value in (0, -1, True, float('inf'), '512'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Extractor(max_swap_growth_mib=value)


if __name__ == '__main__':
    unittest.main()
