"""Each baseline must behave the way its description says."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, run_life  # noqa: E402
from ame.memory import SeenObservation, SeenQuery  # noqa: E402
from ame.systems.baselines import ACTR, FixedDecay, Log, Profile  # noqa: E402
from ame.world import generate_lives  # noqa: E402


def say(i, day, slot, value, retracts=None):
    return SeenObservation(i, day, slot, value, "goal", "", 0.3, False, retracts)


class TestBaselines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lives = generate_lives(8, seed=300)

    def test_all_respect_budget(self):
        for s in (Log(), Profile(), FixedDecay(30), ACTR()):
            for life in self.lives[:3]:
                run_life(s, life, budget=25)      # raises if ever over budget

    def test_log_latest_wins_and_keeps_history(self):
        m = Log()
        m.reset()
        m.observe(say(0, 1, "goal", "medicine"))
        m.observe(say(1, 50, "goal", "cs"))
        self.assertEqual(m.answer(SeenQuery(60, "current", "goal")), "cs")
        self.assertEqual(m.answer(SeenQuery(60, "past", "goal", at_day=10)), "medicine")

    def test_profile_has_no_history_and_obeys_retraction(self):
        m = Profile()
        m.reset()
        m.observe(say(0, 1, "goal", "medicine"))
        m.observe(say(1, 50, "goal", "cs"))
        self.assertEqual(m.answer(SeenQuery(60, "past", "goal", at_day=10)), "cs")
        m.observe(say(2, 55, "goal", None, retracts=1))
        self.assertIsNone(m.answer(SeenQuery(60, "current", "goal")))

    def test_fixed_decay_forgets_after_lifetime(self):
        m = FixedDecay(lifetime=10)
        m.reset()
        m.observe(say(0, 1, "goal", "medicine"))
        m.advance(10)
        self.assertEqual(m.answer(SeenQuery(10, "current", "goal")), "medicine")
        m.advance(12)
        self.assertIsNone(m.answer(SeenQuery(12, "current", "goal")))

    def test_actr_equation(self):
        m = ACTR(d=0.5, tau=-10)
        m.reset()
        for i, t in enumerate((1.0, 5.0, 9.0)):
            m.observe(say(i, t, "goal", "medicine"))
        c = m.chunks[("goal", "medicine")]
        expected = math.log(9 ** -0.5 + 5 ** -0.5 + 1 ** -0.5)   # ages 9, 5, 1 at day 10
        self.assertAlmostEqual(m.strength(c, 10.0), expected, places=10)

    def test_actr_frequency_beats_recency(self):
        """Proactive interference: a much-repeated old value outcompetes a new one."""
        m = ACTR(d=0.5, tau=-10)
        m.reset()
        for i in range(30):
            m.observe(say(i, i + 1, "goal", "medicine"))
        m.observe(say(30, 40, "goal", "cs"))
        m.advance(45)
        self.assertEqual(m.answer(SeenQuery(45, "current", "goal")), "medicine")

    def test_no_baseline_prefers_important_moments(self):
        """The gap the adaptive engine should close: under a budget, baselines keep
        meaningful and trivial moments at about the same rate."""
        for r in evaluate([Log(), Profile(), FixedDecay(60), ACTR(0.7, -4)], self.lives, 40):
            self.assertLess(abs(r.mean("important_recall") - r.mean("trivial_recall")), 0.15)


if __name__ == "__main__":
    unittest.main()
