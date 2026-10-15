"""The memory panel app's back end: memories in, a daily plan out, answers update the model."""
import datetime as dt
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))

from engine import MemoryApp  # noqa: E402


class TestApp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.app = MemoryApp(self.dir)
        self.start = dt.date(2026, 1, 1)
        self.app.db["person"] = {"name": "Test", "place": "Home", "start": self.start.isoformat()}
        for k, year in enumerate((1960, 1975, 1990, 2010, 2025)):
            self.app.add_memory({"title": f"Memory {k}", "kind": "life", "year": year,
                                 "importance": 3, "emotion": 3}, on=self.start)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_plan_is_stable_for_the_day_and_answers_remove_cards(self):
        day = self.start + dt.timedelta(days=2)
        first = self.app.today(day)
        self.assertEqual(len(first["cards"]), 3)
        self.assertEqual([c["id"] for c in self.app.today(day)["cards"]], [c["id"] for c in first["cards"]])
        self.app.answer(first["cards"][0]["id"], True, on=day)
        self.assertEqual(len(self.app.today(day)["cards"]), 2)

    def test_family_summary_and_saved_state(self):
        day = self.start + dt.timedelta(days=3)
        for c in self.app.today(day)["cards"]:
            self.app.answer(c["id"], True, on=day)
        f = self.app.family(day)
        self.assertEqual(f["count"], 5)
        self.assertEqual(f["week"]["shown"], 3)
        reloaded = MemoryApp(self.dir)                      # everything survives a restart
        self.assertEqual(len(reloaded.db["answers"]), 3)
        self.assertEqual(reloaded.est.day, self.app.est.day)

    def test_orientation_shows_the_next_visit(self):
        today = dt.date.today()
        self.app.add_visit((today + dt.timedelta(days=1)).isoformat(), "Anna")
        o = self.app.orientation(today)
        self.assertEqual(o["visit"], {"who": "Anna", "when": "tomorrow"})


if __name__ == "__main__":
    unittest.main()
