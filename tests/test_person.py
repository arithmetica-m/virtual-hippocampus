"""The person-fitted memory model: the disease order, the estimator, the planner's safety rule."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.person.estimator import Estimator  # noqa: E402
from ame.person.model import Params, SimPatient, damage, make_memories  # noqa: E402
from ame.person.planner import Planner  # noqa: E402


class TestPersonModel(unittest.TestCase):
    def test_hippocampus_is_damaged_before_cortex(self):
        prm = Params()
        d_h, d_c = damage([0.2, 0.5, 1.0], prm)
        self.assertGreater(d_h[0], 0.0)
        self.assertEqual(d_c[0], 0.0)              # early stage: cortex untouched
        self.assertEqual(d_h[1], 1.0)              # mid stage: hippocampus fully damaged
        self.assertEqual(d_c[2], 1.0)

    def test_recent_events_are_lost_before_old_memories(self):
        prm, rng = Params(), np.random.default_rng(0)
        formed, emotion, _ = make_memories(200, rng)
        p = SimPatient(formed, emotion, 0.25, 0.0, prm, rng)
        ok = p.can_recall()
        self.assertGreater(ok[formed < -3650].mean(), ok[formed > -60].mean() + 0.2)

    def test_estimate_gets_closer_with_evidence(self):
        """A patient far from the starting guess (true stage ~0.1, starting guess 0.35)."""
        prm, rng = Params(), np.random.default_rng(3)
        formed, emotion, _ = make_memories(80, rng, n_new=40, days=120)
        p = SimPatient(formed, emotion, 0.08, 0.0005, prm, rng)
        e = Estimator(formed, emotion, prm, n=300, seed=3)
        first = abs(e.stage()[0] - p.s)
        for _ in range(120):
            for i in rng.choice(np.flatnonzero(p.active()), 3, replace=False):
                e.update(int(i), p.show(int(i)))
            p.end_day()
            e.end_day()
        est, lo, hi = e.stage()
        self.assertGreater(first, 0.2)             # it started far away
        self.assertLess(abs(est - p.s), 0.12)      # and ended close
        self.assertLess(hi - lo, 0.4)              # and surer than at the start

    def test_predictions_are_probabilities(self):
        rng = np.random.default_rng(1)
        formed, emotion, _ = make_memories(50, rng)
        e = Estimator(formed, emotion, n=100, seed=1)
        q = e.recall_probability()
        self.assertTrue(np.all((q >= 0) & (q <= 1 + 1e-9)))
        self.assertTrue(0.0 <= e.predict(0)[0] <= 1.0)

    def test_planner_only_shows_what_is_likely_to_succeed(self):
        class Fake:                                # an estimator with known beliefs
            def recall_probability(self):
                return np.array([0.9, 0.2, 0.7, 0.1, 0.6])
        importance = np.array([0.5, 1.0, 0.5, 1.0, 0.5])
        pick = Planner("model", importance, k=3).choose(0.0, np.ones(5, bool), Fake())
        self.assertNotIn(1, pick)                  # important, but would probably fail
        self.assertNotIn(3, pick)


if __name__ == "__main__":
    unittest.main()
