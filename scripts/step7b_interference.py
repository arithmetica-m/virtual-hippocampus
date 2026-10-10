"""Step 7b: is slow consolidation the optimum once fast learning has a cost?

Pre-registered: P7/P8 in docs/damage_repair_plan.md. Sweeps the interference strength (iota)
and the consolidation rate (kappa), and measures accuracy from the damage day on.

    python scripts/step7b_interference.py      # writes results/step7b_interference.md
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from ame.evaluate import run_life  # noqa: E402
from ame.world import generate_lives  # noqa: E402
from step7_damage import V4, Damaged, acute, progressive  # noqa: E402

IOTAS = (0.0, 0.05, 0.1, 0.2)
KAPPAS = (0.003, 0.01, 0.03, 0.1, 0.3, 1.0)
SCHEDULES = {"d=0.75 on day 240": (acute(0.75), 240), "d=1.0 on day 240": (acute(1.0), 240),
             "progressive (day 180 -> 0.9)": (progressive, 180)}
KINDS = ("current", "past", "episode")


def run_one(seed):
    life = generate_lives(1, seed)[0]
    out = {}
    for iota in IOTAS:
        for kappa in KAPPAS:
            for sname, (sched, onset) in list(SCHEDULES.items()) + [("undamaged", (acute(0.0), 240))]:
                if sname == "undamaged" and iota not in (0.0, IOTAS[-1]):
                    continue
                m = Damaged(sched, consolidation=kappa, interference=iota, **V4)
                rec = run_life(m, life)
                hits = [r["answer"] == r["query"].answer for r in rec
                        if r["query"].day >= onset and r["query"].qtype in KINDS]
                out[(iota, kappa, sname)] = (sum(hits), len(hits),
                                             tuple(r["answer"] for r in rec) if sname == "undamaged" else None)
    return out


def main():
    with ProcessPoolExecutor() as pool:
        runs = list(pool.map(run_one, range(1000, 1100)))
    acc = {}
    for key in runs[0]:
        per_life = [r[key][0] / r[key][1] for r in runs if r[key][1]]
        acc[key] = (float(np.mean(per_life)), float(np.std(per_life) / np.sqrt(len(per_life))))
    out = ["# Step 7b -- the cost of fast consolidation\n",
           "Predictions P7/P8 fixed beforehand (docs/damage_repair_plan.md). 100 held-out lives.",
           "Accuracy on current/past/event questions from the damage day on (± standard error).\n"]
    same = all(r[(i, k, "undamaged")][2] == runs[n][(0.0, 1.0, "undamaged")][2]
               for n, r in enumerate(runs) for i in (0.0, IOTAS[-1]) for k in KAPPAS)
    out.append(f"**P8 check:** undamaged answers identical for every kappa and iota tested: **{same}**\n")
    for sname in SCHEDULES:
        out.append(f"## {sname}\n")
        out.append("| interference iota | " + " | ".join(f"kappa={k}" for k in KAPPAS) + " | best kappa |")
        out.append("|---|" + "---|" * (len(KAPPAS) + 1))
        for iota in IOTAS:
            vals = [acc[(iota, k, sname)] for k in KAPPAS]
            best = KAPPAS[int(np.argmax([v[0] for v in vals]))]
            out.append(f"| {iota} | " + " | ".join(f"{m:.3f} ±{se:.3f}" for m, se in vals) + f" | **{best}** |")
        out.append("")
    path = os.path.join(os.path.dirname(__file__), "..", "results", "step7b_interference.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
