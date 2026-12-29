"""The trade-off map is a figure, so nothing else checks it.

A figure that disagrees with the saved results is the reporting failure ame/validity.py exists to
catch one level down, and it would be the easiest kind to miss: the chart is read far more often
than the records behind it. These tests re-derive the map's claims from results/tradeoff.json and
compare them with the page, the table and the headline counts actually published.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DOCS = os.path.join(ROOT, "docs")

QUIET, HIGH = 0.5, 2.0
CIRCUITS = 12
POINTS = 50


def load():
    with open(os.path.join(RES, "tradeoff.json"), encoding="utf-8") as f:
        return json.load(f)


def page_data():
    with open(os.path.join(DOCS, "tradeoff_map.html"), encoding="utf-8") as f:
        s = f.read()
    m = re.search(r'(\{"sources".*?\})\s*;', s, re.S)
    assert m, "no embedded data found in the published page"
    return json.loads(m.group(1)), s


class TradeoffMap(unittest.TestCase):
    def setUp(self):
        self.d = load()
        self.pts = self.d["points"]

    def test_point_count(self):
        self.assertEqual(len(self.pts), POINTS)

    def test_every_experiment_used_the_same_number_of_circuits(self):
        self.assertEqual(self.d["circuits"], [CIRCUITS, CIRCUITS])

    def test_classes_sum_to_the_total(self):
        counts = {}
        for p in self.pts:
            counts[p["cls"]] = counts.get(p["cls"], 0) + 1
        self.assertEqual(sum(counts.values()), len(self.pts))

    def test_each_class_follows_the_stated_thresholds(self):
        """The label on a point has to be the label its own numbers earn."""
        for p in self.pts:
            worse = p["mem"] < -2 * p["se"]
            up = p["mem"] > 2 * p["se"]
            quiet, high = p["activity"] < QUIET, p["activity"] > HIGH
            if worse:
                self.assertIn("worse", p["cls"], p)
            elif up:
                self.assertIn("positive estimate", p["cls"], p)
                self.assertNotIn("better", p["cls"], "a single positive point is not an improvement")
            else:
                self.assertIn("no clear change", p["cls"], p)
            if quiet:
                self.assertIn("quiet", p["cls"], p)
            elif high:
                self.assertIn("over-active", p["cls"], p)
            elif worse or up:
                self.assertIn("normal range", p["cls"], p)

    def test_activity_phase_is_stated_for_every_point(self):
        """A both-phase condition has activity in two phases; the point must say which one it is."""
        for p in self.pts:
            self.assertIn(p["activity_where"], ("while learning", "at recall"), p)
            if p["phase"] == "both":
                self.assertEqual(p["activity_where"], "at recall", p)

    def test_cutoffs_recorded_with_the_data(self):
        self.assertEqual(self.d["cutoffs"], {"quiet": QUIET, "high": HIGH})

    def test_published_page_matches_the_saved_results(self):
        pd, _ = page_data()
        self.assertEqual(len(pd["points"]), len(self.pts))
        for a, b in zip(self.pts, pd["points"]):
            self.assertEqual((a["intervention"], a["phase"], a["level"], a["cls"]),
                             (b["intervention"], b["phase"], b["level"], b["cls"]))
            self.assertAlmostEqual(a["mem"], b["mem"], places=3)
            self.assertAlmostEqual(a["activity"], b["activity"], places=3)

    def test_largest_activity_is_inside_the_plotted_axis(self):
        """131x nearly fell off the right-hand edge; the axis has to reach past the worst point."""
        _, s = page_data()
        m = re.search(r"X0\s*=\s*([0-9.]+),\s*X1\s*=\s*([0-9.]+)", s)
        self.assertIsNotNone(m, "axis limits not found")
        x0, x1 = float(m.group(1)), float(m.group(2))
        acts = [p["activity"] for p in self.pts]
        self.assertLess(max(acts), x1, "the largest point is off the right edge of the chart")
        self.assertGreater(min(acts), x0, "the smallest point is off the left edge of the chart")

    def test_table_rows_match_the_points(self):
        with open(os.path.join(RES, "tradeoff.md"), encoding="utf-8") as f:
            rows = [l for l in f if l.startswith("| ") and "±" in l]
        self.assertEqual(len(rows), len(self.pts))

    def test_no_claim_of_a_clinical_normal_range(self):
        _, s = page_data()
        self.assertIn("operational band", s)


if __name__ == "__main__":
    unittest.main()
