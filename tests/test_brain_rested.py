"""The rested-circuit analysis must give the known answer on made-up data, including when a
safeguard should stop it from giving one."""
import os
import sys
import unittest
import zlib

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]

import brain_rested as W  # noqa: E402


def fake(learn=0.0, list1=0.0, leak=0.0, recall=0.0, gain=0.27, noise=0.004, bad_code=False, leak_levels=W.LEVELS, rep=0):
    """learn: change in list-2 gain; list1: change in list 1; leak: leftover effect after the rest;
    recall: change in list 1 when the drug is on only at recall."""
    R = {}
    for c in W.conditions():
        d, x, on = c
        rows = []
        for s in range(12):
            rng = np.random.default_rng(zlib.crc32(repr((c, s, rep)).encode()))   # same on every run
            e = lambda: rng.normal(0, noise)  # noqa: E731
            lk = leak if d != "placebo" and x in leak_levels else 0.0
            drug = d != "placebo"
            base = dict(own1=0.5 + 0.02 * np.sin(s) + lk + (list1 if drug and on else 0) + e(),
                        own2=0.28 + 0.02 * np.cos(s) + lk + ((gain + (learn if drug else 0)) if on else 0) + e(),
                        right1=0.8, right2=0.8, enc2=0.5, hz=2.0)
            tests = {"none": base}
            if not drug:
                for dd in W.DRUGS:
                    for xx in W.LEVELS:
                        tests[f"{dd}@{xx}"] = dict(base, own1=base["own1"] + recall + e())
            rows.append(dict(tests=tests, up=1.0 if on else 0.0, down=0.0, learn_hz=2.0, ahp_end=0.0, ahp_rested=0.0,
                             code_id=f"{s}{'x' if bad_code and drug else ''}"))
        R[c] = rows
    return R


class TestRested(unittest.TestCase):
    def ask(self, **kw):
        return W.analyse(fake(**kw))["ketamine"]

    def test_no_effect(self):
        o = self.ask()
        self.assertEqual((o["q1"], o["q2"], o["q3"]), ("no clear effect", "pattern does not hold", "no clear effect"))
        self.assertEqual(o["n_clean"], 5)

    def test_no_effect_rarely_gives_a_false_alarm(self):
        n, wrong = 300, dict(q1=0, q2=0, q3=0)
        for i in range(n):
            a = W.analyse(fake(rep=i))
            for d in W.DRUGS:
                wrong["q1"] += a[d]["q1"] != "no clear effect"
                wrong["q2"] += a[d]["q2"] == "pattern holds"
                wrong["q3"] += a[d]["q3"] != "no clear effect"
        # upper limits on the true rates: 11.8% (either direction) and 5.9% (worse only)
        self.assertLess(wrong["q1"] / (2 * n), 0.118)
        self.assertLess(wrong["q2"] / (2 * n), 0.059)
        self.assertLess(wrong["q3"] / (2 * n), 0.118)

    def test_less_learned_and_list_1_spared(self):
        o = self.ask(learn=-0.15)
        self.assertEqual((o["q1"], o["q2"]), ("less is learned", "pattern holds"))

    def test_harm_to_list_1_breaks_the_pattern_but_not_question_1(self):
        o = self.ask(learn=-0.15, list1=-0.10)
        self.assertEqual((o["q1"], o["q2"]), ("less is learned", "pattern does not hold"))

    def test_noisy_list_1_is_not_called_spared(self):
        rows = self.ask(noise=0.2)["rows"]
        self.assertTrue(any(W.sign(r["list1"]) == 0 and not r["spared"] for r in rows),
                        "no clear drop must not be enough to count as spared")

    def test_leftover_effect_blocks_the_learning_verdict(self):
        o = self.ask(learn=-0.15, leak=0.05)
        self.assertEqual((o["n_clean"], o["q1"], o["q2"]), (0, "not testable", "not testable"))

    def test_only_clean_levels_count(self):
        o = self.ask(learn=-0.15, leak=0.05, leak_levels=W.LEVELS[:2])
        self.assertEqual((o["n_clean"], o["q1"]), (3, "less is learned"))
        o = self.ask(learn=-0.15, leak=0.05, leak_levels=W.LEVELS[:3])
        self.assertEqual((o["n_clean"], o["q1"]), (2, "not testable"))

    def test_recall_effect_is_separate_from_learning(self):
        o = self.ask(recall=-0.2)
        self.assertEqual((o["q1"], o["q3"]), ("no clear effect", "recall of older memories is impaired"))

    def test_no_placebo_learning_or_mixed_codes_stops_every_verdict(self):
        for kw in (dict(gain=0.0), dict(bad_code=True)):
            o = self.ask(learn=-0.15, recall=-0.2, **kw)
            self.assertEqual({o["q1"], o["q2"], o["q3"]}, {"not testable"})

    def test_report_can_be_written(self):
        text = W.report(fake(learn=-0.15), list(range(12)), "test")
        self.assertIn("Experiment valid (both of the above):** yes", text)
        self.assertEqual(text.count("## "), 2)

    def test_design_size(self):
        self.assertEqual(len(W.conditions()), 22)
        self.assertEqual(len(set(W.conditions())), 22)
        self.assertGreaterEqual(W.REST_MS, 10 * 1500)
        self.assertFalse(set(W.SEEDS) & set(W.CHECK_SEEDS))


if __name__ == "__main__":
    unittest.main()
