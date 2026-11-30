"""The analysis must give the known answer on made-up data, before it sees any real data."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]

import brain_when as W  # noqa: E402


def fake(learn=0.0, recall=0.0, floor=0.0, list1=0.0):
    """Made-up results with a known effect of the drug.
    learn / recall: change in the gain from learning when the drug is on in that phase.
    floor: change in completeness with or without learning (so NOT a change in learning)."""
    R = {}
    for c in W.conditions():
        drug, x, when, on = c
        rng = np.random.default_rng(abs(hash((drug, x, when, on))) % 2**32)
        rows = []
        for s in range(12):
            base = 0.02 * np.sin(s)                        # differences between circuits
            g = 0.30 + learn * (when in ("learn", "both")) + recall * (when in ("recall", "both"))
            own2 = 0.20 + base + floor * (when != "none") + (g if on else 0.0) + rng.normal(0, 0.005)
            d2 = (learn + recall) if when == "both" else 0.0
            rows.append(dict(own2=own2, own1=0.5 + base, up=1.0, recall_ca3_hz=2.0,
                             hit2=0.9 + d2 + rng.normal(0, 0.01),
                             hit1=0.8 + (list1 if when == "both" else 0.0) + rng.normal(0, 0.01)))
        R[c] = rows
    return R


class TestAnalysis(unittest.TestCase):
    def verdicts(self, **kw):
        return W.analyse(fake(**kw))["scopolamine"]

    def test_no_effect(self):
        o = self.verdicts()
        self.assertEqual(o["step_verdict"]["learn"], "no clear effect")
        self.assertEqual(o["step_verdict"]["recall"], "no clear effect")
        self.assertEqual(o["rep_verdict"], "fail")

    def test_learning_only(self):
        o = self.verdicts(learn=-0.15)
        self.assertEqual(o["step_verdict"]["learn"], "reduces the gain from learning")
        self.assertEqual(o["step_verdict"]["recall"], "no clear effect")
        self.assertEqual(o["rep_verdict"], "pass")

    def test_recall_can_help_while_learning_is_harmed(self):
        o = self.verdicts(learn=-0.15, recall=0.10)
        self.assertEqual(o["step_verdict"]["learn"], "reduces the gain from learning")
        self.assertEqual(o["step_verdict"]["recall"], "increases the gain from learning")

    def test_a_general_drop_is_not_called_a_learning_effect(self):
        o = self.verdicts(floor=-0.15)
        self.assertEqual(set(o["step_verdict"].values()), {"no clear effect"})
        self.assertTrue(all(W.sign(*v) < 0 for v in o["own2"]["learn"]))

    def test_harm_to_list_1_is_partial_not_a_pass(self):
        self.assertEqual(self.verdicts(learn=-0.15, list1=-0.2)["rep_verdict"], "partial")

    def test_three_levels_are_needed(self):
        self.assertEqual(W.step_verdict([-1, -1, 0, 0, 0]), "no clear effect")
        self.assertEqual(W.step_verdict([-1, -1, -1, 1, 1]), "reduces the gain from learning")
        self.assertEqual(W.rep_verdict([-1, -1, -1, 0, 0], [0, 1, 0, -1, -1]), "pass")

    def test_report_can_be_written(self):
        text = W.report(fake(learn=-0.15), list(range(12)), "test")
        self.assertIn("Re-test of D1", text)
        self.assertIn("Re-test of D3", text)


if __name__ == "__main__":
    unittest.main()
