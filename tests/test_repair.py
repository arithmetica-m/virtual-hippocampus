"""Step 8 repairs: undamaged behaviour unchanged; the notebook fixes 'stuck in the past'."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import run_life  # noqa: E402
from ame.memory import SeenObservation, SeenQuery  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.systems.repair import Repaired  # noqa: E402
from ame.world import generate_lives  # noqa: E402


def say(i, day, slot, value, explicit=False):
    return SeenObservation(i, day, slot, value, "fact", "", 0.2, False, None, explicit_change=explicit)


class TestRepairs(unittest.TestCase):
    def test_repairs_change_nothing_without_damage(self):
        life = generate_lives(1, 1000)[0]
        kw = dict(changepoint=True, reconsolidation=True, tagging=True, retro=True)
        a = [r["answer"] for r in run_life(AdaptiveMemory(**kw), life)]
        b = [r["answer"] for r in run_life(Repaired(consolidation=0.0115, interference=0.1, r1=True,
                                                    r2_top=0.25, r3=3.0, r4=10, r5=(2, 0.25), **kw), life)]
        self.assertEqual(a, b)

    def test_notebook_keeps_the_current_fact_under_damage(self):
        def build(r4):
            m = Repaired(consolidation=0.0115, changepoint=True, r4=r4)
            m.reset()
            for i in range(20):
                m.advance(i * 10)
                m.observe(say(i, i * 10, "home", "athens"))
            m.advance(300)
            m.observe(say(50, 300, "home", "boston", explicit=True))
            m.advance(302)
            m.damage = 1.0
            return m.answer(SeenQuery(302, "current", "home"))
        self.assertEqual(build(0), "athens")       # damaged: stuck in the past
        self.assertEqual(build(5), "boston")       # the notebook holds the current fact

    def test_notebook_works_in_brain_mode_too(self):
        from ame.systems.brain import BrainMemory
        m = BrainMemory(r4=5)
        m.reset()
        for i in range(20):
            m.advance(i * 10)
            m.observe(say(i, i * 10, "home", "athens"))
        m.advance(300)
        m.observe(say(50, 300, "home", "boston", explicit=True))
        m.advance(302)
        m.damage = 1.0
        self.assertEqual(m.answer(SeenQuery(302, "current", "home")), "boston")


if __name__ == "__main__":
    unittest.main()
