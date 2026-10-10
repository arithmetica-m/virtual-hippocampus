"""Step 8: repairs for a damaged memory, compared as engineering trade-offs, then a design
that must meet a written specification.

Pre-registered: specification and P9-P12 in docs/damage_repair_plan.md.

Part A -- each repair alone, at several strengths (100 held-out lives, seeds 1000-1099).
Part B -- design: search combinations on TRAINING lives (seeds 0-49) for the cheapest one
          that meets the specification; then verify it ONCE on the held-out lives, plus
          under progressive damage.

    python scripts/step8_repairs.py         # writes results/step8_repairs.md
"""
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from ame.evaluate import run_life  # noqa: E402
from ame.systems.repair import Repaired  # noqa: E402
if os.environ.get("ENGINE") == "brain":                # re-run on the brain-mode engine
    from ame.systems.brain import BrainMemory  # noqa: E402

    def Repaired(schedule=None, **kw):                  # noqa: F811
        return BrainMemory(schedule=schedule, **kw)
from ame.world import generate_lives  # noqa: E402
from step7_damage import V4, acute, progressive  # noqa: E402

IOTA = 0.1
ONSET = 240
SPEC = {"overall": (">=", 0.95), "important": (">=", 0.90), "stale": ("<=", 0.02),
        "extra_items": ("<=", 10.0), "rehearsals_per_day": ("<=", 1.0)}
SINGLE = {"no repair": {},
          "R1 prioritised replay": dict(r1=True),
          "R2 spaced practice, top 10%": dict(r2_top=0.1),
          "R2 spaced practice, top 25%": dict(r2_top=0.25),
          "R2 spaced practice, top 50%": dict(r2_top=0.5),
          "R2 spaced practice, all": dict(r2_top=1.0),
          "R3 schema speed-up x2": dict(r3=1.0),
          "R3 schema speed-up x4": dict(r3=3.0),
          "R4 notebook, 5 slots": dict(r4=5),
          "R4 notebook, 10 slots": dict(r4=10),
          "R4 notebook, 20 slots": dict(r4=20),
          "R5 2 traces, top 25%": dict(r5=(2, 0.25)),
          "R5 3 traces, top 25%": dict(r5=(3, 0.25)),
          "R5 2 traces, top 50%": dict(r5=(2, 0.5))}
GRID = [dict(r1=r1, r2_top=r2, r3=r3, r4=r4, r5=r5) for r1, r2, r3, r4, r5 in
        itertools.product((False, True), (0.0, 0.25), (0.0, 1.0, 3.0), (0, 5, 10), ((1, 0.0), (2, 0.25)))]
TRAIN, TEST = range(0, 50), range(2000, 2100)      # iteration 2: fresh held-out lives


def measure(life, kappa, sched, onset, repairs):
    """Run one life; return the metrics after the damage onset and the costs."""
    base = Repaired(sched, consolidation=kappa, interference=IOTA, **V4)
    rb = run_life(base, life)
    m = Repaired(sched, consolidation=kappa, interference=IOTA, **V4, **repairs)
    rec = run_life(m, life)
    hit, imp, cur, stale = [], [], [], []
    for r in rec:
        q, a = r["query"], r["answer"]
        if q.day < onset or q.qtype not in ("current", "past", "episode"):
            continue
        hit.append(a == q.answer)
        if q.qtype == "episode" and life.episodes[q.slot][2] >= 0.5:
            imp.append(a == q.answer)
        if q.qtype == "current":
            older = {v for d, v in life.timelines[q.slot] if d <= q.day} - {q.answer}
            cur.append(a == q.answer)
            stale.append(a in older)
    extra = np.mean([r["size"] - b["size"] for r, b in zip(rec, rb)])
    return {"overall": np.mean(hit), "important": np.mean(imp) if imp else np.nan,
            "current": np.mean(cur), "stale": np.mean(stale), "extra_items": float(extra),
            "rehearsals_per_day": m.n_rehearsals / life.days}


def part_a(seed):
    life = generate_lives(1, seed)[0]
    return {(k, name): measure(life, k, acute(0.75), ONSET, rep)
            for k in (0.0115, 0.1) for name, rep in SINGLE.items()}


def part_b_train(seed):
    life = generate_lives(1, seed)[0]
    return [measure(life, 0.0115, acute(0.75), ONSET, rep) for rep in GRID]


def part_b_verify(args):
    seed, rep = args
    life = generate_lives(1, seed)[0]
    return {"d=0.75 on day 240": measure(life, 0.0115, acute(0.75), ONSET, rep),
            "no repair, d=0.75": measure(life, 0.0115, acute(0.75), ONSET, {}),
            "progressive": measure(life, 0.0115, progressive, 180, rep),
            "no repair, progressive": measure(life, 0.0115, progressive, 180, {})}


def mean_of(dicts, key):
    return float(np.nanmean([d[key] for d in dicts]))


def meets(row):
    return all((row[k] >= v if op == ">=" else row[k] <= v) for k, (op, v) in SPEC.items())


COLS = ("overall", "important", "current", "stale", "extra_items", "rehearsals_per_day")


def fmt(row):
    return " | ".join(f"{row[c]:.3f}" if c not in ("extra_items", "rehearsals_per_day")
                      else f"{row[c]:.1f}" for c in COLS)


def main():
    out = ["# Step 8 -- repairs as engineering trade-offs (iteration 2)\n",
           "Iteration 1 (results/step8_repairs_iter1.md) failed the specification; the changes and"
           " reasons are logged in docs/damage_repair_plan.md. Verification uses fresh lives.",
           "Specification and predictions P9-P12 fixed beforehand (docs/damage_repair_plan.md).",
           f"Interference iota = {IOTA}. Damage d = 0.75 on day {ONSET}. Metrics from the damage day on.",
           "`stale` = answers a once-true older value. Costs: extra stored items (average), "
           "self-tests per day.\n"]
    with ProcessPoolExecutor() as pool:
        runs = list(pool.map(part_a, range(1000, 1100)))
        for kappa in (0.0115, 0.1):
            out.append(f"## A. Each repair alone -- consolidation kappa = {kappa}\n")
            out.append("| repair | " + " | ".join(COLS) + " |\n|---|" + "---|" * len(COLS))
            for name in SINGLE:
                row = {c: mean_of([r[(kappa, name)] for r in runs], c) for c in COLS}
                out.append(f"| {name} | {fmt(row)} |")
            out.append("")

        train = list(pool.map(part_b_train, TRAIN))
        rows = [{c: mean_of([t[i] for t in train], c) for c in COLS} for i in range(len(GRID))]
        out.append("## B. Design search (training lives 0-49, kappa = 0.0115)\n")
        out.append("Specification: " + ", ".join(f"{k} {op} {v}" for k, (op, v) in SPEC.items()) + "\n")
        ok = [i for i in range(len(GRID)) if meets(rows[i])]
        out.append(f"{len(ok)} of {len(GRID)} combinations meet it on the training lives.")
        single_ok = [i for i in ok if sum([GRID[i]['r1'], GRID[i]['r2_top'] > 0, GRID[i]['r3'] > 0,
                                           GRID[i]['r4'] > 0, GRID[i]['r5'][0] > 1]) <= 1]
        out.append(f"Single repairs (or none) among them: {len(single_ok)}.\n")
        out.append("| combination | " + " | ".join(COLS) + " | meets spec |\n|---|" + "---|" * (len(COLS) + 1))
        order = sorted(range(len(GRID)), key=lambda i: (-meets(rows[i]), rows[i]["extra_items"],
                                                         rows[i]["rehearsals_per_day"]))
        for i in order[:12]:
            out.append(f"| {GRID[i]} | {fmt(rows[i])} | {'yes' if meets(rows[i]) else 'no'} |")
        if not ok:
            out.append("\nNo combination met the specification on the training lives.")
            choice = max(range(len(GRID)), key=lambda i: rows[i]["overall"] + rows[i]["important"])
        else:
            choice = min(ok, key=lambda i: (rows[i]["extra_items"], rows[i]["rehearsals_per_day"]))
        design = GRID[choice]
        out.append(f"\n**Chosen design: {design}** -- " +
                   ("the cheapest that meets the spec on the training lives\n" if ok
                    else "NOTHING met the spec; this is the most accurate combination\n"))

        ver = list(pool.map(part_b_verify, [(s, design) for s in TEST]))
        out.append("## C. Verification on fresh held-out lives (2000-2099), run once\n")
        out.append("| condition | " + " | ".join(COLS) + " | meets spec |\n|---|" + "---|" * (len(COLS) + 1))
        for cond in ("no repair, d=0.75", "d=0.75 on day 240", "no repair, progressive", "progressive"):
            row = {c: mean_of([v[cond] for v in ver], c) for c in COLS}
            out.append(f"| {cond} | {fmt(row)} | {'yes' if meets(row) else 'no'} |")
    path = os.path.join(os.path.dirname(__file__), "..", "results", "step8_repairs_brain.md" if os.environ.get("ENGINE") == "brain" else "step8_repairs.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
