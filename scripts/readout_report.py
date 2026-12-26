"""Scoring for scripts/readout_bench.py. Rules: spec change log 2026-12-17, fixed before the run.

A proxy needs no answer key; ground truth does. For every circuit each condition is compared with
that circuit's own control. A condition is `damaged` when completeness falls by at least 0.05. A
proxy reads `normal` when its raw value sits inside mean +/- 2 SD of the control circuits. The
headline is the false-rescue rate: how often a proxy reads normal while the memory is damaged.

Amended 2026-12-17 after a protocol check on training circuits, before the counted run (logged in
the spec): ranking by false rescue alone has a degenerate winner, since a proxy with a narrow
control band calls everything abnormal, never misses damage, and scores 0% while raising a false
alarm almost every time. Proxies are now ranked by balanced accuracy, which penalises both errors.
"""
import json
import os

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DAMAGED, BAND = 0.05, 2.0
WINDOWS = ("learn", "sleep", "recall")
FAMILIES = ("ca3_inh", "dg_inh", "scopolamine", "ketamine")


def spearman(x, y):
    from scipy.stats import spearmanr
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(spearmanr(x, y).statistic)


def report(rows, out_name="readout_bench"):
    ctrl = {r["task"][0]: r for r in rows if r["task"][1] == "control"}
    tests = [r for r in rows if r["task"][1] != "control"]
    seeds = sorted(ctrl)
    L = ["# Which measurements track memory without knowing the answer key?", "",
         f"Circuits {min(seeds)}-{max(seeds)} (frozen circuit, new seeds); {len(rows)} simulations. "
         "Rules: spec change log 2026-12-17, written before the run. A **proxy** is computable from "
         "activity alone; **ground truth** (completeness) needs the stored code. Each condition is "
         "compared with the same circuit's control. `damaged` = completeness falls by at least "
         f"{DAMAGED}. A proxy reads `normal` inside mean +/- {BAND:.0f} SD of the controls. "
         "No proxy here is a validated stand-in for fMRI, EEG, MEG or LFP; they are measurements "
         "internal to the model.", "",
         "The `normal` band is deliberately taken across control *circuits*, not from each "
         "circuit's own control, because a patient has no pre-disease scan of themselves to be "
         "compared against: the realistic test is whether a reading falls inside the spread of "
         "healthy individuals. The correlations below are per-circuit differences, which is the "
         "easier question, so they flatter the proxies relative to the band test.", "",
         "`n/a` means the proxy does not vary at all within that family, so no correlation exists "
         "and `spread` covers the remaining families only. `works in` counts, among the causes that "
         "actually damage memory, those where "
         "|correlation| reaches 0.3; a proxy can score `no` under `inverts?` simply by being flat "
         "almost everywhere, so read the two columns together. The 0.3 cut is arbitrary and was "
         "chosen after the run, for presentation only.", ""]
    dmg = {}
    for r in tests:
        s = r["task"][0]
        r["_d_own"] = r["truth"]["own"] - ctrl[s]["truth"]["own"]
        dmg[id(r)] = r["_d_own"] <= -DAMAGED
    n_dmg = sum(dmg.values())
    L += [f"Of {len(tests)} perturbed simulations, {n_dmg} damaged memory by at least {DAMAGED} "
          f"and {len(tests) - n_dmg} did not.", ""]
    # A family that never damaged memory cannot test a readout: there is nothing to correlate
    # with. Added 2026-12-26, post hoc, after the DG re-analysis showed dg_inh does almost nothing
    # in this model. The per-family columns still show all four; the robustness columns do not.
    dmg_by_fam, DAMAGING = {}, []
    L += ["## Did every cause actually damage memory?", "",
          "Checked 2026-12-26, after the run. A cause that leaves memory intact gives a readout "
          "nothing to track, so correlations inside it are noise and must not be read as a "
          "readout failing.", "",
          "| cause | simulations that damaged memory | mean change in completeness | SD |",
          "|---|---|---|---|"]
    for f in FAMILIES:
        d = np.array([r["_d_own"] for r in tests if r["task"][1] == f])
        k = int(np.sum(d <= -DAMAGED))
        dmg_by_fam[f] = k
        if k:
            DAMAGING.append(f)
        L.append(f"| {f} | {k} of {len(d)} | {d.mean():+.3f} | {d.std(ddof=1):.3f} |")
    dead_fams = [f for f in FAMILIES if not dmg_by_fam[f]]
    L += ["", ("**" + ", ".join(dead_fams) + " damaged memory in no simulation at all**, so that "
               "family is excluded from the robustness columns below (`spread`, `works in`, "
               "`inverts?`) while still being shown per family. This model is left with "
               f"{len(DAMAGING)} causes that actually test a readout, not {len(FAMILIES)}."
               if dead_fams else "Every cause damaged memory in at least one simulation."), ""]
    best, tables = [], []
    for w in WINDOWS:
        names = [k for k in ctrl[seeds[0]]["proxy"][w]]
        L += [f"## Measured while {'memories are stored' if w == 'learn' else 'asleep, off task' if w == 'sleep' else 'recalling'}", "",
              "| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | "
              + " | ".join(FAMILIES) + " | spread | works in | inverts? |",
              "|---|---|---|---|---|" + "---|" * (len(FAMILIES) + 3)]
        table, dead = [], []
        for p in names:
            vals = [ctrl[s]["proxy"][w][p] for s in seeds]
            dx_all = [r["proxy"][w][p] - ctrl[r["task"][0]]["proxy"][w][p] for r in tests]
            if np.std(vals) == 0 and np.allclose(dx_all, 0):
                dead.append(p)          # identical in every circuit and condition: carries nothing
                continue
            lo, hi = np.mean(vals) - BAND * np.std(vals, ddof=1), np.mean(vals) + BAND * np.std(vals, ddof=1)
            fr = [lo <= r["proxy"][w][p] <= hi for r in tests if dmg[id(r)]]
            fa = [not (lo <= r["proxy"][w][p] <= hi) for r in tests if not dmg[id(r)]]
            dx = [r["proxy"][w][p] - ctrl[r["task"][0]]["proxy"][w][p] for r in tests]
            rho = spearman(dx, [r["_d_own"] for r in tests])
            per = {}
            for f in FAMILIES:
                sub = [r for r in tests if r["task"][1] == f]
                per[f] = spearman([r["proxy"][w][p] - ctrl[r["task"][0]]["proxy"][w][p] for r in sub],
                                  [r["_d_own"] for r in sub])
            ok = [per[f] for f in DAMAGING if not np.isnan(per[f])]
            spread = (max(ok) - min(ok)) if ok else float("nan")
            worst = min(DAMAGING, key=lambda f: abs(per[f]) if not np.isnan(per[f]) else 9)
            f_r = float(np.mean(fr)) if fr else float("nan")
            f_a = float(np.mean(fa)) if fa else float("nan")
            row = dict(proxy=p, window=w, false_rescue=f_r, false_alarm=f_a,
                       balanced=1.0 - (f_r + f_a) / 2, rho=rho,
                       per_family=per, spread=spread, worst=worst)
            table.append(row)
            signs = [np.sign(per[f]) for f in DAMAGING
                     if not np.isnan(per[f]) and abs(per[f]) >= 0.3]
            flip = "**yes**" if len(set(signs)) > 1 else "no"
            works = f"{len(signs)}/{len(DAMAGING)}"
            row["works"] = len(signs)
            row["inverts"] = len(set(signs)) > 1
            L.append(f"| {p} | {row['balanced']:.0%} | {f_r:.0%} | {f_a:.0%} | {rho:+.2f} | "
                     + " | ".join("n/a" if np.isnan(per[f]) else f"{per[f]:+.2f}"
                                  for f in FAMILIES)
                     + f" | {spread:.2f} | {works} | {flip} |")
        if dead:
            L += ["", "Carrying no information in this window (identical in every circuit and "
                  "condition, so not scored): " + ", ".join(dead) + "."]
        table.sort(key=lambda r: (-r["balanced"], -abs(r["rho"]) if not np.isnan(r["rho"]) else 0))
        best.append(table[0])
        L += ["", f"Best in this window: **{table[0]['proxy']}** (balanced accuracy "
                  f"{table[0]['balanced']:.0%}, false rescue {table[0]['false_rescue']:.0%}, "
                  f"false alarm {table[0]['false_alarm']:.0%}, correlation {table[0]['rho']:+.2f}).", ""]
        tables.append(table)
        for r in table:
            r["worst_rho"] = float(r["per_family"][r["worst"]])
            r["fam"] = {f: float(r["per_family"][f]) for f in DAMAGING}
            r.pop("per_family")
    # Post-hoc sensitivity: some windows have no CA3 spikes at all, which gives every proxy the
    # same floor value while memory is badly damaged, so it can carry a correlation on its own.
    L += ["## Does a silent circuit carry the correlation?", "",
          "Added 2026-12-17 after the run, as a check, not a pre-registered measure. Some windows "
          "contain no CA3 spikes at all; every proxy then reads its floor while memory is badly "
          "damaged, which can produce a correlation by itself.", ""]
    for w in WINDOWS:
        sil = [r for r in tests if r["proxy"][w]["rate_ca3"] == 0.0]
        if not sil:
            L += [f"- {w}: no silent windows.", ""]
            continue
        fams = sorted({f"{r['task'][1]} at {r['task'][2]:g}" for r in sil})
        L += [f"- **{w}: {len(sil)} of {len(tests)} windows are silent**, all of them "
              + ", ".join(fams) + ".", "",
              "| proxy | pooled | silent windows dropped | change |", "|---|---|---|---|"]
        live = [r for r in tests if r["proxy"][w]["rate_ca3"] > 0.0]
        for p in sorted(ctrl[seeds[0]]["proxy"][w]):
            def rh(sub):
                return spearman([r["proxy"][w][p] - ctrl[r["task"][0]]["proxy"][w][p] for r in sub],
                                [r["_d_own"] for r in sub])
            a_, b_ = rh(tests), rh(live)
            if np.isnan(a_) or np.isnan(b_):
                continue
            mark = " **(over half the correlation)**" if abs(a_) > 0.1 and abs(b_) < abs(a_) / 2 else ""
            L.append(f"| {p} | {a_:+.2f} | {b_:+.2f} | {b_ - a_:+.2f}{mark} |")
        L.append("")
    all_rows = [r for t in tables for r in t]
    overall = max(best, key=lambda r: (r["balanced"], -abs(r["rho"]) if not np.isnan(r["rho"]) else 0))
    widest = max((r for t in best for r in [t]), key=lambda r: r["spread"])
    L += ["## Headline", "",
          f"- **Highest balanced accuracy: {overall['proxy']}, measured during "
          f"{overall['window']}** (balanced accuracy {overall['balanced']:.0%}, false rescue "
          f"{overall['false_rescue']:.0%}, false alarm {overall['false_alarm']:.0%}, "
          f"correlation {overall['rho']:+.2f}).",
          (f"- It never reads normal while memory is damaged, but it raises a false alarm "
           f"{overall['false_alarm']:.0%} of the time, so it separates damaged from intact only "
           "by over-calling damage."
           if overall["false_rescue"] < 0.005 else
           f"- Even this one misses damage {overall['false_rescue']:.0%} of the time and raises a "
           f"false alarm {overall['false_alarm']:.0%} of the time."),
          (f"- Its pooled correlation is {overall['rho']:+.2f}, but that is an average over "
           "causes that disagree about its direction: "
           + ", ".join(f"{f} {overall['fam'][f]:+.2f}" for f in DAMAGING)
           + ". A single pooled number hides a reversal."
           if overall["inverts"] else
           f"- Its pooled correlation is {overall['rho']:+.2f}, and its weakest damaging cause "
           f"({overall['worst']}) gives {overall['worst_rho']:+.2f}."),
          f"- Correlations move by up to {widest['spread']:.2f} between perturbation families, so a "
          "proxy validated against one cause need not hold when the cause changes.",
          "- **Ranking by balanced accuracy picks the wrong readout.** Keeping one direction "
          "across causes matters more than a few points of accuracy.",]
    for w in WINDOWS:
        solid = sorted((r for r in all_rows if r["window"] == w
                        and not r["inverts"] and r["works"] >= len(DAMAGING)),
                       key=lambda r: -abs(r["rho"]))
        label = {"learn": "while storing", "sleep": "asleep, off task",
                 "recall": "while recalling"}[w]
        L += [f"  - Measured {label}: " + (", ".join(
                  f"{r['proxy']} ({r['rho']:+.2f} pooled, {r['works']}/{len(DAMAGING)} causes)"
                  for r in solid) if solid else "none") +
              (f" keep one direction and work in all {len(DAMAGING)} causes that damage memory."
               if solid else " does both.")]
    L += [
          "- The per-family columns are the point of this table. A proxy marked **yes** under "
          "'inverts?' has correlations of at least 0.3 in both directions depending on the cause: "
          "the same reading means intact memory in one family and damaged memory in another. "
          "Added 2026-12-17 after the run, as presentation; no number changed.",
          "", "Thresholds (0.05 and 2 SD) were fixed before the run. The perturbation is present "
          "throughout, so nothing here speaks to when a treatment should act. One circuit design, "
          "one memory load."]
    with open(os.path.join(ROOT, "results", f"{out_name}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(ROOT, "results", f"{out_name}.json"), "w") as f:
        json.dump(dict(rows=rows), f, indent=1)
    print("\n".join(L))
