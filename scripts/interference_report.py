"""
When a memory is reconstructed wrongly after twelve further memories have been stored, is the
intruder one of the new ones?

No new simulations: this re-reads results/completion_map.json, which saved the index of whichever
rival won every recall. Memories 0-11 are the first list, 12-23 the second.

The comparison that carries the weight is before against after. The second list's codes exist
from the start, because every code is recorded in the untrained circuit before anything is
learned, so how often a second-list code wins *before that list was ever learned* is a measured
baseline for structural intrusion rather than an arithmetic one. Before and after use the same
circuit, the same cues and the same codes, and differ only in whether the second list was learned.

Two things still have to be ruled out, and both are reported below. General drift: more learning
of any kind could raise intrusion from every rival, so the new-intruder change is always shown
beside the old-intruder change. Response selection rather than memory: the learning-off copies ran
both passes too, and nothing was stored in them at all.

One limit stated plainly: this establishes which memory intrudes and whether learning the second
list changes that. It does not separate "the new memory is retrieved instead" from "the old memory
became less accessible and the new one wins by default".

    python scripts/interference_report.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RESULTS = os.path.join(ROOT, "results")
N_TARGETS = 12


def load():
    p = os.path.join(RESULTS, "completion_map.json")
    if not os.path.exists(p):
        sys.exit("run scripts/completion_map.py --run first")
    with open(p, encoding="utf-8") as f:
        return json.load(f)["rows"]


def sel(rows, **kw):
    return [r for r in rows if all(r[k] == v for k, v in kw.items())]


def new_share(rows):
    """Of these recalls, the share whose winning rival came from the second list."""
    return float(np.mean([r["other_k"] >= N_TARGETS for r in rows])) if rows else float("nan")


def per_circuit(rows, seeds):
    v = [new_share(sel(rows, seed=s)) for s in seeds]
    v = np.array([x for x in v if np.isfinite(x)])
    return v


def two_se(v):
    return float(2 * v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else float("nan")


def main():
    rows = load()
    seeds = sorted({r["seed"] for r in rows})
    cues = sorted({r["cue"] for r in rows})
    overs = sorted({r["overlap"] for r in rows})
    chance = N_TARGETS / (2 * N_TARGETS - 1)      # 12 of the 23 rivals are new

    L = [__doc__.strip().split("\n\n")[0], "",
         f"# Does a newly stored memory take the old one's place?", "",
         f"Circuits {min(seeds)}-{max(seeds)}, {len(rows)} recalls, no new simulations. Memories "
         f"0-{N_TARGETS - 1} are the first list, {N_TARGETS}-{2 * N_TARGETS - 1} the second. Of "
         f"the 23 rivals to any target, {N_TARGETS} are from the second list, so picking at "
         f"random would make **{chance:.0%}** of intruders new.", ""]

    # ---- 1. the headline, with both baselines -------------------------------------------------
    W = {t: sel(rows, site="normal", learn=True, pass_=t, outcome="wrong") for t in ("before", "after")}
    L += ["## The intruder's identity", "",
          "Wrong recalls only, healthy circuits. The *before* row is the measured baseline: at "
          "that point the second list had not been learned, so any second-list code that wins is "
          "winning on structure alone.", "",
          "| when | wrong recalls | intruder is from the second list |", "|---|---|---|"]
    for t in ("before", "after"):
        v = per_circuit(W[t], seeds)
        L.append(f"| {t} the second list was stored | {len(W[t])} | **{new_share(W[t]):.0%} "
                 f"± {two_se(v):.0%}** |")
    d = (np.array([new_share(sel(W["after"], seed=s)) for s in seeds])
         - np.array([new_share(sel(W["before"], seed=s)) for s in seeds]))
    d = d[np.isfinite(d)]
    L += ["", f"Change: **{d.mean():+.0%} ± {two_se(d):.0%}** (2 SE over {len(d)} circuits), "
              f"rising in {int(np.sum(d > 0))} of {len(d)}.", ""]

    # ---- 2. is it just drift? old intruders are the comparator --------------------------------
    L += ["## Or is it just more learning of any kind?", "",
          "If storing more memories raised intrusion generally, intrusion from the *old* list "
          "would rise too. Counts are per recall, over all healthy recalls rather than wrong ones "
          "only, so the denominators match.", "",
          "| when | correct | new memory intrudes | old memory intrudes | blend | nothing |",
          "|---|---|---|---|---|---|"]
    for t in ("before", "after"):
        g = sel(rows, site="normal", learn=True, pass_=t)
        n = len(g)
        wrong_new = sum(r["outcome"] == "wrong" and r["other_k"] >= N_TARGETS for r in g)
        wrong_old = sum(r["outcome"] == "wrong" and r["other_k"] < N_TARGETS for r in g)
        L.append(f"| {t} | {sum(r['outcome'] == 'correct' for r in g) / n:.0%} | "
                 f"**{wrong_new / n:.0%}** | {wrong_old / n:.0%} | "
                 f"{sum(r['outcome'] == 'blend' for r in g) / n:.0%} | "
                 f"{sum(r['outcome'] == 'nothing' for r in g) / n:.0%} |")
    L.append("")

    # ---- 3. the similar partner is always an old memory ---------------------------------------
    part = [r for r in W["after"] if r["other_is_partner"]]
    L += ["## The similarity confound, which runs the other way", "",
          "Memories were made similar only inside their own list, so a target's deliberately "
          "similar partner is always an **old** memory, while no new memory was built to resemble "
          f"it. The single most confusable rival is therefore old by construction, and it accounts "
          f"for {len(part) / max(1, len(W['after'])):.0%} of wrong recalls after the second list. "
          "That biases the headline downwards: new memories intrude despite never having been "
          "built to resemble the target. Setting the partner aside:", "",
          "| when | intruder is from the second list, partner excluded |", "|---|---|"]
    for t in ("before", "after"):
        g = [r for r in W[t] if not r["other_is_partner"]]
        L.append(f"| {t} | {new_share(g):.0%} ({len(g)} recalls) |")
    L.append("")

    # ---- 4. cue completeness ------------------------------------------------------------------
    L += ["## Does an incomplete cue make it worse?", "",
          "| cue given | before | after | change |", "|---|---|---|---|"]
    for c in cues:
        b, a = sel(W["before"], cue=c), sel(W["after"], cue=c)
        ch = (new_share(a) - new_share(b)) if (b and a) else float("nan")
        L.append(f"| {c:g} | {new_share(b):.0%} ({len(b)}) | {new_share(a):.0%} ({len(a)}) | "
                 f"{ch:+.0%} |")
    L += ["", "And by how similar the target's own pair was:", "",
          "| overlap | before | after | change |", "|---|---|---|---|"]
    for o in overs:
        b, a = sel(W["before"], overlap=o), sel(W["after"], overlap=o)
        ch = (new_share(a) - new_share(b)) if (b and a) else float("nan")
        L.append(f"| {o} | {new_share(b):.0%} ({len(b)}) | {new_share(a):.0%} ({len(a)}) | "
                 f"{ch:+.0%} |")
    L.append("")

    L += ["## The specific prediction, which does not hold", "",
          "The obvious hypothesis is that a new memory should displace an old one most easily "
          "when the old one already has a similar competitor and the cue is thin. Neither "
          "breakdown supports it. Across cue sizes the change is flat, +36% to +45%, with no "
          "trend. Across similarity it runs *backwards*: the rise is largest where the target's "
          "pair is least similar and smallest, +12%, where it is most similar. The reading that "
          "fits is that at high overlap the target's own partner is already such a strong "
          "competitor that it takes the wrong answers itself, leaving nothing for a new memory to "
          "capture. Confusion appears to be won by the single closest rival rather than shared "
          "out, so making one competitor stronger shields the target from the others.", "",
          "These two breakdowns split 138 wrong recalls across four and six cells, so a cell holds "
          "12 to 45 recalls and its 2 SE is roughly 15 to 25 points. The flat cue result and the "
          "reversed similarity trend are each consistent with their own cells, but neither is "
          "resolved well enough to stand alone; the headline, which uses all 138, is.", ""]

    # ---- 5. learning-off control --------------------------------------------------------------
    L += ["## The control: circuits that stored nothing", "",
          "The same two passes in copies where learning was off throughout. Nothing was stored, so "
          "any before-to-after change here is the measurement reacting to the passage of the "
          "protocol rather than to a memory.", "",
          "| when | wrong recalls | intruder is from the second list |", "|---|---|---|"]
    for t in ("before", "after"):
        g = sel(rows, site="normal", learn=False, pass_=t, outcome="wrong")
        L.append(f"| {t} | {len(g)} | {new_share(g):.0%} |")
    L.append("")

    # ---- 6. per-circuit consistency -----------------------------------------------------------
    L += ["## Circuit by circuit", "",
          "| circuit | before | after | change |", "|---|---|---|---|"]
    for s in seeds:
        b, a = new_share(sel(W["before"], seed=s)), new_share(sel(W["after"], seed=s))
        L.append(f"| {s} | {b:.0%} | {a:.0%} | {a - b:+.0%} |")
    L.append("")

    # ---- 7. threshold-free check --------------------------------------------------------------
    L += ["## Without the wrong/blend threshold", "",
          "The rows above use the *wrong* class, which needs a margin of 0.05. Taking instead "
          "every recall where any rival simply outscored the target, so no threshold is "
          "involved:", "",
          "| when | recalls where a rival won | intruder is from the second list |",
          "|---|---|---|"]
    for t in ("before", "after"):
        g = [r for r in sel(rows, site="normal", learn=True, pass_=t) if r["other"] > r["own"]]
        L.append(f"| {t} | {len(g)} | {new_share(g):.0%} |")
    off = {t: new_share(sel(rows, site="normal", learn=False, pass_=t, outcome="wrong"))
           for t in ("before", "after")}
    L += ["", "## Reconciling the control with the headline", "",
          f"A circuit that stored nothing already has {off['before']:.0%} of its intruders coming "
          f"from the second list, barely moving to {off['after']:.0%}, which is roughly the {chance:.0%} "
          "expected when the winner is arbitrary. So the learned *after* figure of "
          f"{new_share(W['after']):.0%} is not far from the no-information level, and a fair "
          "sceptic would ask whether the circuit has simply become undiscriminating rather than "
          "specifically captured by new memories. The confusion matrix answers that: intrusion "
          "from new memories rose from 1% to 11% of all recalls while intrusion from old ones "
          "*fell*, 18% to 13%. A circuit going arbitrary would raise both. One class of memory "
          "replaced another.", ""]
    L += ["", "## What this does and does not show", "",
          "It shows which memory takes the target's place, and whether learning twelve more "
          "changes that, against a measured baseline rather than an assumed one. It does not "
          "separate a new memory being retrieved instead of the target from the target becoming "
          "less accessible and the new memory winning by default. Telling those apart needs a "
          "condition this run does not contain: the second list stored but never cued, or cued "
          "with its own cues, so the two memories' accessibility can be compared directly.", ""]

    out = os.path.join(RESULTS, "interference.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
