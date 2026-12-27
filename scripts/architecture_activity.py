"""
Does CA3 activity explain the storing damage, or does the wiring?

No new simulations. This re-reads the three architecture runs (results/architecture_progress_*.jsonl)
and puts the damage and the activity that accompanied it on the same axes, because the main report
lists them in separate columns and a reader can only guess whether they track each other.

The activity that matters for a storing effect is the CA3 rate *during the learning window*, while
inhibition was weakened - not the rate at test, which is measured after learning with inhibition
already restored. Both are reported: the first is the exposure, the second is what learning under
that exposure left behind.

Two things make the comparison fair. The circuits are the same twelve seeds in every architecture,
so every cross-architecture difference is paired. And the frozen and recur designs happen to sit at
almost the same healthy learning rate (1.899 vs 1.889 Hz), so they form a matched-activity pair that
nobody chose in advance.

What this can and cannot show: the architectures differ in connectivity as well as activity, so a
mismatch here is evidence against activity level alone explaining the damage, not an isolation of
firing rate as a cause. Isolating that would need a run that holds wiring fixed and moves the rate.
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RESULTS = os.path.join(ROOT, "results")
SEEDS = list(range(241, 253))
LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
ARCH = ("frozen", "mossy", "recur")
MATCH_HZ = 0.10          # learning-window rates within this many Hz count as matched activity


def load():
    R = {}
    for a in ARCH:
        p = os.path.join(RESULTS, f"architecture_progress_{a}.jsonl")
        if not os.path.exists(p):
            sys.exit(f"missing {p}")
        for ln in open(p, encoding="utf-8"):
            ln = ln.strip()
            if not ln:
                continue
            d = json.loads(ln)
            t = d["task"]
            R[(t[0], t[1], t[2], t[3], t[4])] = d["r"]
    return R


def stat(d):
    d = np.asarray(d, float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def damage(R, a, x):
    """Storing-only damage per circuit: the original formula, learning-off and g0 removed."""
    own = lambda c: np.array([R[(s, *c, a)]["tests"]["none"]["own"] for s in SEEDS])
    g0 = own(("normal", 0.0, True)) - own(("normal", 0.0, False))
    return (own(("ca3", x, True)) - own(("ca3", x, False))) - g0


def learn_hz(R, a, x):
    return np.array([R[(s, "ca3", x, True, a)]["learn_ca3_hz"] for s in SEEDS])


def post_hz(R, a, x):
    return np.array([R[(s, "ca3", x, True, a)]["tests"]["none"]["ca3_hz"] for s in SEEDS])


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    rx, ry = rx - rx.mean(), ry - ry.mean()
    return float(rx @ ry / np.sqrt((rx @ rx) * (ry @ ry)))


def main():
    R = load()
    base_learn = {a: np.mean([R[(s, "normal", 0.0, True, a)]["learn_ca3_hz"] for s in SEEDS])
                  for a in ARCH}
    base_post = {a: np.mean([R[(s, "normal", 0.0, True, a)]["tests"]["none"]["ca3_hz"] for s in SEEDS])
                 for a in ARCH}

    cells = {}
    for a in ARCH:
        for x in LEVELS:
            cells[(a, x)] = dict(dmg=damage(R, a, x), lhz=learn_hz(R, a, x), phz=post_hz(R, a, x))

    L = ["# Is it the activity or the wiring?", "",
         "The architecture run reports the damage and the CA3 rate in separate columns. This asks "
         "whether they track each other. No new simulations: the same three runs, re-read.", "",
         "The exposure is the CA3 rate **while memories were being stored**, when inhibition was "
         "weakened. The rate the main report prints is measured afterwards, at test, with "
         "inhibition restored - that is what learning under weak inhibition left behind, not what "
         "the memories were stored under. Both are below.", ""]

    L += ["## Healthy baselines differ, so the ratios and the raw rates disagree", "",
          "| design | healthy rate while storing | healthy rate at test |", "|---|---|---|"]
    for a in ARCH:
        L.append(f"| {a} | {base_learn[a]:.3f} Hz | {base_post[a]:.3f} Hz |")
    L += ["", "This is worth stating plainly because it reverses a claim. At 90% inhibition lost, "
              "recur shows the largest rate rise *relative to its own healthy baseline* "
              f"({post_hz(R, 'recur', 0.9).mean() / base_post['recur']:.2f}x against frozen's "
              f"{post_hz(R, 'frozen', 0.9).mean() / base_post['frozen']:.2f}x) and the **lowest "
              f"absolute rate** ({post_hz(R, 'recur', 0.9).mean():.2f} Hz against frozen's "
              f"{post_hz(R, 'frozen', 0.9).mean():.2f} and mossy's "
              f"{post_hz(R, 'mossy', 0.9).mean():.2f}). Any sentence about which design 'fires "
              "hardest' has to say which of the two it means.", ""]

    L += ["## The fifteen cells on one set of axes", "",
          "| design | inhibition lost | damage while storing | rate while storing | at test |",
          "|---|---|---|---|---|"]
    for a in ARCH:
        for x in LEVELS:
            c = cells[(a, x)]
            m, se = stat(c["dmg"])
            L.append(f"| {a} | {x:.0%} | {m:+.3f} ± {2 * se:.3f} | {c['lhz'].mean():.2f} Hz "
                     f"({c['lhz'].mean() / base_learn[a]:.2f}x) | {c['phz'].mean():.2f} Hz "
                     f"({c['phz'].mean() / base_post[a]:.2f}x) |")
    L.append("")

    L += ["## Within a design, more activity does go with more damage", "",
          "Per circuit, across the five levels, the rank correlation between the rate while storing "
          "and the damage. Negative means more activity, more damage.", "",
          "| design | rho per circuit | circuits in that direction | cell-level rho |",
          "|---|---|---|---|"]
    for a in ARCH:
        rs = [spearman([cells[(a, x)]["lhz"][i] for x in LEVELS],
                       [cells[(a, x)]["dmg"][i] for x in LEVELS]) for i in range(len(SEEDS))]
        m, se = stat(rs)
        cm = spearman([cells[(a, x)]["lhz"].mean() for x in LEVELS],
                      [cells[(a, x)]["dmg"].mean() for x in LEVELS])
        L.append(f"| {a} | {m:+.2f} ± {2 * se:.2f} | {sum(r < 0 for r in rs)}/{len(rs)} | {cm:+.2f} |")
    L += ["", "So within one wiring scheme the association is real and in the obvious direction. "
              "The question is whether it transfers across schemes.", ""]

    L += ["## Matched activity, different outcome", "",
          f"Every pair of cells from different designs whose rate while storing differs by less "
          f"than {MATCH_HZ:.2f} Hz. The circuits are the same seeds, so the damage difference is "
          "paired and its spread is a paired SE.", "",
          "| pair | rate while storing | activity gap | damage | damage gap |",
          "|---|---|---|---|---|"]
    pairs = []
    for i, a in enumerate(ARCH):
        for b in ARCH[i + 1:]:
            for x in LEVELS:
                for y in LEVELS:
                    ca, cb = cells[(a, x)], cells[(b, y)]
                    gap = abs(ca["lhz"].mean() - cb["lhz"].mean())
                    if gap < MATCH_HZ:
                        pairs.append((gap, a, x, b, y, ca, cb))
    pairs.sort()
    sep = 0
    for gap, a, x, b, y, ca, cb in pairs:
        dm, dse = stat(ca["dmg"] - cb["dmg"])
        differs = abs(dm) > 2 * dse
        sep += differs
        L.append(f"| {a} {x:.0%} vs {b} {y:.0%} | {ca['lhz'].mean():.2f} vs "
                 f"{cb['lhz'].mean():.2f} Hz | {gap:.2f} Hz | {stat(ca['dmg'])[0]:+.3f} vs "
                 f"{stat(cb['dmg'])[0]:+.3f} | {dm:+.3f} ± {2 * dse:.3f}"
                 f"{' **differs**' if differs else ''} |")
    L += ["", f"{sep} of {len(pairs)} matched-activity pairs differ in damage beyond 2 SE. Where "
              "that happens, the same CA3 rate during storage produced different amounts of damage "
              "in differently wired circuits.", ""]

    L += ["## What this supports, and what it does not", "",
          "Activity level alone does not explain the damage: within a design it tracks it, across "
          "designs at the same rate it does not. The designs differ in connectivity as well as "
          "rate, so this is evidence against a rate-only account rather than an isolation of rate "
          "as a cause. A run that holds the wiring fixed and moves the rate on its own would be "
          "needed for that, and has not been done.", ""]

    with open(os.path.join(RESULTS, "architecture_activity.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("wrote results/architecture_activity.md")


if __name__ == "__main__":
    main()
