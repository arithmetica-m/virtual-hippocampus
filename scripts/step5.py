"""Step 5 experiment: does the engine improve by learning about the person over time?

Engine settings are v4's, tuned in step 4 for a standard person at budget 60. The
learning engine starts from exactly those settings and keeps learning while it runs --
it never sees answers, only which memories get asked about.

1. four kinds of person, 100 test lives each: ACT-R vs fixed engine vs learning engine
2. ablations: which learning loop contributes what
3. learning curve: accuracy per quarter of the year (does it get better as it learns?)

    python scripts/step5.py        # writes results/step5.md
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from ame.evaluate import evaluate, paired_difference, run_life, score_life  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.systems.baselines import ACTR  # noqa: E402
from ame.world import LifeConfig, generate_lives  # noqa: E402

BUDGET = 60
V4 = dict(eps=0.1, prior_rate=1 / 365, beta=10, triage_threshold=0, history_strength=5,
          retro_gain=0.25, anchor_threshold=0.6, changepoint=True, reconsolidation=True,
          tagging=True, triage=True, retro=True)
PEOPLE = {
    "standard": LifeConfig(),
    "noisy talker (says things they don't mean 4x as often)": LifeConfig(noise_rate=0.15),
    "dramatic (trivia sounds emotional; what matters is flagged 'remember this')":
        LifeConfig(dramatic=True, remember_request_prob=0.5),
    "calm (emotion barely shows in their words)": LifeConfig(emotion_noise=0.5),
}
COLS = ("overall", "misled_rate", "past_acc", "important_recall", "trivial_recall")


class WeightsOnly(AdaptiveMemory):
    """Learned cue weights, but retrieval does not refresh a memory."""
    def _learn_from_retrieval(self, tr):
        used = tr.last_used
        super()._learn_from_retrieval(tr)
        tr.last_used = used


class RefreshOnly(AdaptiveMemory):
    """Retrieval refreshes a memory (testing effect), but cue weights stay built in."""
    def _tag(self, tr):
        return tr.tag + tr.bonus


def curve(system, lives, quarters=4):
    """Importance-weighted accuracy on the questions of each quarter of the year."""
    out = [[] for _ in range(quarters)]
    for life in lives:
        recs = run_life(system, life, BUDGET)
        for qi in range(quarters):
            lo, hi = life.days * qi / quarters, life.days * (qi + 1) / quarters
            part = [r for r in recs if lo <= r["query"].day < hi]
            if part:
                out[qi].append(score_life(life, part)["overall"])
    return [float(np.nanmean(x)) for x in out]


def main():
    t0 = time.time()
    out = ["# Step 5: learning about the person over time", "",
           f"Budget {BUDGET}. The fixed engine uses v4's settings (tuned in step 4 for a standard "
           "person). The learning engine starts from the same settings and keeps learning while "
           "it runs, from which memories get asked about -- never from answers. 100 test lives "
           "per kind of person.", ""]
    for name, cfg in PEOPLE.items():
        lives = generate_lives(100, seed=1000, config=cfg)
        res = evaluate([ACTR(0.7, -4), AdaptiveMemory(name="engine, fixed", **V4),
                        AdaptiveMemory(name="engine, learning (cautious)", learn=True, **V4),
                        AdaptiveMemory(name="engine, learning (unified + adaptive)", learn=True,
                                       adaptive=True, **V4)], lives, BUDGET)
        out += [f"## {name}", "", "| system | " + " | ".join(COLS) + " |", "|---|" + "---|" * len(COLS)]
        for r in res:
            out.append(f"| {r.system} | " + " | ".join(f"{r.mean(m):.3f} ± {r.ci(m):.3f}" for m in COLS) + " |")
        for idx, label in ((2, "Cautious learning"), (3, "Unified + adaptive learning")):
            d = {m: paired_difference(res[idx], res[1], m) for m in COLS}
            out += ["", f"{label} minus fixed (paired): " + " · ".join(
                f"{m} {d[m]['diff']:+.3f} (p={d[m]['p']:.2g})" for m in COLS)]
        out.append("")
        print(f"{name} [{time.time() - t0:.0f}s]", flush=True)

    out += ["## Which learning loop contributes what (50 lives per person)", "",
            "| person | fixed | + refresh on retrieval | + learned cue weights | + learned noise rate | all three (cautious) | unified + adaptive |",
            "|---|---|---|---|---|---|---|"]
    for name, cfg in PEOPLE.items():
        lives = generate_lives(50, seed=1000, config=cfg)
        res = evaluate([AdaptiveMemory(name="fixed", **V4),
                        RefreshOnly(name="refresh", learn_need=True, **V4),
                        WeightsOnly(name="weights", learn_need=True, **V4),
                        AdaptiveMemory(name="noise", learn_noise=True, **V4),
                        AdaptiveMemory(name="all", learn=True, **V4),
                        AdaptiveMemory(name="unified", learn=True, adaptive=True, **V4)], lives, BUDGET)
        out.append(f"| {name.split(' (')[0]} | " + " | ".join(f"{r.mean('overall'):.3f}" for r in res) + " |")
        print(f"ablation {name} [{time.time() - t0:.0f}s]", flush=True)

    out += ["", "## Learning curve: accuracy per quarter of the year (50 lives)", "",
            "If the engine learns about the person, its advantage over the fixed rule should "
            "grow later in the year.", "",
            "| person | system | Q1 | Q2 | Q3 | Q4 |", "|---|---|---|---|---|---|"]
    for name, cfg in PEOPLE.items():
        lives = generate_lives(50, seed=1000, config=cfg)
        short = name.split(" (")[0]
        f = curve(AdaptiveMemory(name="fixed", **V4), lives)
        l = curve(AdaptiveMemory(name="learning", learn=True, adaptive=True, **V4), lives)
        out.append(f"| {short} | fixed | " + " | ".join(f"{x:.3f}" for x in f) + " |")
        out.append(f"| {short} | learning (unified + adaptive) | " + " | ".join(f"{x:.3f}" for x in l) + " |")
        out.append(f"| {short} | **difference** | " + " | ".join(f"{b - a:+.3f}" for a, b in zip(f, l)) + " |")
        print(f"curve {name} [{time.time() - t0:.0f}s]", flush=True)

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "step5.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"written results/step5.md [{time.time() - t0:.0f}s]")


if __name__ == "__main__":
    main()
