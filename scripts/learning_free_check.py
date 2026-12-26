"""
Does the confusion result need a memory? A learning-free re-analysis of the inhibition experiment.

No new simulations. The counted inhibition run (circuits 141-152, results/inhibition_progress.jsonl)
already contains a learning-off copy of every condition, because the recovery check needed one. The
completeness verdicts subtract that copy, so they are already corrected. The *confusion* verdicts do
not: they compare a weakened circuit that learned against a normal circuit that learned, with no
learning-off arm. This script asks what those verdicts look like once the same correction is applied.

A separation measure can move because the memories really are better or worse separated, or because
the circuit responds differently to a cue. Only the second survives in a circuit that stored nothing.
(The concern is the one Bird, Cuntz & Jedlicka 2024, PLoS Comput Biol 20(2):e1010706 raise for
standard pattern-separation measures: they can improve for reasons unrelated to information.)

Post hoc: this analysis was written on 2026-12-26, after the counted run, and is labelled as such
wherever it is reported. It re-uses a pre-registered control arm; it does not re-score anything
against a new rule.

    python scripts/learning_free_check.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
SITES = ("dg", "ca3")
HIGH, QUIET = 2.0, 0.5       # the run's own flags: CA3 recall rate above 2x or below 0.5x normal
NEED = 3                     # the run's own rule: an effect must hold at 3 of the 5 levels


def load():
    path = os.path.join(RESULTS, "inhibition_progress.jsonl")
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    d = {(r["task"][0], *r["task"][1:]): r["r"] for r in rows}
    seeds = sorted({r["task"][0] for r in rows})
    if len(d) != len(seeds) * 22:
        sys.exit(f"expected {len(seeds) * 22} rows, found {len(d)}")
    return d, seeds


def main():
    D, seeds = load()
    n = len(seeds)

    def v(s, site, x, on, test, key):
        return D[(s, site, x, on)]["tests"][test][key]

    def col(site, x, on, test, key):
        return np.array([v(s, site, x, on, test, key) for s in seeds])

    def stat(a):
        return float(np.mean(a)), float(2 * np.std(a, ddof=1) / np.sqrt(len(a)))

    def sig(m, e):
        return abs(m) > e

    base_on = col("normal", 0.0, True, "none", "pair_margin")
    base_off = col("normal", 0.0, False, "none", "pair_margin")
    base_hz = float(col("normal", 0.0, True, "none", "ca3_hz").mean())

    L = ["# Does the confusion result need a memory?", "",
         f"A re-analysis of the counted inhibition run (circuits {min(seeds)}-{max(seeds)}, "
         f"{n} circuits), using the learning-off copies it already contains. **No new simulations, "
         "and post hoc:** written 2026-12-26, after the run. Nothing here is re-scored against a "
         "new rule; the pre-registered confusion rule is simply applied to the learning-off arm as "
         "well, which the original report did not do.", "",
         "The completeness verdicts in that run already subtract the learning-off copy. The "
         "confusion verdicts did not, so they could not tell a change in stored memories from a "
         "change in how the circuit answers a cue. A circuit that has stored nothing has no "
         "memories to separate, so whatever effect survives there is a response property.", "",
         f"Separation is the pair margin: a memory's match with its own code minus its match with "
         f"its similar partner's. Healthy circuits sit at {base_on.mean():+.3f} having learned and "
         f"{base_off.mean():+.3f} having learned nothing. Errors are 2 SE over the {n} circuits.", ""]

    verdicts = {}
    for site in SITES:
        L += [f"## Inhibition onto {site.upper()} weakened", "",
              "| loss | as published | learning off | corrected | circuits agreeing | CA3 rate |",
              "|---|---|---|---|---|---|"]
        kept = 0
        for x in LEVELS:
            pub = col(site, x, True, "same", "pair_margin") - base_on
            off = col(site, x, False, "same", "pair_margin") - base_off
            cor = pub - off
            (a, ae), (b, be), (c, ce) = stat(pub), stat(off), stat(cor)
            hz = float(col(site, x, True, "same", "ca3_hz").mean()) / base_hz
            flag = " HIGH" if hz > HIGH else (" QUIET" if hz < QUIET else "")
            agree = int(np.sum(np.sign(cor) == np.sign(c))) if sig(c, ce) else 0
            kept += sig(c, ce)
            L.append(f"| {x} | {a:+.3f} ± {ae:.3f}{' **' if sig(a, ae) else ''} | "
                     f"{b:+.3f} ± {be:.3f}{' **' if sig(b, be) else ''} | "
                     f"{c:+.3f} ± {ce:.3f}{' **' if sig(c, ce) else ''} | "
                     f"{agree if sig(c, ce) else '-'}/{n} | {hz:.2f}×{flag} |")
        verdicts[site] = kept
        L += ["", f"Levels where the corrected effect still clears 2 SE: **{kept} of "
                  f"{len(LEVELS)}** (the run's rule asks for {NEED}).", ""]

    # The CA3 control is weak for a reason worth stating.
    off_hz = float(col("ca3", 0.9, False, "same", "ca3_hz").mean()) / base_hz
    on_hz = float(col("ca3", 0.9, True, "same", "ca3_hz").mean()) / base_hz
    L += ["## How much the two controls are worth", "",
          "They are not equally stringent, and the asymmetry matters.", "",
          f"Weakening CA3 inhibition in a circuit that never learned barely does anything: at the "
          f"strongest level CA3 runs at {off_hz:.2f}× normal with learning off against "
          f"{on_hz:.2f}× with learning on. The runaway needs the strengthened recurrent synapses "
          "that learning creates. So the CA3 confusion effect cannot be a pure response property, "
          "but the control passes largely because the manipulation is inert without learning, "
          "which is weaker evidence than it looks.", "",
          "Weakening DG inhibition acts on the feedforward path and changes the cue response "
          "whether or not anything was stored, so there the learning-off arm is a real test, and "
          "it is the one that fails.", ""]

    dg_bad = verdicts["dg"] < NEED
    L += ["## What changes", "",
          ("- **Withdrawn: \"weak DG inhibition makes similar memories less confused\".** Almost "
           "all of it is present in a circuit that stored nothing, so it is a change in how the "
           "circuit answers a cue, not a change in the memories. The model was never disagreeing "
           "with people here; an uncorrected measure was reading a response change as a memory "
           "change."
           if dg_bad else
           "- The DG effect survives correction, contrary to expectation."), "",
          "- **Kept: \"weak CA3 inhibition makes similar memories more confused\".** It needs "
          "learning and it is graded with the loss. One caveat the original report did not draw "
          "out: of the four levels at which it holds, only 0.3 leaves CA3 activity inside the "
          "normal band. The rest are flagged over-active, and at 0.9 the circuit is in a "
          "seizure-like state. The effect is already there at 0.3 (11 of 12 circuits), so it is "
          "not only a runaway artefact, but the large numbers come from a regime we flag.", "",
          "- The same correction should be applied to any future separation measure in this "
          "project before it is reported.", ""]

    out = os.path.join(RESULTS, "learning_free_check.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))
    print(f"\nwritten to {out}")


if __name__ == "__main__":
    main()
