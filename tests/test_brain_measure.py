"""Checks for the follow-up controls: the dials do only what they claim to do."""
import importlib
import json
import os
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

from ame.brain.cells import Receptors  # noqa: E402
from ame.brain.circuit import Hippocampus, Layout, make_patterns  # noqa: E402
from ame.brain.drugs import receptors  # noqa: E402
from ame.brain.measure import Inhibition, activity, input_only, learn, recall, recall_quick, score  # noqa: E402


FROZEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "frozen_setting.json")


def frozen():
    """The real frozen circuit: an untuned one learns nothing, so it would prove nothing."""
    with open(FROZEN) as f:
        return Hippocampus(Layout(**json.load(f)["kw"]), seed=21)


def weights(h):
    return {k: np.array(h.S[k].w_plastic) for k in h.learning}


class TestScores(unittest.TestCase):
    def test_silent_recall_is_never_right(self):
        codes = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0])]
        self.assertEqual(score(np.zeros(3), codes, 0)["right"], 0.0)
        self.assertEqual(score(codes[0], codes, 0)["right"], 1.0)

    def test_input_only_shares_credit_for_a_tie(self):
        pats = [np.arange(0, 20), np.arange(5, 25)]
        self.assertEqual(input_only(np.arange(0, 10), pats, 0), 1.0)
        self.assertEqual(input_only(np.arange(5, 15), pats, 0), 0.5)

    def test_activity_uses_hz_not_spike_counts(self):
        self.assertEqual(activity(np.array([6.0, 0.0]), 500.0), dict(hz=6.0, active=0.5))


class TestDials(unittest.TestCase):
    def test_inhibition_is_separate_and_reversible(self):
        h = frozen()
        before = np.array(h.S["inh"].g_unit_)
        dial = Inhibition(h)
        dial.set(dg=0.5, ca3=1.5)
        dial.set(dg=0.5, ca3=1.5)                       # repeated calls must not add up
        now = np.array(h.S["inh"].g_unit_)
        np.testing.assert_allclose(now[dial.onto["dg"]], before[dial.onto["dg"]] * 0.5)
        np.testing.assert_allclose(now[dial.onto["ca3"]], before[dial.onto["ca3"]] * 1.5)
        dial.set()
        np.testing.assert_array_equal(np.array(h.S["inh"].g_unit_), before)

    def test_switching_drug_and_inhibition_keeps_learned_weights(self):
        h = frozen()
        dial = Inhibition(h)
        p = make_patterns(1, h.L.n_ec, 20, np.random.default_rng(21))[0]
        start = weights(h)
        code, act = learn(h, p)
        kept = weights(h)
        self.assertTrue(any((start[k] != kept[k]).any() for k in kept), "nothing was learned")
        dial.set(dg=0.5, ca3=0.5)
        h.apply(receptors({"scopolamine": 0.5}))
        h.apply(receptors({"ketamine": 0.5}))
        h.apply(Receptors())
        dial.set()
        for k, w in weights(h).items():
            np.testing.assert_array_equal(w, kept[k])
        out, act = recall(h, p[:10])
        self.assertEqual(set(act), {"dg", "ca3"})
        self.assertEqual(out.shape, code.shape)
        for k, w in weights(h).items():                 # testing must not teach
            np.testing.assert_array_equal(w, kept[k])

    def test_quick_recall_matches_recall(self):
        """recall_quick drops only the rest after the cue, so from the same saved state and random
        input it must give exactly the same response, with weak inhibition too."""
        import brian2 as b2
        h = frozen()
        dial = Inhibition(h)
        p = make_patterns(1, h.L.n_ec, 20, np.random.default_rng(21))[0]
        learn(h, p)
        h.net.store("x")
        for dg, ca3 in ((1.0, 1.0), (0.1, 1.0), (1.0, 0.1)):
            got = []
            for f in (recall, recall_quick):
                h.net.restore("x")
                dial.set(dg=dg, ca3=ca3)
                b2.seed(7)
                out, act = f(h, p[:10])
                got.append((np.array(out), act))
            np.testing.assert_array_equal(got[0][0], got[1][0])
            self.assertEqual(got[0][1], got[1][1])
        self.assertGreater(got[0][0].sum(), 0, "a silent response would prove nothing")

    def test_learning_off_changes_no_weights(self):
        h = frozen()
        h.can_learn = False
        start = weights(h)
        learn(h, make_patterns(1, h.L.n_ec, 20, np.random.default_rng(21))[0])
        for k, w in weights(h).items():
            np.testing.assert_array_equal(w, start[k])


class TestOneRecallPerCue(unittest.TestCase):
    """Regression (2026-11-30): recall ran once per stored memory, so each was scored against a
    different response. Every experiment must recall exactly once per cue."""

    def count(self, module, func, args):
        calls = []

        class Fake:
            def __init__(self, layout, seed=0):
                self.L, self.rng = layout, np.random.default_rng(seed)

            def apply(self, *a, **k):
                pass

            def rest(self, *a, **k):
                pass

            def awake_gap(self, *a, **k):
                pass

            def learn(self, p):
                return {"ca3": self.rng.random(50), "dg": self.rng.random(50)}

            def recall(self, cue, **k):
                calls.append(1)
                return self.rng.random(50)

        with mock.patch.object(sys, "argv", ["x"]):
            m = importlib.import_module(module)
        with mock.patch("ame.brain.circuit.Hippocampus", Fake), \
                mock.patch("ame.brain.disease.apply_disease", lambda *a, **k: {}):
            getattr(m, func)(args)
        return len(calls)

    def test_drug_lists(self):
        self.assertEqual(self.count("brain_drugs", "lists_run", (21, {})), 20)

    def test_drug_gap(self):
        self.assertEqual(self.count("brain_drugs", "gap_run", (21, "awake", 0.0)), 10)

    def test_disease(self):
        self.assertEqual(self.count("brain_disease", "run", (21, 0.0, 0.0, 0.0)), 20)


if __name__ == "__main__":
    unittest.main()
