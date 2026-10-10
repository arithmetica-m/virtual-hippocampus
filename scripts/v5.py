"""v5 experiment: does transformation (details fade into gist) help conclusions?

v4 and v5 use the settings tuned for v4 in scripts/step4.py; the ONLY difference is
v5's gist switch, so any difference between them is caused by that one mechanism.

    python scripts/v5.py          # writes results/v5.md
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, paired_difference  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.systems.baselines import ACTR, Log  # noqa: E402
from ame.world import generate_lives  # noqa: E402

TEST = generate_lives(100, seed=1000)
# v4 settings as tuned in results/step4.md
TUNED = {
    None: dict(eps=0.05, prior_rate=0.5 / 365, beta=2, triage_threshold=0, history_strength=0,
               retro_gain=0.5, anchor_threshold=0.6),
    60: dict(eps=0.1, prior_rate=1 / 365, beta=10, triage_threshold=0, history_strength=5,
             retro_gain=0.25, anchor_threshold=0.6),
    30: dict(eps=0.2, prior_rate=2 / 365, beta=6, triage_threshold=0, history_strength=5,
             retro_gain=0.1, anchor_threshold=0.6),
}
COLS = ("overall", "past_acc", "important_recall", "considered_f1", "volatility_acc", "mean_size")


def main():
    out = ["# v5: transformation -- conclusions from history", "",
           "100 test lives. v4 and v5 share v4's tuned settings; only the gist switch differs. "
           "`considered_f1` and `volatility_acc` are separate scores, never part of `overall`.", ""]
    for budget in (None, 60, 30):
        base = dict(changepoint=True, reconsolidation=True, tagging=True, triage=True,
                    retro=True, **TUNED[budget])
        systems = [Log(), ACTR(0.7, -4), AdaptiveMemory(name="v4", **base),
                   AdaptiveMemory(name="v5", gist=True, **base)]
        res = evaluate(systems, TEST, budget)
        label = "unlimited" if budget is None else f"{budget} items"
        out += [f"## Budget: {label}", "", "| system | " + " | ".join(COLS) + " |",
                "|---|" + "---|" * len(COLS)]
        for r in res:
            out.append(f"| {r.system} | " + " | ".join(
                f"{r.mean(m):.1f}" if m == "mean_size" else f"{r.mean(m):.3f} ± {r.ci(m):.3f}"
                for m in COLS) + " |")
        out += ["", "| paired comparison | overall | past_acc | considered_f1 | volatility_acc |",
                "|---|---|---|---|---|"]
        for a, b, name in ((res[3], res[2], "v5 − v4"), (res[2], res[1], "v4 − ACT-R")):
            cells = []
            for m in ("overall", "past_acc", "considered_f1", "volatility_acc"):
                d = paired_difference(a, b, m)
                cells.append(f"{d['diff']:+.3f} (p={d['p']:.2g})")
            out.append(f"| {name} | " + " | ".join(cells) + " |")
        out.append("")
        print("\n".join(out[-(len(res) + 8):]), flush=True)
    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "v5.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("written results/v5.md")


if __name__ == "__main__":
    main()
