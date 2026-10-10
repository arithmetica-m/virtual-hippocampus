"""Neural prototype: CA3 completes partial cues; the dentate gyrus separates look-alikes."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.neural import NeuralMemory, random_items  # noqa: E402


class TestNeural(unittest.TestCase):
    def setUp(self):
        self.X = random_items(60)
        self.m = NeuralMemory(n_ca3=600)
        for x in self.X:
            self.m.store(x)

    def test_recalls_from_half_a_cue(self):
        rng = np.random.default_rng(0)
        hits = 0
        for i in range(30):
            c = self.X[i, :200].copy()
            on = np.flatnonzero(c)
            c[rng.choice(on, len(on) // 2, replace=False)] = 0
            hits += self.m.recall(c, list(range(60)), "hpc") == i
        self.assertGreaterEqual(hits, 27)

    def test_losing_neurons_degrades_gradually(self):
        self.m.lesion(0.3)
        hits = sum(self.m.recall(self.X[i, :200], list(range(60)), "hpc") == i for i in range(30))
        self.assertGreaterEqual(hits, 24)          # far better than losing 30% of memories outright


if __name__ == "__main__":
    unittest.main()
