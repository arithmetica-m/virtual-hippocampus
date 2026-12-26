"""
Phase 1 of the architecture test (pre-registered in the spec change log, 2026-12-26): find, for
each deliberately different wiring design, the excitatory scale that makes it store memories as
well as the frozen design does.

Without this the test is worthless. A variant that simply stores memories badly would show a
different inhibition effect for a trivial reason, so each variant is first brought to a matched
healthy baseline, and only then frozen and perturbed.

Pre-registered and not changed here:
  - training circuits 21-23 only, never the counted circuits
  - only the global strength of the changed pathway is adjusted, nothing else
  - target: healthy completeness and healthy pair margin both within 0.05 of the frozen design
  - at most 8 attempts per variant; a variant that misses is reported unreachable and dropped

Resumable: every simulation is appended to results/architecture_tune.jsonl as it finishes, and
re-running skips what is already there. Stopping loses only the simulations in flight.

    python scripts/architecture_tune.py
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

SEEDS = (21, 22, 23)
# pattern layout and partner indexing, identical to scripts/brain_inhibition.py
N_DISTINCT, N_PAIRS, OVERLAP = 4, 4, 0.5
REST_MS = 15000.0
TOL = 0.05                       # how close a variant must sit to the frozen design
ROUND1 = (1.0, 1.6, 2.2, 3.0)    # multipliers tried first, 4 per variant = one full pool batch
ATTEMPTS = 8                     # pre-registered budget: two rounds of four

# Each variant changes exactly one wiring number, and tunes exactly one strength.
VARIANTS = {
    "mossy": dict(change=dict(p_dg_ca3=0.025), gain="g_dg_ca3",
                  why="mossy-fibre fan-out halved: each CA3 cell hears half as many DG cells"),
    "recur": dict(change=dict(p_rec=0.05), gain="g_rec",
                  why="CA3 recurrent density halved: half as many links for the loop to run on"),
}
CODE = ("ame/brain", "scripts/architecture_tune.py")


def partner(k):
    """Index of the similar memory paired with k, or None for a distinct memory."""
    if k < N_DISTINCT:
        return None
    return k + N_PAIRS if k < N_DISTINCT + N_PAIRS else k - N_PAIRS


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def frozen_kw():
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        return dict(json.load(f)["kw"])


def run(task):
    """One circuit, healthy, nothing perturbed. task = (variant, multiplier, seed)."""
    name, mult, seed = task
    t0 = time.time()
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr, make_patterns, similar_to
    from ame.brain.measure import learn, recall_quick, score

    kw = frozen_kw()
    if name != "frozen":
        v = VARIANTS[name]
        kw.update(v["change"])
        base = kw.get(v["gain"], getattr(Layout(), v["gain"]))
        kw[v["gain"]] = base * mult
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    distinct = make_patterns(N_DISTINCT, L.n_ec, 20, rng)
    pair_base = make_patterns(N_PAIRS, L.n_ec, 20, rng)
    pats = distinct + pair_base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in pair_base]
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    order = rng.permutation(len(pats))
    n = len(pats)

    def noise(step):
        b2.seed(2_000_000 + 1000 * seed + step)

    h.net.store("start")
    # codes: each memory in the untrained circuit, learning off, then undone - as everywhere here
    h.can_learn = False
    codes = []
    for k, p in enumerate(pats):
        h.net.restore("start")
        noise(100 + k)
        codes.append(learn(h, p)[0])

    h.net.restore("start")
    noise(0)
    h.can_learn = True
    for k in order:
        learn(h, pats[k])
    noise(1)
    h.rest(REST_MS)
    h.net.store("rested")

    h.can_learn = False
    owns, margins = [], []
    for k in range(n):
        h.net.restore("rested")
        noise(200 + k)
        out, _ = recall_quick(h, cues[k])
        s = score(out, codes, k)
        owns.append(s["own"])
        if partner(k) is not None:
            margins.append(s["own"] - corr(out, codes[partner(k)]))
    return dict(own=float(np.mean(owns)), pair_margin=float(np.mean(margins)),
                minutes=(time.time() - t0) / 60.0)


def job(task):
    return task, run(task)


def simulate(tasks, path, commit):
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if d["commit"] != commit:
                    sys.exit(f"{path} holds results from commit {d['commit']}, code is now "
                             f"{commit}. Finish or delete that run before changing the code.")
                done[tuple(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} done, {len(todo)} to run",
          flush=True)
    if todo:
        t0 = time.time()
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo, chunksize=1), 1):
                out.write(json.dumps(dict(task=list(task), commit=commit, r=r)) + "\n")
                out.flush()
                done[task] = r
                if n % 6 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    return {t: done[t] for t in tasks}


def mean(R, name, mult):
    return (float(np.mean([R[(name, mult, s)]["own"] for s in SEEDS])),
            float(np.mean([R[(name, mult, s)]["pair_margin"] for s in SEEDS])))


def main():
    if git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the model and this script before tuning; results are stamped with it.")
    commit = git("rev-parse", "--short", "HEAD")
    path = os.path.join(RESULTS, "architecture_tune.jsonl")

    # Round 1: the frozen reference, and four multipliers for each variant.
    tasks = [("frozen", 1.0, s) for s in SEEDS]
    tasks += [(n, m, s) for n in VARIANTS for m in ROUND1 for s in SEEDS]
    R = simulate(tasks, path, commit)
    ref_own, ref_margin = mean(R, "frozen", 1.0)
    print(f"\nfrozen design: completeness {ref_own:.3f}, pair margin {ref_margin:.3f}\n", flush=True)

    # Round 2: four more multipliers inside the bracket that straddles the frozen completeness.
    tried = {n: {m: mean(R, n, m) for m in ROUND1} for n in VARIANTS}
    tasks2 = []
    for n in VARIANTS:
        ms = sorted(tried[n])
        below = [m for m in ms if tried[n][m][0] <= ref_own]
        above = [m for m in ms if tried[n][m][0] > ref_own]
        lo = max(below) if below else ms[0]
        hi = min(above) if above else ms[-1]
        if lo == hi:                                   # no bracket: search outward instead
            lo, hi = (ms[-1], ms[-1] * 2.0) if not above else (ms[0] / 2.0, ms[0])
        step = (hi - lo) / 5.0
        for i in range(1, 5):
            tasks2 += [(n, round(lo + i * step, 4), s) for s in SEEDS]
    R2 = simulate(tasks + tasks2, path, commit)

    out, L = {}, ["# Matching each architecture to the frozen design", "",
                  f"Training circuits {SEEDS}, {ATTEMPTS} attempts per variant, only the one "
                  "strength adjusted. Target: healthy completeness and pair margin both within "
                  f"{TOL} of the frozen design.", "",
                  f"Frozen design: completeness **{ref_own:.3f}**, pair margin "
                  f"**{ref_margin:.3f}**.", ""]
    for n, v in VARIANTS.items():
        L += [f"## {n} - {v['why']}", "",
              f"| x {v['gain']} | completeness | pair margin | within {TOL} of frozen? |",
              "|---|---|---|---|"]
        cand = sorted({m for (nm, m, _) in R2 if nm == n})
        best, best_err = None, None
        for m in cand:
            o, g = mean(R2, n, m)
            ok = abs(o - ref_own) <= TOL and abs(g - ref_margin) <= TOL
            L.append(f"| {m:g} | {o:.3f} | {g:.3f} | {'**yes**' if ok else 'no'} |")
            err = abs(o - ref_own) + abs(g - ref_margin)
            if ok and (best_err is None or err < best_err):
                best, best_err = m, err
        if best is None:
            L += ["", f"**Unreachable.** No multiplier in {len(cand)} attempts brought this design "
                      "within the pre-registered tolerance, so it is dropped rather than tuned "
                      "further, as the pre-registration requires.", ""]
        else:
            o, g = mean(R2, n, best)
            kw = frozen_kw()
            kw.update(v["change"])
            from ame.brain.circuit import Layout
            kw[v["gain"]] = kw.get(v["gain"], getattr(Layout(), v["gain"])) * best
            out[n] = dict(kw=kw, multiplier=best, own=o, pair_margin=g, why=v["why"])
            L += ["", f"**Matched at x{best:g}**: completeness {o:.3f} against {ref_own:.3f}, "
                      f"pair margin {g:.3f} against {ref_margin:.3f}. Frozen here; the counted run "
                      "does not touch it again.", ""]
    out["frozen"] = dict(kw=frozen_kw(), multiplier=1.0, own=ref_own, pair_margin=ref_margin,
                         why="the design every result so far was produced on")
    with open(os.path.join(RESULTS, "architecture_tuned.json"), "w", encoding="utf-8") as f:
        json.dump(dict(commit=commit, seeds=list(SEEDS), tol=TOL, arch=out), f, indent=1)
    with open(os.path.join(RESULTS, "architecture_tune.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\n".join(L))
    print(f"\n{len(out) - 1} of {len(VARIANTS)} variants matched. Next: the counted run.")


if __name__ == "__main__":
    main()
