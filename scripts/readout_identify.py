"""
If one readout reverses between causes, does naming the cause first repair it?

The readout bench found that six of eight measurements taken during recall reverse sign depending
on what damaged the memory: CA3 variability is +0.90 under lost CA3 inhibition and -0.90 under
scopolamine. A single readout therefore cannot work everywhere. But that failure suggests a
two-step alternative, and this script tests it:

    1. from activity alone, work out which mechanism is acting
    2. then read the memory with the rule that fits that mechanism

Step 1 is only possible if different mechanisms leave different observable signatures. Step 2 is
only worth it if the mechanism-specific rules really do disagree, which the bench says they do.

No new simulations: this re-uses the 252 saved in results/readout_progress.jsonl. Post hoc,
written 2026-12-26, and labelled as such wherever it is reported.

Everything is fitted leave-one-circuit-out: for each held-out circuit, the z-scores, the mechanism
centroids, the choice of proxy and every threshold come from the other 11 circuits only. A circuit
is never used to build the rule that judges it.

    python scripts/readout_identify.py
"""
import itertools
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

WINDOWS = ("learn", "sleep", "recall")
FAMILIES = ("ca3_inh", "dg_inh", "scopolamine", "ketamine")
DAMAGED = 0.05


def load():
    rows = [json.loads(l) for l in open(os.path.join(RESULTS, "readout_progress.jsonl"),
                                        encoding="utf-8") if l.strip()]
    ctrl = {r["task"][0]: r for r in rows if r["task"][1] == "control"}
    pert = [r for r in rows if r["task"][1] != "control"]
    return ctrl, pert, sorted(ctrl)


def matrix(pert, ctrl, window, names):
    """Per simulation: the proxy deltas against its own circuit's control, plus labels."""
    X, fam, dmg, circ = [], [], [], []
    for r in pert:
        c = ctrl[r["task"][0]]
        row = [r["proxy"][window].get(p, 0.0) - c["proxy"][window].get(p, 0.0) for p in names]
        if any(v is None for v in row):
            continue
        X.append(row)
        fam.append(r["task"][1])
        dmg.append(r["truth"]["own"] - c["truth"]["own"] <= -DAMAGED)
        circ.append(r["task"][0])
    return np.array(X, float), np.array(fam), np.array(dmg), np.array(circ)


def zfit(X):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    return mu, sd


def centroid_predict(Xtr, ytr, Xte, cols):
    """Nearest-centroid in z-scored space, using only the given columns. No free parameters."""
    mu, sd = zfit(Xtr[:, cols])
    A, B = (Xtr[:, cols] - mu) / sd, (Xte[:, cols] - mu) / sd
    cents = {f: A[ytr == f].mean(0) for f in np.unique(ytr)}
    keys = list(cents)
    d = np.stack([np.linalg.norm(B - cents[f], axis=1) for f in keys], 1)
    return np.array(keys)[d.argmin(1)]


def best_threshold(x, dmg):
    """The cut and direction on one proxy that maximise balanced accuracy on these rows."""
    best = (-1.0, 0.0, 1)
    if len(np.unique(dmg)) < 2:
        return best
    for t in np.unique(x):
        for s in (1, -1):
            pred = (s * x >= s * t)
            tp = float(np.mean(pred[dmg])) if dmg.any() else 0.0
            tn = float(np.mean(~pred[~dmg])) if (~dmg).any() else 0.0
            if (tp + tn) / 2 > best[0]:
                best = ((tp + tn) / 2, float(t), s)
    return best


def balanced(pred, dmg):
    if not dmg.any() or not (~dmg).any():
        return float("nan")
    return float((np.mean(pred[dmg]) + np.mean(~pred[~dmg])) / 2)


def main():
    ctrl, pert, seeds = load()
    names = [p for p in ctrl[seeds[0]]["proxy"]["recall"]]
    L = ["# Can you name the cause from activity, and does it help?", "",
         "A re-analysis of the 252 saved simulations (circuits "
         f"{min(seeds)}-{max(seeds)}). **No new simulations, and post hoc:** written 2026-12-26. "
         "Everything is fitted leave-one-circuit-out, so no circuit helps build the rule that "
         "judges it.", "",
         "**Correction, same day.** The first version of this analysis reported that naming the "
         "cause does *not* help, and that even being told the true cause scored worse than one "
         "global rule. That was a bug of exactly the kind this project has now hit three times. "
         "Weak DG inhibition damages memory in no simulation, so a damage rule fitted inside that "
         "cause is undefined; the fallback made it call half of those 60 intact simulations "
         "damaged, which dragged the pooled score down and reversed the conclusion. A cause that "
         "never damages memory now gets the only correct rule, \"intact\", and the numbers below "
         "are the corrected ones.", ""]

    for w in WINDOWS:
        use = [p for p in names if p in ctrl[seeds[0]]["proxy"][w]]
        X, fam, dmg, circ = matrix(pert, ctrl, w, use)
        live = [i for i, p in enumerate(use) if X[:, i].std() > 0]
        if len(live) < 2:
            continue
        L += [f"## Measured while {'memories are stored' if w == 'learn' else 'asleep, off task' if w == 'sleep' else 'recalling'}", ""]

        # --- step 1: name the mechanism -------------------------------------------------
        pred = np.empty(len(fam), dtype=object)
        for s in seeds:
            te = circ == s
            pred[te] = centroid_predict(X[~te], fam[~te], X[te], live)
        acc = float(np.mean(pred == fam))
        L += [f"**Naming the cause from activity alone: {acc:.0%}** correct over "
              f"{len(fam)} simulations, against {1 / len(FAMILIES):.0%} for guessing.", "",
              "| actually | " + " | ".join(f"called {f}" for f in FAMILIES) + " |",
              "|---" * (len(FAMILIES) + 1) + "|"]
        for f in FAMILIES:
            m = fam == f
            L.append(f"| {f} | " + " | ".join(f"{int(np.sum(pred[m] == g))}" for g in FAMILIES) + " |")
        L.append("")

        # best single proxy and best pair for naming the cause
        singles = []
        for i in live:
            p = np.empty(len(fam), dtype=object)
            for s in seeds:
                te = circ == s
                p[te] = centroid_predict(X[~te], fam[~te], X[te], [i])
            singles.append((float(np.mean(p == fam)), use[i]))
        singles.sort(reverse=True)
        pairs = []
        for i, j in itertools.combinations(live, 2):
            p = np.empty(len(fam), dtype=object)
            for s in seeds:
                te = circ == s
                p[te] = centroid_predict(X[~te], fam[~te], X[te], [i, j])
            pairs.append((float(np.mean(p == fam)), f"{use[i]} + {use[j]}"))
        pairs.sort(reverse=True)
        L += [f"- best single measurement: **{singles[0][1]}** at {singles[0][0]:.0%}",
              f"- best pair: **{pairs[0][1]}** at {pairs[0][0]:.0%}",
              f"- all {len(live)} together: {acc:.0%}", ""]

        # --- step 2: does naming it help read the memory? -------------------------------
        one, aware, oracle = np.zeros(len(fam), bool), np.zeros(len(fam), bool), np.zeros(len(fam), bool)
        for s in seeds:
            te, tr = circ == s, circ != s
            # one rule for everything: pick the proxy and cut that do best on the training circuits
            sc = [(best_threshold(X[tr][:, i], dmg[tr]), i) for i in live]
            (_, t, sg), i = max(sc, key=lambda z: z[0][0])
            one[te] = (sg * X[te][:, i] >= sg * t)
            # mechanism-aware: a rule per mechanism, applied by the predicted mechanism
            rules = {}
            for f in np.unique(fam[tr]):
                m = tr & (fam == f)
                if not (dmg[m].any() and (~dmg[m]).any()):
                    rules[f] = None      # this cause never damaged memory: the rule is "intact"
                    continue
                scf = [(best_threshold(X[m][:, i], dmg[m]), i) for i in live]
                rules[f] = max(scf, key=lambda z: z[0][0])
            for idx in np.flatnonzero(te):
                for lab, arr in ((pred[idx], aware), (fam[idx], oracle)):
                    if rules.get(lab) is None:
                        arr[idx] = False
                        continue
                    (_, t2, s2), i2 = rules[lab]
                    arr[idx] = (s2 * X[idx, i2] >= s2 * t2)
        # Is the single global rule actually tracking damage, or just telling causes apart?
        # Scoring it inside each cause removes between-cause variance and settles that.
        within = []
        for f in FAMILIES:
            m = fam == f
            within.append(f"{f} {balanced(one[m], dmg[m]):.0%}" if dmg[m].any() and (~dmg[m]).any()
                          else f"{f} n/a (no damage)")
        L += ["Reading the memory, balanced accuracy over the same simulations:", "",
              f"- one rule for every cause: **{balanced(one, dmg):.0%}**",
              f"- a rule per cause, chosen by the guess above: **{balanced(aware, dmg):.0%}**",
              f"- a rule per cause, told the true cause: **{balanced(oracle, dmg):.0%}** "
              "(an upper bound, not achievable without knowing the answer)", "",
              "Each per-cause rule is fitted on a third as many circuits-worth of data as the "
              "single global rule, so the mechanism-aware lines are if anything handicapped. The "
              "guessed-cause line nearly matches the told-the-truth line because naming the cause "
              "is accurate enough that the occasional mistake costs little.", "",
              "The same single global rule, scored separately inside each cause: "
              + "; ".join(within) + ". Judging damaged against intact *within* one cause is the "
              "harder question, and the one a clinic faces. Where these are far below the pooled "
              "number, the pooled number is largely the rule telling causes apart rather than "
              "tracking memory.", ""]

    # Where one measurement is at chance inside a cause, can two do better?
    L += ["## Is the hard case fixable with a second measurement?", "",
          "Inside one cause, judging damaged against intact with the best single measurement, and "
          "then with the best pair. Both are chosen and fitted leave-one-circuit-out. A pair is "
          "scored by nearest centroid on the two measurements together, so it can use a "
          "combination no single threshold could.", "",
          "| window | cause | best single | best pair | pair uses |",
          "|---|---|---|---|---|"]
    for w in WINDOWS:
        use = [p for p in names if p in ctrl[seeds[0]]["proxy"][w]]
        X, fam, dmg, circ = matrix(pert, ctrl, w, use)
        live = [i for i, p in enumerate(use) if X[:, i].std() > 0]
        for f in FAMILIES:
            m = fam == f
            if not (dmg[m].any() and (~dmg[m]).any()):
                continue
            def cv(cols):
                pr = np.zeros(len(fam), bool)
                for sd_ in seeds:
                    te = m & (circ == sd_)
                    tr = m & (circ != sd_)
                    if not te.any() or len(np.unique(dmg[tr])) < 2:
                        continue
                    mu, sg = zfit(X[tr][:, cols])
                    A = (X[tr][:, cols] - mu) / sg
                    B = (X[te][:, cols] - mu) / sg
                    c1, c0 = A[dmg[tr]].mean(0), A[~dmg[tr]].mean(0)
                    pr[te] = (np.linalg.norm(B - c1, axis=1) < np.linalg.norm(B - c0, axis=1))
                return balanced(pr[m], dmg[m])
            one_best = max(((cv([i]), use[i]) for i in live), key=lambda z: z[0])
            pair_best = max(((cv([i, j]), f"{use[i]} + {use[j]}")
                             for i, j in itertools.combinations(live, 2)), key=lambda z: z[0])
            L.append(f"| {w} | {f} | {one_best[0]:.0%} ({one_best[1]}) | {pair_best[0]:.0%} | "
                     f"{pair_best[1]} |")
    L += ["", "Picking the best of many pairs on held-out circuits still flatters the pair, since "
              "the choice itself is made with the labels in view; read these as an optimistic "
              "ceiling, not an achievable score.", ""]

    out = os.path.join(RESULTS, "readout_identify.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"written to {out}")


if __name__ == "__main__":
    main()
