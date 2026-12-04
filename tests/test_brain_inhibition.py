"""The inhibition analysis must give the known answer on made-up data, including when a safeguard
should stop it from giving one."""
import os
import sys
import unittest
import zlib

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]

import brain_inhibition as W  # noqa: E402


def fake(learn=0.0, both=0.0, recall=0.0, confuse=0.0, leak=0.0, gain=0.2, noise=0.004, bad_code=False,
         leak_levels=W.LEVELS, sites=W.SITES, rep=0):
    """learn: change in gain when weak while learning (seen in every test of that copy);
    both: extra change when also weak at recall; recall: change when weak only at recall;
    confuse: change in the similar-pair margin when weak in both; leak: leftover after the rest."""
    R = {}
    for c in W.conditions():
        site, x, on = c
        weak = site != "normal" and site in sites
        rows = []
        for s in range(12):
            rng = np.random.default_rng(zlib.crc32(repr((c, s, rep)).encode()))
            e = lambda: rng.normal(0, noise)  # noqa: E731
            lk = leak if weak and x in leak_levels else 0.0
            own = 0.3 + 0.02 * np.sin(s) + lk + ((gain + (learn if weak else 0.0)) if on else 0.0) + e()
            base = dict(own=own, own_d=own + e(), own_s=own + e(), pair_margin=0.1 + 0.01 * np.cos(s) + e(),
                        right_d=0.8, right_s=0.7, enc=0.5, ca3_hz=2.0, dg_hz=2.0)
            tests = {"none": base}
            if site == "normal":
                for ss in W.SITES:
                    for xx in W.LEVELS:
                        d = recall if (on and ss in sites) else 0.0
                        tests[f"{ss}@{xx}"] = dict(base, own=base["own"] + d + e(), pair_margin=base["pair_margin"] + e())
            else:
                tests["same"] = dict(base, own=base["own"] + (both if on and weak else 0.0) + e(),
                                     pair_margin=base["pair_margin"] + (confuse if on and weak else 0.0) + e())
            rows.append(dict(tests=tests, up=1.0 if on else 0.0, down=0.5 if on else 0.0, learn_dg_hz=2.0,
                             learn_ca3_hz=2.0, ahp_end=1.0, ahp_rested=0.0,
                             code_id=f"{s}{'x' if bad_code and site != 'normal' else ''}"))
        R[c] = rows
    return R


QS = ("q1", "q2", "q3", "q4")


class TestInhibition(unittest.TestCase):
    def ask(self, site="dg", **kw):
        return W.analyse(fake(**kw))[site]

    def test_no_effect(self):
        o = self.ask()
        self.assertEqual({o[q] for q in QS}, {"no clear effect"})
        self.assertEqual(o["n_clean"], 5)

    def test_no_effect_rarely_gives_a_false_alarm(self):
        n, wrong = 300, dict.fromkeys(QS, 0)
        for i in range(n):
            a = W.analyse(fake(rep=i))
            for s in W.SITES:
                for q in QS:
                    wrong[q] += a[s][q] != "no clear effect"
        for q in QS:      # upper limit on the true rate in either direction (spec, 2026-12-01)
            self.assertLess(wrong[q] / (2 * n), 0.118, q)

    def test_learning_only_shows_in_both_and_learning(self):
        o = self.ask(learn=-0.1)
        self.assertEqual((o["q1"], o["q2"], o["q3"]), ("the gain from learning is reduced",) * 2 + ("no clear effect",))

    def test_recall_only(self):
        o = self.ask(recall=-0.1)
        self.assertEqual((o["q1"], o["q2"], o["q3"]), ("no clear effect",) * 2 + ("the gain from learning is reduced",))

    def test_an_effect_at_recall_in_the_disease_case(self):
        o = self.ask(both=0.1)
        self.assertEqual((o["q1"], o["q2"]), ("the gain from learning is increased", "no clear effect"))

    def test_confusion(self):
        self.assertEqual(self.ask(confuse=-0.05)["q4"], "similar memories are more confused")

    def test_sites_are_separate(self):
        a = W.analyse(fake(learn=-0.1, sites=("ca3",)))
        self.assertEqual(a["dg"]["q2"], "no clear effect")
        self.assertEqual(a["ca3"]["q2"], "the gain from learning is reduced")

    def test_leftover_blocks_verdicts_that_follow_weak_learning(self):
        o = self.ask(learn=-0.1, recall=-0.1, leak=0.05)
        self.assertEqual((o["n_clean"], o["q1"], o["q2"], o["q4"]), (0, "not testable", "not testable", "not testable"))
        self.assertEqual(o["q3"], "the gain from learning is reduced")     # no weak learning before it

    def test_only_clean_levels_count(self):
        o = self.ask(learn=-0.1, leak=0.05, leak_levels=W.LEVELS[:2])
        self.assertEqual((o["n_clean"], o["q2"]), (3, "the gain from learning is reduced"))
        o = self.ask(learn=-0.1, leak=0.05, leak_levels=W.LEVELS[:3])
        self.assertEqual((o["n_clean"], o["q2"]), (2, "not testable"))

    def test_no_learning_or_mixed_codes_stops_every_verdict(self):
        for kw in (dict(gain=0.0), dict(bad_code=True)):
            o = self.ask(learn=-0.1, recall=-0.1, **kw)
            self.assertEqual({o[q] for q in QS}, {"not testable"})

    def test_report_can_be_written(self):
        text = W.report(fake(learn=-0.1), list(range(12)), "test")
        self.assertIn("Experiment valid (both of the above):** yes", text)
        self.assertEqual(text.count("## "), 2)

    def test_design(self):
        self.assertEqual(len(set(W.conditions())), 22)
        self.assertGreaterEqual(W.REST_MS, 10 * 1500)
        self.assertFalse(set(W.SEEDS) & set(W.CHECK_SEEDS))
        self.assertFalse(set(W.SEEDS) & set(range(11, 133)), "seeds must be new")
        self.assertEqual(W.dial("dg", 0.3), dict(dg=0.7, ca3=1.0))
        self.assertEqual(W.dial("normal", 0.0), dict(dg=1.0, ca3=1.0))
        self.assertEqual(sorted(W.partner(W.partner(k)) for k in range(4, 12)), list(range(4, 12)))


if __name__ == "__main__":
    unittest.main()
