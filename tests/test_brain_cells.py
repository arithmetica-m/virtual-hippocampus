"""Building blocks of the virtual brain behave like their real counterparts (week 1)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

try:
    import brian2  # noqa: F401
    HAVE_BRIAN = True
except ImportError:
    HAVE_BRIAN = False


@unittest.skipUnless(HAVE_BRIAN, "brian2 not installed")
class TestBrainCells(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
        import brain_cell_checks as c
        from ame.brain.cells import Receptors
        self.c, self.R = c, Receptors

    def test_neuron_fires_more_with_more_input(self):
        self.assertEqual(len(self.c.firing(0.2)), 0)
        self.assertGreater(len(self.c.firing(1.0)), len(self.c.firing(0.6)))

    def test_acetylcholine_raises_excitability_and_blocking_undoes_it(self):
        normal = len(self.c.firing(0.6, self.R(ach=1.0)))
        self.assertGreater(normal, len(self.c.firing(0.6, self.R(ach=0.1))))
        self.assertGreater(normal, len(self.c.firing(0.6, self.R(ach=1.0, muscarinic=0.1))))

    def test_learning_needs_pairing_and_nmda(self):
        self.assertGreater(self.c.pairing(), 0.05)
        self.assertLessEqual(self.c.pairing(post_spikes=False), 0.01)
        self.assertLessEqual(self.c.pairing(r=self.R(nmda=0.0)), 0.01)

    def test_circuit_setting_learns_from_bursts_not_single_spikes(self):
        k = self.c.circuit_k_post()
        self.assertLessEqual(self.c.pairing(k_post=k, burst=1), 0.01)
        self.assertGreater(self.c.pairing(k_post=k, burst=3), 0.05)
        self.assertLessEqual(self.c.pairing(k_post=k, burst=3, r=self.R(nmda=0.0)), 0.01)


if __name__ == "__main__":
    unittest.main()
