"""The grader must reward and punish exactly what it claims to."""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, paired_difference, run_life, score_life  # noqa: E402
from ame.memory import MemorySystem, SeenObservation  # noqa: E402
from ame.systems.reference import Amnesic, FirstImpression  # noqa: E402
from ame.world import generate_lives  # noqa: E402


class Oracle(MemorySystem):
    """Cheats by reading the answer key. Test use only."""
    name = "oracle"

    def __init__(self, life):
        self.life = life

    def reset(self):
        pass

    def observe(self, obs):
        pass

    def answer(self, q):
        day = q.at_day if q.at_day is not None else q.day
        return self.life.truth(q.slot, day)

    def size(self):
        return 0


class Peeker(MemorySystem):
    """Tries to read hidden fields -- must be impossible."""
    name = "peeker"

    def reset(self):
        self.seen = []

    def observe(self, obs):
        self.seen.append(obs)

    def answer(self, q):
        return None

    def size(self):
        return 0


class TestGrader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lives = generate_lives(15, seed=500)

    def test_oracle_is_perfect(self):
        for life in self.lives:
            s = score_life(life, run_life(Oracle(life), life))
            for m in ("overall", "current_acc", "past_acc", "important_recall",
                      "trivial_recall", "abstain_rate"):
                self.assertAlmostEqual(s[m], 1.0, msg=m)
            self.assertEqual(s["stale_rate"], 0.0)
            self.assertEqual(s["misled_rate"], 0.0)

    def test_amnesic_knows_nothing_but_is_honest(self):
        r = evaluate([Amnesic()], self.lives)[0]
        self.assertEqual(r.mean("current_acc"), 0.0)
        self.assertEqual(r.mean("important_recall"), 0.0)
        self.assertEqual(r.mean("abstain_rate"), 1.0)
        self.assertEqual(r.mean("stale_rate"), 0.0)
        self.assertEqual(r.mean("mean_size"), 0.0)

    def test_first_impression_is_stale(self):
        r = evaluate([FirstImpression()], self.lives)[0]
        self.assertGreater(r.mean("stale_rate"), 0.5)
        self.assertLess(r.mean("current_acc"), 0.9)

    def test_no_hidden_fields_reach_the_system(self):
        p = Peeker()
        run_life(p, self.lives[0])
        self.assertTrue(all(isinstance(o, SeenObservation) for o in p.seen))
        for hidden in ("kind", "true_salience"):
            self.assertFalse(hasattr(p.seen[0], hidden))

    def test_unknown_questions_are_disguised(self):
        from ame.memory import visible_query
        for life in self.lives:
            for q in life.queries:
                self.assertIn(visible_query(q).kind, ("current", "past", "episode"))

    def test_budget_is_enforced(self):
        from ame.evaluate import BudgetExceeded
        with self.assertRaises(BudgetExceeded):
            run_life(FirstImpression(), self.lives[0], budget=10)
        run_life(Amnesic(), self.lives[0], budget=0)      # holding nothing is always legal

    def test_paired_difference(self):
        a, b = evaluate([FirstImpression(), Amnesic()], self.lives)
        d = paired_difference(a, b, "current_acc")
        self.assertGreater(d["diff"], 0)
        self.assertLess(d["p"], 0.001)
        self.assertTrue(math.isfinite(a.ci("current_acc")))


if __name__ == "__main__":
    unittest.main()
