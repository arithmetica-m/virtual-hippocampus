"""
Step C: early Alzheimer's disease in the frozen hippocampus (AD1, AD2). Protocols and pass rules:
spec change log 2026-11-28, written before any disease run. Seeds 81-92, run once.
Writes results/disease_fixed.md (+ _raw.json; results/disease.md is the original run with the
repeated-recall bug, spec change log 2026-11-30, kept as the record); every finished simulation is saved at once to
results/disease_fixed_progress.jsonl, so an interrupted run restarts where it stopped.

Memory set per circuit: 10 distinct memories + 5 pairs of similar memories (50% shared EC input),
learned in a shuffled order; each tested with a half-cue; best match among all 20.

    python scripts/brain_disease.py [seed ...]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from ame.brain.drugs import LEVELS  # noqa: E402

SEEDS = [int(a) for a in sys.argv[1:]] or list(range(81, 93))
OVERLAP = 0.5
AD2_INH = 0.5                      # AD2 circuit: middle of the AD1b sweep (pre-registered)
LEV_LEVELS = LEVELS[:3]            # only the scored low levels are run (change log 2026-11-28, to save time)
PROGRESS = os.path.join(ROOT, "results", "disease_fixed_progress.jsonl")


def frozen():
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        return json.load(f)["kw"]


def run(args):
    """One circuit: disease (ec_loss, inh_loss), optional levetiracetam level, learn 20, test 20."""
    seed, ec_loss, inh_loss, lev = args
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to, corr
    from ame.brain.disease import apply_disease
    from ame.brain.drugs import receptors
    L = Layout(**frozen())
    h = Hippocampus(L, seed=seed)
    apply_disease(h, ec_loss, inh_loss, seed=seed)
    if lev > 0:
        h.apply(receptors({"levetiracetam": lev}))
    rng = np.random.default_rng(seed)
    distinct = make_patterns(10, L.n_ec, 20, rng)
    base = make_patterns(5, L.n_ec, 20, rng)
    pats = distinct + base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in base]   # 0-9 distinct, 10-19 pairs
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    order = rng.permutation(20)
    codes, dg_act, ca3_act = [None] * 20, [], []
    for k in order:
        c = h.learn(pats[k])
        codes[k] = c["ca3"]
        dg_act.append((c["dg"] > 10).mean()); ca3_act.append((c["ca3"] > 10).mean())
    hit = np.zeros(20)
    for k, cue in enumerate(cues):
        out = h.recall(cue)                    # one recall per cue, compared with every code
        hit[k] = float(np.argmax([corr(out, c) for c in codes]) == k)
    return dict(distinct=hit[:10].mean(), similar=hit[10:].mean(),
                dg_active=float(np.mean(dg_act)), ca3_active=float(np.mean(ca3_act)))


def job(task):
    key, seed, args = task
    return key, seed, {k: float(v) for k, v in run(args).items()}


def tasks():
    t = [("healthy@0.0", s, (s, 0.0, 0.0, 0.0)) for s in SEEDS]
    for x in LEVELS:
        t += [(f"ec_loss@{x}", s, (s, x, 0.0, 0.0)) for s in SEEDS]
        t += [(f"inh_loss@{x}", s, (s, 0.0, x, 0.0)) for s in SEEDS]
        if x in LEV_LEVELS:
            t += [(f"lev_disease@{x}", s, (s, 0.0, AD2_INH, x)) for s in SEEDS]
            t += [(f"lev_healthy@{x}", s, (s, 0.0, 0.0, x)) for s in SEEDS]
    return t


def main():
    T = tasks()
    done = {}
    if os.path.exists(PROGRESS):
        with open(PROGRESS, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    d = json.loads(line)
                    done[(d["key"], d["seed"])] = d["r"]
    todo = [t for t in T if (t[0], t[1]) not in done]
    print(f"{len(T)} simulations, {len(done)} already done, {len(todo)} to run", flush=True)
    if todo:
        with Pool(12) as pool, open(PROGRESS, "a", encoding="utf-8") as out:
            for n, (key, seed, r) in enumerate(pool.imap_unordered(job, todo), 1):
                out.write(json.dumps(dict(key=key, seed=seed, r=r)) + "\n")
                out.flush()
                done[(key, seed)] = r
                if n % 12 == 0:
                    print(f"  {n}/{len(todo)} done", flush=True)
    R = {}
    for key, seed, _ in T:                      # fixed seed order, so conditions pair up
        R.setdefault(key, []).append(done[(key, seed)])
    with open(os.path.join(ROOT, "results", "disease_fixed_raw.json"), "w") as f:
        json.dump(dict(seeds=SEEDS, levels=LEVELS, lev_levels=LEV_LEVELS, ad2_inh=AD2_INH, results=R), f, indent=1)
    report(R)


def diff(a, b, key):
    d = np.array([x[key] - y[key] for x, y in zip(a, b)])
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def mean(rows, key):
    return float(np.mean([r[key] for r in rows]))


def report(R):
    H = R["healthy@0.0"]
    lines = ["# Early Alzheimer's disease in the frozen hippocampus (AD1, AD2)", "",
             f"Seeds {SEEDS}; levels {list(LEVELS)}. Differences are paired by circuit, mean ± standard "
             "error; a difference counts if it is larger than 2 standard errors. Pre-registered in the "
             "spec change log 2026-11-28.", "",
             f"Healthy: distinct memories {mean(H, 'distinct'):.2f}, similar memories {mean(H, 'similar'):.2f} "
             f"(share of half-cues finding the right memory); DG cells active {mean(H, 'dg_active'):.3f}, "
             f"CA3 {mean(H, 'ca3_active'):.3f}.", ""]
    verdicts = {}
    for test, dial, what in (("AD1a", "ec_loss", "EC cell loss"), ("AD1b", "inh_loss", "loss of inhibition in DG/CA3")):
        lines += [f"## {test}: {what}", "",
                  "| level | similar memories | distinct memories | DG active | CA3 active |", "|---|---|---|---|---|"]
        spec = imp_s = 0
        for x in LEVELS:
            D = R[f"{dial}@{x}"]
            ms, ss = diff(D, H, "similar")
            md, sd = diff(D, H, "distinct")
            a, b = ms < -2 * ss, md < -2 * sd
            imp_s += a; spec += (a and not b)
            lines.append(f"| {x} | {ms:+.2f} ± {ss:.2f}{' impaired' if a else ''} | {md:+.2f} ± {sd:.2f}"
                         f"{' impaired' if b else ''} | {mean(D, 'dg_active'):.3f} | {mean(D, 'ca3_active'):.3f} |")
        v = "pass" if spec >= 2 else ("partial" if imp_s >= 2 else "fail")
        verdicts[test] = v
        lines += ["", f"**{test} {v.upper()}**: similar memories impaired with distinct ones not, at {spec}/5 "
                      f"levels (needs ≥ 2); similar impaired at {imp_s}/5.", ""]

    P = R[f"inh_loss@{AD2_INH}"]
    ms0, ss0 = diff(P, H, "similar")
    lines += [f"## AD2: levetiracetam on the overactive circuit (inhibition loss {AD2_INH})", "",
              f"Disease vs healthy, similar memories: {ms0:+.2f} ± {ss0:.2f}.", "",
              "| level | diseased: similar | diseased: distinct | healthy: similar | healthy: distinct | DG active (diseased) |",
              "|---|---|---|---|---|---|"]
    better = 0
    for x in LEV_LEVELS:
        D, Hd = R[f"lev_disease@{x}"], R[f"lev_healthy@{x}"]
        m, s = diff(D, P, "similar")
        m2, s2 = diff(D, P, "distinct")
        h1, hs1 = diff(Hd, H, "similar")
        h2, hs2 = diff(Hd, H, "distinct")
        ok = m > 2 * s
        better += ok
        lines.append(f"| {x} | {m:+.2f} ± {s:.2f}{' better' if ok else ''} | {m2:+.2f} ± {s2:.2f} | "
                     f"{h1:+.2f} ± {hs1:.2f} | {h2:+.2f} ± {hs2:.2f} | {mean(D, 'dg_active'):.3f} |")
    if not ms0 < -2 * ss0:
        v = "not testable"
    else:
        v = "pass" if better >= 2 else ("partial" if better == 1 else "fail")
    verdicts["AD2"] = v
    lines += ["", f"**AD2 {v.upper()}**: similar memories better than untreated disease at {better}/3 of the lowest "
                  "levels (needs ≥ 2). Healthy-circuit columns are reported, not scored; levels 0.7–0.9 were not run.", "",
              "## Summary", "", "| test | result |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in verdicts.items()]
    lines += ["", "Note: the hyperactivity in AD1b/AD2 is put in by weakening inhibition, so higher DG/CA3 "
                  "activity there is a check of the mechanism, not a result."]
    out = "\n".join(lines)
    with open(os.path.join(ROOT, "results", "disease_fixed.md"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out.encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
