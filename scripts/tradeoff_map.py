"""
Intervention trade-off map (spec change log 2026-12-04): memory change against CA3 activity for
every intervention tested with the rested protocol, from saved results only (no new simulations).

Sources: results/rested_progress.jsonl (scopolamine, ketamine; commit b9d2ac9) and
results/inhibition_progress.jsonl (weak DG or CA3 inhibition; commit 0bb3b6c). Older experiments
are left out: their recall started 0.15 s after learning (the leftover-activity confound).

Each point = one intervention, phase and level, over 12 circuits (paired, mean and SE).
  memory   the pre-registered measure for that phase, in recall completeness vs the control copy:
           drug while learning      change in the gain from learning list 2 (rested Q1)
           drug only at recall      change in list-1 completeness (rested Q3)
           weak inhibition          change in the gain from learning (inhibition Q2 learning only,
                                    Q3 recall only, Q1 both)
  activity CA3 firing in the phase the intervention was present, as a multiple of the control
           (learning-only: while learning; recall-only and both: at recall)
This is a summary view of results already scored by their own rules; it adds no new verdicts.
Classes use those experiments' cut-offs: beyond 2 SE = changed; < 0.5x QUIET, > 2x HIGH.

    python scripts/tradeoff_map.py   -> results/tradeoff.json, results/tradeoff.md,
                                     docs/tradeoff_map.html (page: scripts/tradeoff_page.html)
"""
import json
import os
import statistics as st

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "results")
LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
QUIET, HIGH = 0.5, 2.0


def load(name):
    R, commits = {}, set()
    for line in open(os.path.join(RES, name), encoding="utf-8"):
        if line.strip():
            d = json.loads(line)
            s, g, x, on = d["task"]
            R[(s, g, x, bool(on))] = d["r"]
            commits.add(d["commit"])
    assert len(commits) == 1, commits
    return R, commits.pop()


def m(a):
    a = list(a)
    return st.mean(a), st.stdev(a) / len(a) ** 0.5


def classify(mem, act):
    """A point is one strength of one intervention, so "worse" and "positive estimate" describe a
    single measurement clearing 2 SE - not the experiment's verdict, which needed the effect at 3 of
    5 strengths. The positive point here belongs to weak DG inhibition while learning, an experiment
    whose pre-registered verdict was no clear effect; calling that point "better" invited exactly the
    reading this project exists to argue against."""
    d = ("worse" if mem[0] < -2 * mem[1]
         else "positive estimate at this strength" if mem[0] > 2 * mem[1]
         else "no clear change")
    a = "QUIET" if act < QUIET else "HIGH" if act > HIGH else "normal range"
    if d == "no clear change":
        return "no clear change" + ("" if a == "normal range" else f" ({a})")
    if a == "QUIET":
        return f"{d}, circuit quiet (shutdown)"
    if a == "HIGH":
        return f"{d}, circuit over-active"
    return f"{d}, activity in normal range"


def point(intervention, phase, level, mem, act, act_where):
    return dict(intervention=intervention, phase=phase, level=level, mem=mem[0], se=mem[1],
                activity=act, activity_where=act_where, cls=classify(mem, act))


def drugs():
    R, commit = load("rested_progress.jsonl")
    S = sorted({k[0] for k in R})
    lv = [k[2] for k in R if k[1] == "placebo"][0]
    T = lambda s, g, x, on, f, t="none": R[(s, g, x, on)]["tests"][t][f]  # noqa: E731
    pg = {s: T(s, "placebo", lv, True, "own2") - T(s, "placebo", lv, False, "own2") for s in S}
    pts = []
    for g in ("scopolamine", "ketamine"):
        for x in LEVELS:
            mem = m((T(s, g, x, True, "own2") - T(s, g, x, False, "own2")) - pg[s] for s in S)
            act = st.mean(R[(s, g, x, True)]["learn_hz"] for s in S) / st.mean(R[(s, "placebo", lv, True)]["learn_hz"] for s in S)
            pts.append(point(g, "learning", x, mem, act, "while learning"))
            t = f"{g}@{x}"
            mem = m(T(s, "placebo", lv, True, "own1", t) - T(s, "placebo", lv, True, "own1") for s in S)
            act = st.mean(T(s, "placebo", lv, True, "hz", t) for s in S) / st.mean(T(s, "placebo", lv, True, "hz") for s in S)
            pts.append(point(g, "recall", x, mem, act, "at recall"))
    return pts, commit, len(S)


def inhibition():
    R, commit = load("inhibition_progress.jsonl")
    S = sorted({k[0] for k in R})
    T = lambda s, g, x, on, f, t="none": R[(s, g, x, on)]["tests"][t][f]  # noqa: E731
    N = lambda s, on, f, t="none": T(s, "normal", 0.0, on, f, t)  # noqa: E731
    g0 = {s: N(s, True, "own") - N(s, False, "own") for s in S}
    ca3 = lambda vals: st.mean(vals) / st.mean(N(s, True, "ca3_hz") for s in S)  # noqa: E731
    pts = []
    for site in ("dg", "ca3"):
        name = f"weak {site.upper()} inhibition"
        for x in LEVELS:
            mem = m((T(s, site, x, True, "own") - T(s, site, x, False, "own")) - g0[s] for s in S)
            act = st.mean(R[(s, site, x, True)]["learn_ca3_hz"] for s in S) / st.mean(R[(s, "normal", 0.0, True)]["learn_ca3_hz"] for s in S)
            pts.append(point(name, "learning", x, mem, act, "while learning"))
            t = f"{site}@{x}"
            mem = m((N(s, True, "own", t) - N(s, False, "own", t)) - g0[s] for s in S)
            pts.append(point(name, "recall", x, mem, ca3(N(s, True, "ca3_hz", t) for s in S), "at recall"))
            mem = m((T(s, site, x, True, "own", "same") - T(s, site, x, False, "own", "same")) - g0[s] for s in S)
            pts.append(point(name, "both", x, mem, ca3(T(s, site, x, True, "ca3_hz", "same") for s in S), "at recall"))
    return pts, commit, len(S)


def main():
    a, ca, na = drugs()
    b, cb, nb = inhibition()
    pts = a + b
    out = dict(sources={"rested_progress.jsonl": ca, "inhibition_progress.jsonl": cb}, circuits=[na, nb],
               cutoffs=dict(quiet=QUIET, high=HIGH), points=pts)
    with open(os.path.join(RES, "tradeoff.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    t = ["# Intervention trade-off map: memory against CA3 activity", "",
         f"Sources: rested_progress.jsonl (commit {ca}), inhibition_progress.jsonl (commit {cb}); 12 circuits each. "
         "A summary of results already scored by their own rules; no new verdicts. Memory = change in recall "
         "completeness vs control (mean ± SE), with the learning-off copy subtracted; activity = CA3 firing "
         "relative to the matched control.", "",
         "**How to read each column.** *No clear change* means the point's own mean did not clear twice its "
         "standard error across the 12 circuits; it is a statement about one measurement, not about the "
         "experiment, whose pre-registered rule needed the effect at 3 of 5 strengths. The activity band is "
         f"defined operationally as {QUIET} to {HIGH}× the matched control's CA3 rate - a model-relative "
         "classification for this comparison, not a clinical reference range. Each point carries one activity "
         "value, and the phase it was measured in is printed beside it: *while learning* for learning-only "
         "conditions, *at recall* for recall-only conditions and for conditions applied in **both** phases, "
         "where the recall window is the one in which recall is scored. No value is averaged or maximised "
         "across phases.", "",
         "| intervention | phase | level | memory change | CA3 activity | class |", "|---|---|---|---|---|---|"]
    for p in pts:
        t.append(f"| {p['intervention']} | {p['phase']} | {p['level']} | {p['mem']:+.3f} ± {p['se']:.3f} | "
                 f"{p['activity']:.2f}× ({p['activity_where']}) | {p['cls']} |")
    counts = {}
    for p in pts:
        counts[p["cls"]] = counts.get(p["cls"], 0) + 1
    t += ["", "## How many points fall in each class", "", "| class | points |", "|---|---|"]
    t += [f"| {k} | {v} |" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])]
    with open(os.path.join(RES, "tradeoff.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(t) + "\n")
    page = open(os.path.join(ROOT, "scripts", "tradeoff_page.html"), encoding="utf-8").read()
    assert page.count("/*DATA*/null") == 1
    with open(os.path.join(ROOT, "docs", "tradeoff_map.html"), "w", encoding="utf-8") as f:
        small = dict(out, points=[{k: round(v, 4) if isinstance(v, float) else v for k, v in p.items()}
                                  for p in pts])       # rounded for the page only; tradeoff.json keeps full values
        f.write(page.replace("/*DATA*/null", json.dumps(small, separators=(",", ":")).replace("</", "<\\/")))
    print("\n".join(t[-len(counts) - 4:]))


if __name__ == "__main__":
    main()
