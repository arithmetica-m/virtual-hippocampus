"""Step 3 experiment: tune each baseline on TRAINING lives, then grade on TEST lives.

Tuning on the same lives used for grading would flatter a system (it could fit
the exam). So settings are chosen on lives with seeds 0-29 and every reported
number comes from 100 different lives (seeds 1000-1099).

    python scripts/baselines.py            # writes results/baselines.md
"""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import METRICS, evaluate, table  # noqa: E402
from ame.systems.baselines import ACTR, FixedDecay, Log, Profile  # noqa: E402
from ame.world import generate_lives  # noqa: E402

BUDGETS = (None, 60, 30)
TRAIN = generate_lives(30, seed=0)
TEST = generate_lives(100, seed=1000)

GRIDS = {
    "fixed_decay": [FixedDecay(L) for L in (7, 14, 30, 60, 120, 240, 1e9)],
    "act_r": [ACTR(d, tau) for d, tau in itertools.product((0.3, 0.5, 0.7),
                                                           (-4, -3, -2.5, -2, -1.5, -1, -0.5))],
}


def tuned(family, budget):
    """The setting with the best overall score on the training lives."""
    results = evaluate(GRIDS[family], TRAIN, budget)
    best = max(range(len(results)), key=lambda i: results[i].mean("overall"))
    return GRIDS[family][best]


def main():
    out = ["# Step 3: baselines", "",
           "Settings tuned on 30 training lives; every number below is from 100 separate test lives.",
           ""]
    for budget in BUDGETS:
        t = time.time()
        systems = [Log(), Profile(), tuned("fixed_decay", budget), tuned("act_r", budget)]
        results = evaluate(systems, TEST, budget)
        label = "unlimited" if budget is None else f"{budget} items"
        print(f"\n=== budget: {label}  ({time.time() - t:.0f}s) ===")
        print(table(results))
        out += [f"## Budget: {label}", "",
                "| system | " + " | ".join(METRICS) + " |",
                "|---|" + "---|" * len(METRICS)]
        for r in results:
            cells = [f"{r.mean(m):.1f} ± {r.ci(m):.1f}" if m == "mean_size"
                     else f"{r.mean(m):.3f} ± {r.ci(m):.3f}" for m in METRICS]
            out.append(f"| {r.system} | " + " | ".join(cells) + " |")
        out.append("")
    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "baselines.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("\nwritten results/baselines.md")


if __name__ == "__main__":
    main()
