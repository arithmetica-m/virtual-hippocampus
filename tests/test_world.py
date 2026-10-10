"""The exam must be right before anyone is graded on it.

Run:  python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.world import SLOTS, generate_life, generate_lives  # noqa: E402


class TestLife(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lives = generate_lives(20, seed=100)

    def test_reproducible(self):
        a, b = generate_life(5), generate_life(5)
        self.assertEqual([(o.day, o.slot, o.value) for o in a.observations],
                         [(o.day, o.slot, o.value) for o in b.observations])
        self.assertEqual([(q.day, q.slot, q.answer) for q in a.queries],
                         [(q.day, q.slot, q.answer) for q in b.queries])

    def test_observations_in_time_order_with_ids(self):
        for life in self.lives:
            days = [o.day for o in life.observations]
            self.assertEqual(days, sorted(days))
            self.assertEqual([o.id for o in life.observations], list(range(len(days))))

    def test_true_statements_are_true_and_noise_is_not(self):
        for life in self.lives:
            for o in life.observations:
                if o.kind in ("state", "change"):
                    self.assertEqual(o.value, life.truth(o.slot, o.day))
                if o.kind == "noise":
                    self.assertNotEqual(o.value, life.truth(o.slot, o.day))

    def test_every_change_is_announced_the_day_it_happens(self):
        for life in self.lives:
            for slot, timeline in life.timelines.items():
                for day, value in timeline[1:]:
                    hits = [o for o in life.observations
                            if o.slot == slot and o.kind == "change" and abs(o.day - day) < 1e-9]
                    self.assertEqual(len(hits), 1, (slot, day))
                    self.assertEqual(hits[0].value, value)

    def test_changes_are_spaced(self):
        for life in self.lives:
            for timeline in life.timelines.values():
                gaps = [b[0] - a[0] for a, b in zip(timeline[1:], timeline[2:])]
                self.assertTrue(all(g >= 21 for g in gaps))

    def test_retractions_point_back_to_misleading_statements(self):
        for life in self.lives:
            by_id = {o.id: o for o in life.observations}
            for o in life.observations:
                if o.kind == "retraction":
                    target = by_id[o.retracts]
                    self.assertEqual(target.kind, "noise")
                    self.assertEqual(target.slot, o.slot)
                    self.assertLess(target.day, o.day)

    def test_answer_key_matches_truth(self):
        for life in self.lives:
            for q in life.queries:
                if q.qtype == "current":
                    self.assertEqual(q.answer, life.truth(q.slot, q.day))
                elif q.qtype == "past":
                    self.assertLess(q.at_day, q.day)
                    self.assertEqual(q.answer, life.truth(q.slot, q.at_day))
                elif q.qtype == "episode":
                    self.assertEqual(q.answer, life.truth(q.slot, q.day))
                    self.assertLess(life.episodes[q.slot][0], q.day)   # already happened
                else:
                    self.assertIsNone(q.answer)

    def test_questions_only_about_things_already_said(self):
        for life in self.lives:
            said = {}
            for o in life.observations:
                if o.kind in ("state", "change", "episode"):
                    said.setdefault(o.slot, o.day)
            for q in life.queries:
                if q.qtype in ("current", "past", "episode"):
                    self.assertLess(said[q.slot], q.day)
                else:
                    self.assertTrue(q.slot not in said or said[q.slot] > q.day)

    def test_realistic_mix(self):
        s = [life.summary() for life in self.lives]
        mean = lambda k: sum(x["by_kind"].get(k, 0) for x in s) / len(s)  # noqa: E731
        self.assertGreater(mean("state"), 200)
        self.assertGreater(mean("change"), 5)
        self.assertGreater(mean("noise"), 10)
        self.assertGreater(mean("episode"), 100)
        self.assertTrue(all(slot in SLOTS for slot in self.lives[0].timelines))


if __name__ == "__main__":
    unittest.main()
