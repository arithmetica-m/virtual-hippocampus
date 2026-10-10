"""Step 6e check on simulated lives: do the two new belief rules help or hurt?

  tenure   -- a belief held for a long time is kept longer once it is superseded
              (rational analysis: a question about "back then" lands on a period with
              probability proportional to its length, Anderson & Schooler 1991)
  recovery -- when a belief changes, it more likely changes BACK to a value held for a long
              time (extinction suppresses, it does not erase; Bouton 2004)

The simulated person's changes go to a random other value, so recovery is NOT built into
these lives -- this measures what it costs when it isn't true, not what it gains when it is.
Explicit "instead of X" statements don't exist in the simulator; they are tested on text.

Tuned on train lives (seeds 0-29), reported on 100 held-out test lives.

    python scripts/step6e.py        # writes results/step6e.md
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, paired_difference  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.world import generate_lives  # noqa: E402

V4 = dict(eps=0.1, prior_rate=1 / 365, beta=10, triage_threshold=0, history_strength=5,
          retro_gain=0.25, anchor_threshold=0.6, changepoint=True, reconsolidation=True,
          tagging=True, triage=True, retro=True, learn=True, adaptive=True)
COLS = ("overall", "current_acc", "past_acc", "important_recall", "considered_f1")


def engine(name, **kw):
    return AdaptiveMemory(name=name, **{**V4, **kw})


def main():
    train, test = generate_lives(30, 0), generate_lives(100, 1000)
    out = ["# Step 6e -- long-held beliefs and belief recovery (simulated lives)\n",
           "Engine = step-5 learning engine (unified + adaptive). Train seeds 0-29, test 1000-1099.\n"]
    for budget in (30, 60):
        print(f"budget {budget}: tuning tenure...")
        grid = [engine(f"tenure {w}", tenure=w) for w in (0.0, 0.5, 1.0, 2.0, 4.0)]
        res = evaluate(grid, train, budget)
        best = max(res, key=lambda r: r.mean("past_acc") + r.mean("overall"))
        w = float(best.system.split()[1])
        out.append(f"\n## Budget {budget}\n\nTuning on train lives (overall / past_acc):  " +
                   ", ".join(f"{r.system}: {r.mean('overall'):.3f} / {r.mean('past_acc'):.3f}"
                             for r in res) + f"  -> chosen tenure = {w}\n")
        print(f"budget {budget}: testing...")
        sysm = [engine("before (no tenure, no recovery)"),
                engine(f"tenure {w}", tenure=w),
                engine(f"tenure {w} + recovery 0.3", tenure=w, recovery=0.3)]
        res = evaluate(sysm, test, budget)
        out.append("\n| system | " + " | ".join(COLS) + " |\n|---|" + "---|" * len(COLS))
        for r in res:
            out.append(f"| {r.system} | " + " | ".join(f"{r.mean(c):.3f}" for c in COLS) + " |")
        out.append("\nPaired differences vs 'before' (100 test lives):\n")
        for r in res[1:]:
            for c in ("overall", "past_acc", "considered_f1"):
                d = paired_difference(r, res[0], c)
                out.append(f"- {r.system}, {c}: {d['diff']:+.4f} (paired t-test p={d['p']:.2g})")
    path = os.path.join(os.path.dirname(__file__), "..", "results", "step6e.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
