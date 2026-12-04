"""The release layer must leave the frozen circuit exactly unchanged when the drug is off."""
import json
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import brian2 as b2  # noqa: E402
from ame.brain.circuit import Hippocampus, Layout, make_patterns  # noqa: E402
from ame.brain.measure import learn  # noqa: E402
from ame.brain.release import ReleaseDrug  # noqa: E402

FROZEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "frozen_setting.json")


def frozen():
    with open(FROZEN) as f:
        return Hippocampus(Layout(**json.load(f)["kw"]), seed=21)


class ReleaseLayer(unittest.TestCase):
    def test_off_is_exactly_the_frozen_circuit(self):
        out = []
        for attach in (False, True):
            h = frozen()
            d = ReleaseDrug(h) if attach else None
            p = make_patterns(1, h.L.n_ec, 20, np.random.default_rng(3))[0]
            b2.seed(5)
            out.append(learn(h, p)[0])
        self.assertTrue((out[0] == out[1]).all())

    def test_on_depletes_and_off_restores_exactly(self):
        h = frozen()
        d = ReleaseDrug(h)
        base = [np.array(s.g_unit_) for s, *_ in d.paths]
        self.assertNotIn("inh", [s.name for s, *_ in d.paths])
        self.assertNotIn("ec_fixed", [s.name for s, *_ in d.paths])   # input held fixed by default
        d.set(0.5)
        b2.seed(5)
        learn(h, make_patterns(1, h.L.n_ec, 20, np.random.default_rng(3))[0])
        self.assertLess(d.available("ca3"), 1.0)
        d.set(0.0)
        self.assertEqual(d.available("ca3"), 1.0)
        for (s, *_), b in zip(d.paths, base):
            self.assertTrue((np.array(s.g_unit_) == b).all())

    def test_level_must_be_below_one(self):
        d = ReleaseDrug(frozen())
        with self.assertRaises(ValueError):
            d.set(1.0)


if __name__ == "__main__":
    unittest.main()
