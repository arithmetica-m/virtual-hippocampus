"""Step 7: damage the engine's "hippocampus" and measure HOW it fails.

Pre-registered predictions: docs/damage_repair_plan.md (P1-P6), fixed before this was run.

Protocol: 100 held-out lives (seeds 1000-1099). Every damaged run is compared with the SAME
engine, undamaged, on the same life. "Survival" of a memory = the damaged engine still
answers correctly, given that the undamaged engine answered correctly (this separates damage
from ordinary forgetting).

Fault models (same damage level, different consolidation):
  graded   kappa = 0.0115/night (half-consolidated after ~60 days) -- the step 7 engine
  instant  kappa = 1   -- consolidated after one night (the engine before step 7)
  none     kappa = 0   -- no cortical copy: damage is uniform random loss (like deleting rows)

    python scripts/step7_damage.py          # writes results/step7_damage.md
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from ame.evaluate import run_life, score_life  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.world import generate_lives  # noqa: E402

V4 = dict(eps=0.1, prior_rate=1 / 365, beta=10, triage_threshold=0, history_strength=5,
          retro_gain=0.25, anchor_threshold=0.6, changepoint=True, reconsolidation=True,
          tagging=True, triage=True, retro=True, learn=True, adaptive=True)
KAPPA = {"graded": 0.0115, "instant": 1.0, "none": 0.0}
LESION_DAY = 240
LEVELS = (0.25, 0.5, 0.75, 1.0)
BINS = [("formed after damage", -1e9, 0), ("0-7 days old", 0, 7), ("7-30", 7, 30),
        ("30-90", 30, 90), ("90-180", 90, 180), ("180-240", 180, 1e9)]
SEEDS = range(1000, 1100)


BRAIN = os.environ.get("ENGINE") == "brain"   # re-run on the brain-mode engine (validation round 4)
SUFFIX = "_brain" if BRAIN else ""


class Damaged(AdaptiveMemory):
    """The engine with a damage schedule: damage(day) -> 0..1."""

    def __new__(cls, schedule, **kw):
        if BRAIN:
            from ame.systems.brain import BrainMemory
            kw.setdefault("interference", 0.0)          # step 7 had no interference cost
            return BrainMemory(schedule=schedule, **kw)
        return super().__new__(cls)

    def __init__(self, schedule, **kw):
        super().__init__(**kw)
        self.schedule = schedule

    def advance(self, day):
        self.damage = self.schedule(day)
        super().advance(day)


def acute(level, onset=LESION_DAY):
    return lambda day: level if day >= onset else 0.0


def progressive(day, start=180.0, end=365.0, top=0.9):
    return float(np.clip((day - start) / (end - start), 0.0, 1.0)) * top


def conditions():
    out = {}
    for fm, k in KAPPA.items():
        for d in LEVELS:
            out[f"{fm} d={d}"] = (k, acute(d), None)
    out["graded progressive"] = (KAPPA["graded"], progressive, None)
    for k in (0.005, 0.03):                                  # sensitivity of the gradient to kappa
        out[f"kappa={k} d=1.0"] = (k, acute(1.0), None)
    for d in (0.5, 1.0):                                     # under a memory budget
        out[f"graded d={d} budget60"] = (KAPPA["graded"], acute(d), 60)
    return out


def run_one(seed):
    life = generate_lives(1, seed)[0]
    res = {}
    for budget in (None, 60):
        m = Damaged(acute(0.0), consolidation=KAPPA["graded"], **V4)
        rec = run_life(m, life, budget)
        res[("intact", budget)] = ([r["answer"] for r in rec], score_life(life, rec))
    for name, (k, sched, budget) in conditions().items():
        m = Damaged(sched, consolidation=k, **V4)
        rec = run_life(m, life, budget)
        res[(name, budget)] = ([r["answer"] for r in rec], score_life(life, rec))
    queries = [r["query"] for r in run_life(AdaptiveMemory(**V4), life)]
    return seed, life, queries, res


def analyse(runs):
    """Per-condition survival tables, built from all lives."""
    out = {}
    for name, (k, sched, budget) in list(conditions().items()):
        rows = []          # (life index, bin, survived, salience_high, asked_before, kind)
        beliefs = {"correct": 0, "older value": 0, "nothing": 0, "other": 0, "n": 0}
        intact_beliefs = dict(beliefs)
        for li, (seed, life, queries, res) in enumerate(runs):
            onset = LESION_DAY if name != "graded progressive" else 180.0
            ok_a, _ = res[("intact", budget)]
            dmg_a, _ = res[(name, budget)]
            asked = {}
            for q in queries:
                if q.qtype == "episode" and q.day < onset:
                    asked[q.slot] = asked.get(q.slot, 0) + 1
            for q, a0, a1 in zip(queries, ok_a, dmg_a):
                if q.day < onset:
                    continue
                if q.qtype == "episode" and a0 == q.answer:
                    day, _, sal = life.episodes[q.slot]
                    age = onset - day
                    b = next(i for i, (_, lo, hi) in enumerate(BINS) if lo <= age < hi) \
                        if age >= 0 else 0
                    rows.append((li, b, a1 == q.answer, sal >= 0.5, asked.get(q.slot, 0) > 0))
                elif q.qtype == "current":
                    older = {v for d, v in life.timelines[q.slot] if d <= q.day} - {q.answer}
                    for tally, a in ((beliefs, a1), (intact_beliefs, a0)):
                        tally["n"] += 1
                        key = ("correct" if a == q.answer else "older value" if a in older
                               else "nothing" if a is None else "other")
                        tally[key] += 1
        out[name] = (np.array(rows, dtype=float) if rows else np.zeros((0, 5)),
                     beliefs, intact_beliefs)
    return out


def boot_ci(rows, mask, n_lives, reps=1000, seed=0):
    """Mean survival with a 95% CI, resampling whole lives (memories in one life aren't
    independent)."""
    sel = rows[mask]
    if len(sel) == 0:
        return float("nan"), float("nan"), float("nan"), 0
    rng = np.random.default_rng(seed)
    by_life = [sel[sel[:, 0] == i, 2] for i in range(n_lives)]
    means = []
    for _ in range(reps):
        pick = rng.integers(n_lives, size=n_lives)
        x = np.concatenate([by_life[i] for i in pick])
        if len(x):
            means.append(x.mean())
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(sel[:, 2].mean()), float(lo), float(hi), len(sel)


def main():
    with ProcessPoolExecutor() as pool:
        runs = list(pool.map(run_one, SEEDS))
    n = len(runs)
    tables = analyse(runs)
    out = ["# Step 7 -- damaging the engine's hippocampus\n",
           "Predictions P1-P6 were fixed beforehand in docs/damage_repair_plan.md.",
           f"{n} held-out lives. Damage on day {LESION_DAY} (progressive: rises from day 180 to 0.9 "
           "at day 365). Survival = damaged engine still right, given the undamaged engine was right.\n"]

    def survival_table(names):
        lines = ["| condition | " + " | ".join(b[0] for b in BINS) + " |",
                 "|---|" + "---|" * len(BINS)]
        for nm in names:
            rows = tables[nm][0]
            cells = []
            for b in range(len(BINS)):
                m, lo, hi, cnt = boot_ci(rows, rows[:, 1] == b, n)
                cells.append(f"{m:.2f} [{lo:.2f}-{hi:.2f}]" if cnt else "-")
            lines.append(f"| {nm} | " + " | ".join(cells) + " |")
        return lines

    out.append("## P1/P2 -- survival by age of the memory at the time of damage\n")
    out += survival_table([f"{fm} d={d}" for fm in KAPPA for d in LEVELS])
    out.append("\nAlzheimer's-like progressive damage, and sensitivity to the consolidation rate kappa:\n")
    out += survival_table(["graded progressive", "kappa=0.005 d=1.0", "graded d=1.0", "kappa=0.03 d=1.0"])
    out.append("\nUnder a memory budget of 60:\n")
    out += survival_table(["graded d=0.5 budget60", "graded d=1.0 budget60"])

    out.append("\n## P3 -- beliefs after the damage: what does the engine say now?\n")
    out.append("| condition | correct | older (once true) value | nothing | invented |\n|---|---|---|---|---|")
    first = True
    for nm in ["graded d=0.5", "graded d=1.0", "graded progressive", "none d=1.0", "instant d=1.0"]:
        _, bel, intact = tables[nm]
        if first:
            out.append("| undamaged | " + " | ".join(f"{intact[k] / intact['n']:.3f}" for k in
                                                    ("correct", "older value", "nothing", "other")) + " |")
            first = False
        out.append(f"| {nm} | " + " | ".join(f"{bel[k] / bel['n']:.3f}" for k in
                                             ("correct", "older value", "nothing", "other")) + " |")

    out.append("\n## P4/P5 -- what else protects a memory (same age, graded, d=1.0)\n")
    rows = tables["graded d=1.0"][0]
    def matched(r, col):
        """Difference in survival between the two groups, compared within each age band."""
        diffs, ws = [], []
        for b in range(1, len(BINS)):
            a = r[(r[:, 1] == b) & (r[:, col] == 1), 2]
            c = r[(r[:, 1] == b) & (r[:, col] == 0), 2]
            if len(a) >= 5 and len(c) >= 5:
                diffs.append(a.mean() - c.mean())
                ws.append(min(len(a), len(c)))
        return np.average(diffs, weights=ws) if diffs else float("nan")

    rng = np.random.default_rng(1)
    by_life = [rows[rows[:, 0] == i] for i in range(n)]
    for label, col in (("high vs low salience", 3), ("asked about before the damage vs never", 4)):
        for b in range(1, len(BINS)):
            a = rows[(rows[:, 1] == b) & (rows[:, col] == 1), 2]
            c = rows[(rows[:, 1] == b) & (rows[:, col] == 0), 2]
            if len(a) and len(c):
                out.append(f"- {label}, {BINS[b][0]}: {a.mean():.2f} (n={len(a)}) vs {c.mean():.2f} (n={len(c)})")
        boots = [matched(np.concatenate([by_life[i] for i in rng.integers(n, size=n)]), col)
                 for _ in range(1000)]
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])
        out.append(f"- **{label}, age-matched difference: {matched(rows, col):+.3f} "
                   f"(95% CI {lo:+.3f} to {hi:+.3f}, resampling lives)**\n")

    out.append("## P6 -- overall accuracy after the damage (all question types, from the damage day on)\n")
    out.append("| damage | graded | instant | none |\n|---|---|---|---|")
    for d in LEVELS:
        cells = []
        for fm in KAPPA:
            name = f"{fm} d={d}"
            acc = []
            for seed, life, queries, res in runs:
                a0, _ = res[("intact", None)]
                a1, _ = res[(name, None)]
                for q, x in zip(queries, a1):
                    if q.day >= LESION_DAY and q.qtype in ("current", "past", "episode"):
                        acc.append(x == q.answer)
            cells.append(f"{np.mean(acc):.3f}")
        out.append(f"| {d} | " + " | ".join(cells) + " |")
    acc0 = [x == q.answer for seed, life, queries, res in runs
            for q, x in zip(queries, res[("intact", None)][0])
            if q.day >= LESION_DAY and q.qtype in ("current", "past", "episode")]
    out.append(f"| 0 (undamaged) | {np.mean(acc0):.3f} | | |")

    path = os.path.join(os.path.dirname(__file__), "..", "results", f"step7_damage{SUFFIX}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
