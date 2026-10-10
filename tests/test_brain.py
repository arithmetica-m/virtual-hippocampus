"""Brain mode: forgets like people do; AI mode does not."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.systems.brain import BrainMemory, experienced  # noqa: E402


def recall_after(brain, learn, test, n=200, **kw):
    m = BrainMemory(brain=brain, **kw)
    m.reset()
    for i in range(n):
        m.study(f"episode:x{i}", f"v{i}", learn)
    return sum(m.test(f"episode:x{i}", test) == f"v{i}" for i in range(n)) / n


class TestBrainMode(unittest.TestCase):
    def test_ai_mode_never_forgets(self):
        self.assertEqual(recall_after(False, 0.375, 30.375), 1.0)

    def test_brain_mode_forgets_with_time(self):
        self.assertGreater(recall_after(True, 0.375, 1.375), recall_after(True, 0.375, 7.375))

    def test_sleep_counts_less_than_waking_time(self):
        self.assertLess(experienced(0.875, 1.375, 0.1), experienced(0.375, 0.875, 0.1))
        self.assertGreater(recall_after(True, 0.875, 1.375), recall_after(True, 0.375, 0.875))


if __name__ == "__main__":
    unittest.main()
