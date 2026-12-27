"""The validity checker has to keep catching the mistakes it was built from.

These are not tests of the simulation: they are tests that the checks still fire on the real saved
runs where this project's withdrawn findings came from. If a later change makes one of them pass
silently, the tool has stopped being worth having.
"""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from ame.validity import Report, check                                 # noqa: E402
import scripts.validity_report as VR                                   # noqa: E402


def verdict(rep, contains):
    for s, c, d in rep.lines:
        if contains in c:
            return s
    return "ABSENT"


class TestOnRealRuns(unittest.TestCase):
    """The original run contains two errors this project withdrew findings over."""

    @classmethod
    def setUpClass(cls):
        cls.orig = check(VR.inhibition_manifest(), ROOT)
        cls.arch = {n: check(VR.arch_manifest(n), ROOT) for n in ("frozen", "mossy", "recur")}

    def test_empty_family_fails(self):
        self.assertEqual(verdict(self.orig, "`dg` perturbation damaged memory"), "FAIL")

    def test_learning_off_leak_fails(self):
        self.assertEqual(verdict(self.orig, "`dg` effect is not mostly present"), "FAIL")

    def test_ca3_family_passes(self):
        """The family the main claim rests on must still clear the same bar."""
        self.assertEqual(verdict(self.orig, "`ca3` perturbation damaged memory"), "PASS")

    def test_runaway_is_warned_not_failed(self):
        """A seizure-like circuit is a real consequence, so it warns; it must not pass silently."""
        for n, rep in self.arch.items():
            with self.subTest(arch=n):
                self.assertEqual(verdict(rep, "pathological state"), "WARN")

    def test_architecture_runs_are_otherwise_clean(self):
        for n, rep in self.arch.items():
            with self.subTest(arch=n):
                self.assertEqual(rep.count("FAIL"), 0)

    def test_controls_stored_memories(self):
        for rep in [self.orig, *self.arch.values()]:
            self.assertEqual(verdict(rep, "actually stored memories"), "PASS")


class TestStatuses(unittest.TestCase):
    def test_skip_is_not_a_failure(self):
        r = Report("x")
        r.add("SKIP", "a check that could not run", "no records")
        self.assertFalse(r.failed)
        self.assertEqual(r.count("FAIL"), 0)

    def test_rejects_unknown_status(self):
        with self.assertRaises(AssertionError):
            Report("x").add("MAYBE", "c", "d")


if __name__ == "__main__":
    unittest.main()
