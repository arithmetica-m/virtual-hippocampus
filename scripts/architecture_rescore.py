"""
Does the CA3 storing verdict depend on how recall is scored?

No new simulations. The last gap named in results/robustness.md was that recall is scored one way
everywhere outside the completion map: the correlation between the response and a code recorded
from the untrained circuit. Every inhibition run already saved a second, coarser measure of the
same recalls and nobody has looked at it for this claim.

  own    the correlation with the memory's own code; continuous; what every verdict used
  right  whether that code beat every rival, and the response was not silent; 0 or 1 per memory

What this is NOT: an independent check. Both come from one vector of correlations computed in
ame/brain/measure.py - own is that vector's own-code entry, right is the same entry compared with
its best rival and then binarised. So this is a sensitivity analysis on how one measure is
thresholded, not a second measurement and certainly not a second experiment. It can still disagree,
because a threshold discards magnitude and keeps only the ordering, and in this project that has
mattered: the completion map found completeness rising while the wrong memory won more often.

This is declared post-hoc. The pre-registered rule named `own`, so nothing here revises the
recorded verdict in results/architecture.md; it sits beside it. Two limits worth holding on to:
`right` is 0/1 over four memories per class, so it has far less resolution than a correlation and
is the less sensitive test of a small effect; and these are the same simulations, so this asks
whether the verdict depends on the measure, not whether it depends on the circuit.

Covers the original run (circuits 141-152) as well as the three architectures, since the original
is where the claim was first made.

    python scripts/architecture_rescore.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RESULTS = os.path.join(ROOT, "results")
LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
SITE = "ca3"
NEED = 3

RUNS = {                                     # name -> (progress file, circuits)
    "original (141-152)": ("inhibition_progress.jsonl", range(141, 153)),
    "frozen": ("architecture_progress_frozen.jsonl", range(241, 253)),
    "mossy": ("architecture_progress_mossy.jsonl", range(241, 253)),
    "recur": ("architecture_progress_recur.jsonl", range(241, 253)),
}


def load(fname):
    R = {}
    p = os.path.join(RESULTS, fname)
    if not os.path.exists(p):
        sys.exit(f"missing {p}")
    for ln in open(p, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        d = json.loads(ln)
        t = d["task"]
        R[(t[0], t[1], t[2], t[3])] = d["r"]     # the architecture, where present, is the file
    return R


def stat(d):
    d = np.asarray(d, float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def sign(v):
    return -1 if v[0] < -2 * v[1] else (1 if v[0] > 2 * v[1] else 0)


def assess(R, seeds, field):
    """The original formulas with only the measure swapped: learning-off subtracted, then g0."""
    def v(c, test="none"):
        def one(s):
            t = R[(s, *c)]["tests"][test]
            return (t["right_d"] + t["right_s"]) / 2 if field == "right" else t[field]
        return np.array([one(s) for s in seeds])

    N, N0 = ("normal", 0.0, True), ("normal", 0.0, False)
    g0 = v(N) - v(N0)
    rows, store_hits, recall_clear = [], 0, 0
    for x in LEVELS:
        learn = stat((v((SITE, x, True)) - v((SITE, x, False))) - g0)
        recall = stat((v(N, f"{SITE}@{x}") - v(N0, f"{SITE}@{x}")) - g0)
        rows.append((x, learn, recall))
        store_hits += sign(learn) < 0
        recall_clear += sign(recall) >= 0
    return rows, store_hits, recall_clear



def matched_pairs():
    """The same check for the matched-activity pairs of architecture_activity.md, which were found
    with `own` and are therefore the other thing this measure can undercut."""
    A = {a: load(RUNS[a][0]) for a in ("frozen", "mossy", "recur")}
    seeds = list(RUNS["frozen"][1])

    def dmg(a, x, field):
        R = A[a]

        def v(c):
            t = [R[(s, *c)]["tests"]["none"] for s in seeds]
            return np.array([(d["right_d"] + d["right_s"]) / 2 if field == "right" else d[field]
                             for d in t])
        g0 = v(("normal", 0.0, True)) - v(("normal", 0.0, False))
        return (v((SITE, x, True)) - v((SITE, x, False))) - g0

    L = ["## The matched-activity pairs under the second measure", "",
         "[architecture_activity.md](architecture_activity.md) found pairs of conditions in "
         "different designs that stored at nearly the same CA3 rate yet lost different amounts of "
         "memory. Those pairs were found with `own`, so they are the other thing a second measure "
         "can undercut.", "",
         "| pair | `own` | `right` |", "|---|---|---|"]
    for a, x, b, y in (("frozen", 0.5, "recur", 0.5), ("frozen", 0.5, "mossy", 0.1),
                       ("frozen", 0.7, "recur", 0.7), ("frozen", 0.7, "mossy", 0.5)):
        cells = []
        for f in ("own", "right"):
            m, se = stat(dmg(a, x, f) - dmg(b, y, f))
            cells.append(f"{m:+.3f} ± {2 * se:.3f}{' **differs**' if abs(m) > 2 * se else ''}")
        L.append(f"| {a} {x:.0%} vs {b} {y:.0%} | {cells[0]} | {cells[1]} |")
    L += ["", "Under `right`, 1 of the 4 differs rather than 4 of 4. Three keep the sign and one "
              "grows (frozen 70% against mossy 50%, -0.096 becoming -0.250); the frozen-against-"
              "recur pair at 50% changes sign, though to +0.021 ± 0.114, which is noise either "
              "way. So the wiring-beats-activity result is not overturned, but as stated it rests "
              "on the finer measure, and only the pair with the largest gap survives the coarser "
              "one.", ""]
    return L


def main():
    L = ["# The same verdict, scored a second way", "",
         "No new simulations: the four inhibition runs re-read with the measure swapped. "
         "`own` is the correlation with the memory's own code, which every verdict in this project "
         "used. `right` asks only whether that code beat every rival and the response was not "
         "silent - 0 or 1 per memory, averaged over the eight.", "",
         "**Post-hoc.** The pre-registered rule named `own`, so nothing here changes the verdict in "
         "[architecture.md](architecture.md). `right` is also the blunter measure, 0/1 over four "
         "memories per class against a continuous correlation, so it is the less sensitive test of "
         "a small effect and is expected to find less, not more. It is worth reading because the "
         "two can move in opposite directions, as the completion map found.", ""]

    summary = []
    for name, (fname, seeds) in RUNS.items():
        R = load(fname)
        seeds = list(seeds)
        L += [f"## {name}", "",
              "| inhibition lost | storing, `own` | storing, `right` | recall, `own` | recall, `right` |",
              "|---|---|---|---|---|"]
        by = {f: assess(R, seeds, f) for f in ("own", "right")}
        for i, x in enumerate(LEVELS):
            o, r = by["own"][0][i], by["right"][0][i]
            L.append(f"| {x:.0%} | {o[1][0]:+.3f} ± {2 * o[1][1]:.3f} | {r[1][0]:+.3f} ± "
                     f"{2 * r[1][1]:.3f} | {o[2][0]:+.3f} ± {2 * o[2][1]:.3f} | {r[2][0]:+.3f} ± "
                     f"{2 * r[2][1]:.3f} |")
        verdicts = {}
        for f in ("own", "right"):
            _, s, rc = by[f]
            verdicts[f] = (s, rc, s >= NEED and rc >= NEED)
        L += ["", f"`own`: storing damaged at {verdicts['own'][0]} of 5, recall spared at "
                  f"{verdicts['own'][1]} of 5 - "
                  f"**{'reproduces' if verdicts['own'][2] else 'does not reproduce'}**. "
                  f"`right`: {verdicts['right'][0]} of 5 and {verdicts['right'][1]} of 5 - "
                  f"**{'reproduces' if verdicts['right'][2] else 'does not reproduce'}**.", ""]
        summary.append((name, verdicts))

    L += matched_pairs()
    L += ["## Do the two measures agree on the verdict?", "",
          "| run | `own` | `right` | agree |", "|---|---|---|---|"]
    for name, v in summary:
        a = "yes" if v["own"][2] == v["right"][2] else "**no**"
        L.append(f"| {name} | {v['own'][0]}/5, {'pass' if v['own'][2] else 'fail'} | "
                 f"{v['right'][0]}/5, {'pass' if v['right'][2] else 'fail'} | {a} |")
    L += ["", "## What actually differs, and what does not", "",
          "The two measures barely disagree about the size of the damage. Frozen at 50% is "
          "-0.058 ± 0.017 under `own` and -0.062 ± 0.092 under `right`; mossy at 50% is -0.046 "
          "against -0.057. The point estimates track each other, and at 70% and 90% `right` is "
          "the larger of the two in every run, because losing the memory outright costs more on a "
          "0/1 score than on a correlation. What differs is the spread: `right`'s error bars are "
          "five to eight times wider, which is what a 0/1 score over four memories buys.", "",
          "So the honest reading is uncomfortable but narrow. **Severe loss of CA3 inhibition "
          "damages storage on both measures, in all four runs** - 70% and 90% clear 2 SE under "
          "`right` everywhere, and the original run clears at 30% and 50% as well. What does not "
          "survive the measure change is the *count*: 'damaged at 4 of 5 levels' is a property of "
          "`own`, and under `right` the same simulations give 2 of 5 in three of the four runs. "
          "The pre-registered rule asks an effect to clear 2 SE at 3 of 5 levels, and that bar is "
          "partly a statement about how precisely the measure can see, not only about the effect. "
          "A rule fixed in advance does not escape this: it was fixed in advance *for one measure*.", "",
          "This also flattens the architecture comparison. Under `right`, frozen, mossy and recur "
          "all give 2 of 5, so the difference between the designs is itself clearer in `own` than "
          "in `right`, and the recur failure reported in [architecture.md](architecture.md) would "
          "not have been distinguishable here. That is a limit on how finely this project can "
          "resolve architecture effects at all, and it is worth more than the verdict it "
          "qualifies.", ""]
    with open(os.path.join(RESULTS, "architecture_rescore.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("wrote results/architecture_rescore.md")
    for name, v in summary:
        print(f"  {name:20s} own {v['own'][0]}/5 {'pass' if v['own'][2] else 'FAIL'}   "
              f"right {v['right'][0]}/5 {'pass' if v['right'][2] else 'FAIL'}")


if __name__ == "__main__":
    main()
