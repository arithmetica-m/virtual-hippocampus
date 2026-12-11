"""Cortical receiver (ame/brain/receiver.py): basic behaviour, no spiking simulation."""
import unittest

import numpy as np

from ame.brain.receiver import Receiver, Settings, top_k


def toy(seed=0, n_mem=10):
    rng = np.random.default_rng(seed)
    P = [np.sort(rng.choice(200, 20, replace=False)) for _ in range(n_mem)]
    C = [np.sort(rng.choice(800, 40, replace=False)) for _ in range(n_mem)]
    cues = [rng.choice(p, 10, replace=False) for p in P]
    r = Receiver(200, 800, Settings(rate=0.03, gain=3.0), seed)
    for p, c in zip(P, C):
        r.experience(p, c)
    return r, P, C, cues


class TestReceiver(unittest.TestCase):
    def test_top_k(self):
        self.assertEqual(top_k(np.arange(10.0), 3).tolist(), [0] * 7 + [1] * 3)

    def test_codes_are_sparse_and_indexed(self):
        r, P, C, _ = toy()
        for m, c in enumerate(C):
            self.assertEqual(r.codes[m].sum(), 50)
            # the CA3 code drives exactly its own receiver code through the index links
            u = r.idx[c].sum(0)
            self.assertTrue(np.array_equal(top_k(u + 1e-9 * np.arange(1000), 50), r.codes[m]))

    def test_perfect_replay_helps_and_shuffled_does_not(self):
        base, good, bad = [], [], []
        for s in range(3):
            r, P, C, cues = toy(s)
            base.append(r.completeness(cues))
            for _ in range(20):
                for c in C:
                    r.replay(c)
            good.append(r.completeness(cues))
            r, P, C, cues = toy(s)
            rng = np.random.default_rng(99)
            for _ in range(20):
                for c in C:
                    r.replay(rng.choice(800, len(c), replace=False))
            bad.append(r.completeness(cues))
        self.assertLess(np.mean(base), 0.4)                 # a half cue alone gives part of the code
        self.assertGreater(np.mean(good), 0.8)              # perfect replay builds most of the rest
        self.assertLess(np.mean(bad), np.mean(good) - 0.3)  # random replay does not

    def test_deterministic(self):
        a, _, _, cues = toy(3)
        b, _, _, _ = toy(3)
        self.assertEqual([a.recall(c).tolist() for c in cues], [b.recall(c).tolist() for c in cues])


if __name__ == "__main__":
    unittest.main()
