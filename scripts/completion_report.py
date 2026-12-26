"""
Scoring for scripts/completion_map.py. Reads results/completion_map.json and writes
results/completion_map.md.

The point of the experiment is that one completeness score cannot tell apart a circuit that
returns nothing from one that confidently returns the wrong memory. So every table here reports
the mix of outcomes, and puts the completeness score beside it to show where the two disagree.

    python scripts/completion_report.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RESULTS = os.path.join(ROOT, "results")
OUTCOMES = ("correct", "blend", "wrong", "nothing")


def load():
    with open(os.path.join(RESULTS, "completion_map.json"), encoding="utf-8") as f:
        d = json.load(f)
    return d, d["rows"]


def share(rows, outcome):
    return float(np.mean([r["outcome"] == outcome for r in rows])) if rows else float("nan")


def mix(rows):
    return {o: share(rows, o) for o in OUTCOMES}


def sel(rows, **kw):
    return [r for r in rows if all(r[k] == v for k, v in kw.items())]


def share_err(rows, outcome):
    per = {}
    for r in rows:
        per.setdefault(r["seed"], []).append(r["outcome"] == outcome)
    v = np.array([np.mean(x) for x in per.values()])
    return float(2 * v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else float("nan")


def table(L, rows, group_key, values, label):
    L += [f"| {label} | " + " | ".join(OUTCOMES) + " | completeness |",
          "|---" * (len(OUTCOMES) + 2) + "|"]
    for v in values:
        g = sel(rows, **{group_key: v})
        if not g:
            continue
        m = mix(g)
        own = float(np.mean([r["own"] for r in g]))
        L.append(f"| {v} | " + " | ".join(f"{m[o]:.0%}" for o in OUTCOMES) + f" | {own:.3f} |")
    L.append("")


def main():
    if not os.path.exists(os.path.join(RESULTS, "completion_map.json")):
        sys.exit("run scripts/completion_map.py --run first")
    d, rows = load()
    cues = sorted({r["cue"] for r in rows})
    overs = sorted({r["overlap"] for r in rows})
    seeds = sorted({r["seed"] for r in rows})

    L = ["# Where completing a memory turns into completing the wrong one", "",
         f"Circuits {min(seeds)}-{max(seeds)} ({len(seeds)} circuits), {len(rows)} recalls. Rules "
         "and thresholds fixed before the run (spec change log, 2026-12-26). Each recall is sorted "
         "into one of five outcomes rather than scored only for completeness: **correct** (its own "
         "code wins clearly), **wrong** (another memory's code wins clearly), **blend** (two win "
         "together), **partial** (something came back, too weak to call) and **nothing**. "
         f"A code wins by {d['t_margin']}; below {d['t_floor']} the response matches no code "
         "at all. The outcome turns on which code wins rather than on an absolute bar, because "
         "the codes are recorded from the untrained circuit, so an untrained circuit matches its "
         "own code well by construction.", "",
         "Completeness, the single score used everywhere else in this project, is in the last "
         "column of every table so the two can be compared directly.", ""]

    H = sel(rows, site="normal", learn=True, pass_="before")
    L += ["## Healthy, before any interference", "", "### By how much of the cue is given", ""]
    table(L, H, "cue", cues, "cue given")
    L += ["### By how similar the two memories are", ""]
    table(L, H, "overlap", overs, "overlap")

    L += ["### The boundary itself", "",
          "Share of recalls that returned **the wrong memory**, by overlap and cue. This is the "
          "cell the experiment exists to find.", "",
          "| overlap \\\\ cue | " + " | ".join(f"{c:g}" for c in cues) + " |",
          "|---" * (len(cues) + 1) + "|"]
    for ov in overs:
        cells = []
        for c in cues:
            g = sel(H, overlap=ov, cue=c)
            cells.append(f"{share(g, 'wrong'):.0%}" if g else "-")
        L.append(f"| {ov} | " + " | ".join(cells) + " |")
    worst = max(((share(sel(H, overlap=o, cue=c), "wrong"), o, c) for o in overs for c in cues
                 if sel(H, overlap=o, cue=c)), default=(0, None, None))
    if worst[1] is not None:
        g = sel(H, overlap=worst[1], cue=worst[2])
        L += ["", f"Worst cell: overlap {worst[1]}, cue {worst[2]:g} — **{worst[0]:.0%} ± "
                  f"{share_err(g, 'wrong'):.0%}** wrong (2 SE over circuits), with completeness "
                  f"{np.mean([r['own'] for r in g]):.2f} and {share(g, 'nothing'):.0%} returning "
                  "nothing.", ""]
    L += ["", "And the same cells scored the usual way, as mean completeness:", "",
          "| overlap \\\\ cue | " + " | ".join(f"{c:g}" for c in cues) + " |",
          "|---" * (len(cues) + 1) + "|"]
    for ov in overs:
        cells = []
        for c in cues:
            g = sel(H, overlap=ov, cue=c)
            cells.append(f"{np.mean([r['own'] for r in g]):.2f}" if g else "-")
        L.append(f"| {ov} | " + " | ".join(cells) + " |")
    L.append("")

    # is the wrong memory the similar partner?
    wrong = [r for r in H if r["outcome"] == "wrong"]
    if wrong:
        L += [f"When the circuit returned the wrong memory, it was the similar partner "
              f"**{np.mean([r['other_is_partner'] for r in wrong]):.0%}** of the time "
              f"(1 of 23 rivals, so {1 / 23:.0%} if it were picking at random).", ""]

    L += ["## Does storing more memories bury the old ones?", "",
          "The same 12 memories, recalled before and after 12 further memories were stored.", ""]
    for tag, lab in (("before", "before the second list"), ("after", "after the second list")):
        g = sel(rows, site="normal", learn=True, pass_=tag)
        m = mix(g)
        L.append(f"- **{lab}:** " + ", ".join(f"{o} {m[o]:.0%}" for o in OUTCOMES)
                 + f"; completeness {np.mean([r['own'] for r in g]):.3f}")
    b, a = sel(rows, site="normal", learn=True, pass_="before"), sel(rows, site="normal", learn=True, pass_="after")
    per = {}
    for r in b:
        per.setdefault(r["seed"], [0, 0])[0] += r["own"] / (len(b) / len(seeds))
    for r in a:
        per.setdefault(r["seed"], [0, 0])[1] += r["own"] / (len(a) / len(seeds))
    dv = np.array([q[1] - q[0] for q in per.values()])
    L += ["", f"Change in completeness: **{dv.mean():+.3f} ± {2 * dv.std(ddof=1) / np.sqrt(len(dv)):.3f}** "
              f"(2 SE over {len(dv)} circuits), falling in {int(np.sum(dv < 0))} of {len(dv)}.", ""]

    # the same rows scored a second, independent way
    agree = float(np.mean([r["outcome"] == r["outcome_jac"] for r in rows]))
    L += ["## Scored a second way", "",
          "Every recall above is scored by the correlation between the response and the code. "
          "Scoring instead by which cells fired, ignoring how fast, the two agree on "
          f"**{agree:.0%}** of all {len(rows)} recalls. Where they disagree the correlation "
          "measure is the one reported, as everywhere else in this project.", "",
          "| scoring | " + " | ".join(OUTCOMES) + " |", "|---" * (len(OUTCOMES) + 1) + "|"]
    for key, lab in (("outcome", "correlation (used)"), ("outcome_jac", "which cells fired")):
        m = {o: float(np.mean([r[key] == o for r in H])) for o in OUTCOMES}
        L.append(f"| {lab} | " + " | ".join(f"{m[o]:.0%}" for o in OUTCOMES) + " |")
    L.append("")

    L += ["## With CA3 inhibition weakened", "",
          "Learning-off copies are listed beside each condition, because a 2026-12-26 re-analysis "
          "showed an uncorrected measure can report a cue-response change as a memory change "
          "(results/learning_free_check.md). An outcome shift that also appears with learning off "
          "is not about the memories.", ""]
    L += ["| condition | learning | " + " | ".join(OUTCOMES) + " | completeness |",
          "|---" * (len(OUTCOMES) + 3) + "|"]
    for site, lvl in (("normal", 0.0), ("ca3", 0.3), ("ca3", 0.7)):
        for on in (True, False):
            g = sel(rows, site=site, level=lvl, learn=on, pass_="before")
            if not g:
                continue
            m = mix(g)
            name = "normal" if site == "normal" else f"CA3 inhibition -{lvl:g}"
            L.append(f"| {name} | {'on' if on else 'off'} | "
                     + " | ".join(f"{m[o]:.0%}" for o in OUTCOMES)
                     + f" | {np.mean([r['own'] for r in g]):.3f} |")
    L.append("")

    with open(os.path.join(RESULTS, "completion_map.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
