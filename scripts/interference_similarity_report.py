"""
Score the similarity-displacement experiment against the rules fixed before it ran.

Nothing here chooses a measure after seeing the data: the primary measure, the hypothesis test and
the secondary measures are the ones in the spec entry of 2026-12-27, and the prediction - arm B
larger if displacement follows resemblance to the target, arm C larger if it follows resemblance to
the competitor - was recorded before the first simulation.

    python scripts/interference_similarity_report.py [--check]
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")
from scripts.interference_similarity import ARMS, CUES, NEW_OVERLAP, OVERLAPS, classify  # noqa: E402

LABEL = {"unrelated": "A unrelated - built independently of everything stored",
         "like_target": "B like_target - similar to the memory under test",
         "like_rival": "C like_rival - similar to that memory's partner"}


def load(check):
    name = "interference_similarity_check" if check else "interference_similarity"
    path = os.path.join(RESULTS, f"{name}_progress.jsonl")
    R = {}
    for ln in open(path, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        d = json.loads(ln)
        R[tuple(d["task"])] = d["r"]
    return R, name


def stat(xs):
    xs = np.asarray(xs, float)
    if len(xs) < 2:
        return float(xs.mean()), float("inf")
    return float(xs.mean()), float(xs.std(ddof=1) / np.sqrt(len(xs)))


def rows_of(rec):
    out = []
    for r in rec["rows"]:
        r = dict(r)
        r["outcome"] = classify(r["own"], r["other"], r["flat"])
        out.append(r)
    return out


def new_rate(rows, tag):
    """The primary measure: second-list intrusions as a share of ALL recalls in this pass.

    The denominator is fixed by the design and identical with learning on and off, which is why
    this replaced the share-of-wrong version after the protocol check.
    """
    rs = [r for r in rows if r["pass_"] == tag]
    if not rs:
        return None, 0
    hit = [r for r in rs if r["outcome"] == "wrong" and r["other_is_new"]]
    return len(hit) / len(rs), len(rs)


def new_share(rows, tag):
    """Secondary, and unstable: of the wrong recalls only, the share won by a new memory."""
    wrong = [r for r in rows if r["pass_"] == tag and r["outcome"] == "wrong"]
    if not wrong:
        return None, 0
    return sum(r["other_is_new"] for r in wrong) / len(wrong), len(wrong)


def per_circuit(R, seeds, arm, learn):
    """The primary measure per circuit, so the spread is over circuits and never over recalls."""
    out = {}
    for s in seeds:
        rec = R.get((s, arm, learn))
        if rec is None:
            continue
        rows = rows_of(rec)
        b, nb = new_rate(rows, "before")
        a, na = new_rate(rows, "after")
        sb, _ = new_share(rows, "before")
        sa, _ = new_share(rows, "after")
        own_b = np.mean([r["own"] for r in rows if r["pass_"] == "before"])
        own_a = np.mean([r["own"] for r in rows if r["pass_"] == "after"])
        out[s] = dict(before=b, after=a, n_before=nb, n_after=na,
                      rise=None if (a is None or b is None) else a - b,
                      share_rise=None if (sa is None or sb is None) else sa - sb,
                      own_drop=float(own_a - own_b))
    return out


def main():
    check = "--check" in sys.argv
    R, name = load(check)
    seeds = sorted({t[0] for t in R})
    L = [f"# Does a new memory displace an old one by resembling it, or by resembling its rival?",
         "",
         f"{'Protocol check on training circuits' if check else 'Counted run'}: "
         f"{len(seeds)} circuits, three arms, each with learning on and off. Scored against the "
         "rules fixed in the spec before the run; the prediction was recorded there too.", "",
         f"New memories in arms B and C are similar to their anchor at {NEW_OVERLAP:g}, the same "
         "value in both, so the arms differ only in which old memory they resemble. Six memories "
         f"are tested per circuit, one per overlap in {OVERLAPS}, each cued at {CUES}.", ""]

    stats = {}
    L += ["## Primary measure: new-memory intrusions as a share of all recalls", "",
          "Second-list memories winning a recall outright, counted against every recall in the "
          "pass rather than against the wrong ones only. The denominator is fixed by the design, "
          "which is why this replaced the share-of-wrong measure after the protocol check.", "",
          "| arm | before | after | rise, learning on | rise, learning off | corrected |",
          "|---|---|---|---|---|---|"]
    for arm in ARMS:
        on = per_circuit(R, seeds, arm, True)
        off = per_circuit(R, seeds, arm, False)
        rise_on = [v["rise"] for v in on.values() if v["rise"] is not None]
        rise_off = [v["rise"] for v in off.values() if v["rise"] is not None]
        b = [v["before"] for v in on.values() if v["before"] is not None]
        a = [v["after"] for v in on.values() if v["after"] is not None]
        shared = [s for s in on if on[s]["rise"] is not None and off.get(s, {}).get("rise")
                  is not None]
        corr = [on[s]["rise"] - off[s]["rise"] for s in shared]
        stats[arm] = dict(on=on, off=off, corrected={s: on[s]["rise"] - off[s]["rise"]
                                                     for s in shared})
        mo, so = stat(rise_on) if rise_on else (float("nan"), float("inf"))
        mf, sf = stat(rise_off) if rise_off else (float("nan"), float("inf"))
        mc, sc = stat(corr) if corr else (float("nan"), float("inf"))
        L.append(f"| {LABEL[arm]} | {np.mean(b):.0%} | {np.mean(a):.0%} | "
                 f"{mo:+.1%} ± {2 * so:.1%} | {mf:+.1%} ± {2 * sf:.1%} | "
                 f"**{mc:+.1%} ± {2 * sc:.1%}**{'' if abs(mc) > 2 * sc else ' (not beyond 2 SE)'} |")
    L.append("")

    L += ["## The hypothesis test: B against C, paired by circuit", ""]
    bc = [stats["like_target"]["corrected"][s] - stats["like_rival"]["corrected"][s]
          for s in stats["like_target"]["corrected"]
          if s in stats["like_rival"]["corrected"]]
    if bc:
        m, se = stat(bc)
        clears = abs(m) > 2 * se
        who = "resemblance to the target" if m > 0 else "resemblance to the competitor"
        L += [f"B minus C, over {len(bc)} circuits: **{m:+.1%} ± {2 * se:.1%}**, "
              f"{'clearing' if clears else 'not clearing'} 2 SE. "
              f"B is larger in {sum(x > 0 for x in bc)} of {len(bc)} circuits.", "",
              ("Displacement follows " + who + "." if clears else
               "Neither account is supported over the other by this test. The sign points to "
               + who + ", but within noise, and the rule fixed in advance was 2 SE."), ""]

    L += ["## Secondary: the same thing as a share of wrong recalls only", "",
          "The measure the rules originally named, kept because it is the one comparable with "
          "results/interference.md, and reported with the instability that retired it: its "
          "denominator is a handful of recalls per circuit, so a single recall moves it several "
          "points.", "", "| arm | rise, learning on | rise, learning off |", "|---|---|---|"]
    for arm in ARMS:
        ron = [v["share_rise"] for v in stats[arm]["on"].values() if v["share_rise"] is not None]
        rof = [v["share_rise"] for v in stats[arm]["off"].values() if v["share_rise"] is not None]
        mo, so = stat(ron) if ron else (float("nan"), float("inf"))
        mf, sf = stat(rof) if rof else (float("nan"), float("inf"))
        L.append(f"| {arm} | {mo:+.1%} ± {2 * so:.1%} ({len(ron)} circuits) | "
                 f"{mf:+.1%} ± {2 * sf:.1%} ({len(rof)} circuits) |")
    L.append("")

    L += ["## Secondary: is the target still accessible?", "",
          "Change in the tested memory's own completeness, after the second list minus before, "
          "with the learning-off arm subtracted.", "", "| arm | change in completeness |",
          "|---|---|"]
    for arm in ARMS:
        on, off = stats[arm]["on"], stats[arm]["off"]
        shared = [s for s in on if s in off]
        d = [on[s]["own_drop"] - off[s]["own_drop"] for s in shared]
        m, se = stat(d)
        L.append(f"| {LABEL[arm][:1]} {arm} | {m:+.3f} ± {2 * se:.3f} |")
    L.append("")

    L += ["## Secondary: blends or outright intrusions", "",
          "| arm | pass | correct | blend | wrong | nothing |", "|---|---|---|---|---|---|"]
    for arm in ARMS:
        for tag in ("before", "after"):
            cnt = {o: 0 for o in ("correct", "blend", "wrong", "nothing")}
            tot = 0
            for s in seeds:
                rec = R.get((s, arm, True))
                if rec is None:
                    continue
                for r in rows_of(rec):
                    if r["pass_"] == tag:
                        cnt[r["outcome"]] += 1
                        tot += 1
            if tot:
                L.append(f"| {arm} | {tag} | " + " | ".join(
                    f"{cnt[o] / tot:.0%}" for o in ("correct", "blend", "wrong", "nothing")) + " |")
    L.append("")

    L += ["## Per circuit", "", "| arm | circuits with a positive corrected rise | wrong recalls "
          "scored, before / after |", "|---|---|---|"]
    for arm in ARMS:
        c = stats[arm]["corrected"]
        nb = sum(v["n_before"] for v in stats[arm]["on"].values())
        na = sum(v["n_after"] for v in stats[arm]["on"].values())
        L.append(f"| {arm} | {sum(v > 0 for v in c.values())} of {len(c)} | {nb} / {na} |")
    L.append("")

    out = os.path.join(RESULTS, f"{name}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"wrote results/{os.path.basename(out)}")


if __name__ == "__main__":
    main()
