"""
Step B: healthy-volunteer drug tests D1-D6 on the FROZEN circuit (results/frozen_setting.json,
git tag freeze-v1). Protocols and pass rules: spec change log 2026-11-26, written before any
drug was run. Seeds 61-72. Writes results/drugs_healthy_fixed.md
(+ _raw.json). results/drugs_healthy.md is the original run with the repeated-recall bug
(spec change log 2026-11-30), kept as the record.

List design (D1-D4), as in the human studies: list 1 is learned drug-free, then the drug is
given, list 2 is learned, and both lists are tested with the drug still on. List 2 memories
each share 50% of their input with a list-1 memory (A-B / A-C interference, as in C3), so
learning list 2 interferes with list 1. Read-out: share of half-cues whose best match among
all 20 memories is the right one (as in C1/C3); recall completeness is reported too.

D6 (Gais & Born 2004): learn list 1 drug-free; then a 10 s gap either asleep or awake, with the
cholinesterase inhibitor or placebo during the gap only; then test drug-free. Without a cortex
the read-out is hippocampal replay during sleep (pre-registered proxy, "partial" at most).

    python scripts/brain_drugs.py [seed ...]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from ame.brain.drugs import LEVELS  # noqa: E402

SEEDS = [int(a) for a in sys.argv[1:]] or list(range(61, 73))
OVERLAP = 0.5
GAP_MS = 10000.0
LIST_DRUGS = {          # condition name -> doses at sweep level x
    "scopolamine": lambda x: {"scopolamine": x},
    "lorazepam": lambda x: {"lorazepam": x},
    "ketamine": lambda x: {"ketamine": x},
    "scopolamine+donepezil": lambda x: {"scopolamine": x, "donepezil": x},
}


def frozen():
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        return json.load(f)["kw"]


def lists_run(args):
    """D1-D4: list 1 drug-free, drug on, list 2, test both with the drug on."""
    seed, doses = args
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to, corr
    from ame.brain.drugs import receptors
    L = Layout(**frozen())
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    A = make_patterns(10, L.n_ec, 20, rng)
    B = [similar_to(p, L.n_ec, OVERLAP, rng) for p in A]
    cues = [rng.choice(p, 10, replace=False) for p in A + B]
    codes = [h.learn(p)["ca3"] for p in A]
    h.apply(receptors(doses))
    codes += [h.learn(p)["ca3"] for p in B]
    hit, own = np.zeros(20), np.zeros(20)
    for k, cue in enumerate(cues):
        out = h.recall(cue)                    # one recall per cue, compared with every code
        cs = [corr(out, c) for c in codes]
        hit[k], own[k] = float(np.argmax(cs) == k), cs[k]
    return dict(list1=hit[:10].mean(), list2=hit[10:].mean(),
                own1=own[:10].mean(), own2=own[10:].mean())


def replay(h, t, i, codes, L):
    """Replay measures from one sleep (same definition as scripts/brain_calibrate_sleep.py)."""
    hz = np.array(codes) / (L.learn_ms / 1000)
    core = [np.flatnonzero(c > 10) for c in hz]
    if min(len(c) for c in core) < 3:
        return 0, 0.0
    keep = t > 300
    t, i = t[keep], i[keep]
    counts = np.histogram(t, bins=np.arange(300, GAP_MS + 1, 10))[0]
    sel = []
    for b in np.flatnonzero(counts > max(15, 0.03 * L.n_ca3)):
        a = 300 + 10 * b
        cells = np.unique(i[(t >= a) & (t < a + 10)])
        o = np.sort([np.isin(c, cells).mean() for c in core])[::-1]
        sel.append(o[0] - o[1])
    return len(sel), float(np.sum(sel))       # bursts, replay strength = summed selectivity


def gap_run(args):
    """D6: learn drug-free, gap (sleep or awake) with drug or placebo, test drug-free."""
    seed, state, level = args
    from ame.brain.cells import Receptors
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    from ame.brain.drugs import receptors
    L = Layout(**frozen())
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    A = make_patterns(10, L.n_ec, 20, rng)
    cues = [rng.choice(p, 10, replace=False) for p in A]
    codes = [h.learn(p)["ca3"] for p in A]
    h.rest(500)
    h.apply(receptors({"physostigmine": level}))
    bursts, strength = 0, 0.0
    if state == "sleep":
        t, i = h.sleep(GAP_MS, plastic=True)
        bursts, strength = replay(h, t, i, codes, L)
    else:
        h.awake_gap(GAP_MS, plastic=True)
    h.apply(Receptors())                       # drug gone by the morning test
    hit, own = [], []
    for k, cue in enumerate(cues):
        out = h.recall(cue)                    # one recall per cue, compared with every code
        cs = [corr(out, c) for c in codes]
        hit.append(float(np.argmax(cs) == k)); own.append(cs[k])
    return dict(bursts=bursts, replay=strength, recall=float(np.mean(hit)), own=float(np.mean(own)))


def diff(drug, placebo, key):
    """Paired drug - placebo difference across seeds: mean and standard error."""
    d = np.array([a[key] - b[key] for a, b in zip(drug, placebo)])
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


PROGRESS = os.path.join(ROOT, "results", "drugs_healthy_fixed_progress.jsonl")


def job(task):
    """One simulation. task = (kind, key, seed, args); returns it with its result."""
    kind, key, seed, args = task
    r = gap_run(args) if kind == "gap" else lists_run(args)
    return kind, key, seed, {k: float(v) for k, v in r.items()}


def main():
    """Every finished simulation is appended to PROGRESS at once, so an interrupted run
    (battery, sleep, crash) restarts where it stopped: finished ones are skipped."""
    tasks = []
    for x in (0.0,) + LEVELS:                    # longest jobs (sleep) first
        for st in ("sleep", "awake"):
            tasks += [("gap", f"{st}@{x}", s, (s, st, x)) for s in SEEDS]
    tasks += [("lists", "placebo@0.0", s, (s, {})) for s in SEEDS]
    for name, f in LIST_DRUGS.items():
        for x in LEVELS:
            tasks += [("lists", f"{name}@{x}", s, (s, f(x))) for s in SEEDS]
    done = {}
    if os.path.exists(PROGRESS):
        with open(PROGRESS, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    d = json.loads(line)
                    done[(d["kind"], d["key"], d["seed"])] = d["r"]
    todo = [t for t in tasks if (t[0], t[1], t[2]) not in done]
    print(f"{len(tasks)} simulations, {len(done)} already done, {len(todo)} to run", flush=True)
    if todo:
        with Pool(12) as pool, open(PROGRESS, "a", encoding="utf-8") as out:
            for n, (kind, key, seed, r) in enumerate(pool.imap_unordered(job, todo), 1):
                out.write(json.dumps(dict(kind=kind, key=key, seed=seed, r=r)) + "\n")
                out.flush()
                done[(kind, key, seed)] = r
                if n % 12 == 0:
                    print(f"  {n}/{len(todo)} done", flush=True)
    L_, G = {}, {}
    for kind, key, seed, _ in tasks:              # fixed seed order, so drug and placebo pair up
        (G if kind == "gap" else L_).setdefault(key, []).append(done[(kind, key, seed)])
    with open(os.path.join(ROOT, "results", "drugs_healthy_fixed_raw.json"), "w") as f:
        json.dump(dict(seeds=SEEDS, levels=LEVELS, lists=L_, gap=G), f, indent=1)
    report(L_, G)


def report(L_, G):
    P = L_["placebo@0.0"]
    n = len(P)
    lines = ["# Drug tests in healthy volunteers (D1-D6), frozen circuit", "",
             f"Seeds {SEEDS}; sweep levels {list(LEVELS)} (share of the target engaged). "
             "Differences are drug minus placebo, paired by circuit, mean ± standard error. "
             "A difference counts if it is larger than 2 standard errors.", "",
             f"Placebo: list 1 {np.mean([r['list1'] for r in P]):.2f}, list 2 "
             f"{np.mean([r['list2'] for r in P]):.2f} (share of half-cues finding the right memory).", ""]

    def row(name, x, key, ref=P):
        m, se = diff(L_[f"{name}@{x}"], ref, key)
        return m, se

    verdicts = {}
    for name, test in (("scopolamine", "D1"), ("lorazepam", "D2"), ("ketamine", "D3")):
        lines += [f"## {test} {name}", "", "| level | list 2 (learned on drug) | list 1 (learned before) |",
                  "|---|---|---|"]
        hit2 = spare1 = better1 = 0
        for x in LEVELS:
            m2, s2 = row(name, x, "list2")
            m1, s1 = row(name, x, "list1")
            imp2, low1, up1 = m2 < -2 * s2, m1 < -2 * s1, m1 > 2 * s1
            hit2 += imp2; spare1 += (imp2 and not low1); better1 += (imp2 and up1)
            lines.append(f"| {x} | {m2:+.2f} ± {s2:.2f}{' impaired' if imp2 else ''} | "
                         f"{m1:+.2f} ± {s1:.2f}{' worse' if low1 else (' better' if up1 else '')} |")
        ok = spare1 >= 3
        part = hit2 >= 3            # direction right (list 2 impaired) but list 1 not spared
        v = "pass" if ok else ("partial" if part else "fail")
        verdicts[test] = v
        extra = f"; list 1 better than placebo at {better1}/5 (retrograde facilitation)" if test == "D2" else ""
        lines += ["", f"**{test} {v.upper()}**: list 2 impaired with list 1 spared at {spare1}/5 levels "
                      f"(needs ≥ 3){extra}.", ""]

    lines += ["## D4 donepezil reverses scopolamine", "",
              "| level | scopolamine alone, list 2 | + donepezil, list 2 | improvement |", "|---|---|---|---|"]
    rev = 0
    for x in LEVELS:
        a, _ = row("scopolamine", x, "list2")
        b, _ = row("scopolamine+donepezil", x, "list2")
        m, se = diff(L_[f"scopolamine+donepezil@{x}"], L_[f"scopolamine@{x}"], "list2")
        ok = m > 2 * se
        rev += ok
        lines.append(f"| {x} | {a:+.2f} | {b:+.2f} | {m:+.2f} ± {se:.2f}{' reversed' if ok else ''} |")
    verdicts["D4"] = "pass" if rev >= 3 else ("partial" if rev > 0 else "fail")
    lines += ["", f"**D4 {verdicts['D4'].upper()}**: donepezil improves list 2 over scopolamine alone at "
                  f"{rev}/5 levels (needs ≥ 3).", ""]

    lines += ["## D5 placebo", "", "The simulation is deterministic: the placebo condition gives exactly the "
              "drug-free numbers, so D5 checks only that the drug pipeline adds nothing by itself. The noise "
              "floor for all tests is the spread across the 12 circuits (the ± values).", "",
              "**D5 PASS** (by construction; not evidence).", ""]
    verdicts["D5"] = "pass (pipeline check)"

    S0, A0 = G["sleep@0.0"], G["awake@0.0"]
    lines += ["## D6 physostigmine during sleep (proxy: hippocampal replay)", "",
              f"Placebo sleep: {np.mean([r['bursts'] for r in S0]):.1f} replay bursts, replay strength "
              f"{np.mean([r['replay'] for r in S0]):.2f}; recall after sleep {np.mean([r['recall'] for r in S0]):.2f}, "
              f"after awake gap {np.mean([r['recall'] for r in A0]):.2f}.", "",
              "| level | replay strength in sleep | recall after sleep | recall after awake gap |", "|---|---|---|---|"]
    red = spared = 0
    for x in LEVELS:
        mr, sr = diff(G[f"sleep@{x}"], S0, "replay")
        ms, ss = diff(G[f"sleep@{x}"], S0, "recall")
        ma, sa = diff(G[f"awake@{x}"], A0, "recall")
        r_ok, a_low = mr < -2 * sr, ma < -2 * sa
        red += r_ok; spared += (r_ok and not a_low)
        lines.append(f"| {x} | {mr:+.2f} ± {sr:.2f}{' reduced' if r_ok else ''} | {ms:+.2f} ± {ss:.2f} | "
                     f"{ma:+.2f} ± {sa:.2f}{' worse' if a_low else ''} |")
    verdicts["D6"] = "partial" if spared >= 3 else "fail"
    lines += ["", f"**D6 {verdicts['D6'].upper()}** (proxy; at most partial): drug in sleep reduces replay with the "
                  f"awake drug harmless at {spared}/5 levels (needs ≥ 3).", "",
              "## Summary", "", "| test | result |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in verdicts.items()]
    lines += ["", "Honesty note (D1): acetylcholine gates hippocampal learning in this model (`ach_ltp`, "
              "Huerta & Lisman 1993; Hasselmo 1999), which gives scopolamine a direct route to weaker learning."]
    out = "\n".join(lines)
    with open(os.path.join(ROOT, "results", "drugs_healthy_fixed.md"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out.encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
