"""
Inhibition sweep on the frozen circuit: how does inhibition onto DG or CA3 (changed separately)
relate to activity and memory? Every condition is run with learning on and off, because only the
difference between the two shows learning (spec change log 2026-11-30).

Memory set per circuit: 6 distinct memories + 3 pairs sharing 50% of their input (12 in all),
learned in a shuffled order, each tested with a half-cue. The same seed gives the same wiring,
memories, cues and order in every condition, so conditions are paired by circuit.

    python scripts/brain_inhibition.py --check     timing and sanity check, training seeds only

The counted run is added only after its levels, seeds and rules are in the spec change log.
Every finished simulation is saved at once, so an interrupted run continues where it stopped.
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

N_DISTINCT, N_PAIRS, OVERLAP = 6, 3, 0.5
CHECK_SEEDS = (21, 22)


def run(args):
    """One circuit: inhibition scale onto DG and CA3, learning on or off; learn 12, test 12."""
    seed, dg, ca3, learning = args
    t_start = time.time()
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to
    from ame.brain.measure import Inhibition, input_only, learn, recall, score
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    h.can_learn = learning
    Inhibition(h).set(dg=dg, ca3=ca3)
    rng = np.random.default_rng(seed)
    distinct = make_patterns(N_DISTINCT, L.n_ec, 20, rng)
    base = make_patterns(N_PAIRS, L.n_ec, 20, rng)
    pats = distinct + base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in base]
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    n = len(pats)
    codes, act_l, act_r, scores = [None] * n, [], [], []
    for k in rng.permutation(n):
        codes[k], a = learn(h, pats[k])
        act_l.append(a)
    for k, cue in enumerate(cues):
        out, a = recall(h, cue)
        act_r.append(a)
        scores.append(dict(score(out, codes, k), input_only=input_only(cue, pats, k)))
    r = {}
    for name, part in (("distinct", scores[:N_DISTINCT]), ("similar", scores[N_DISTINCT:])):
        for f in ("right", "own", "margin", "input_only"):
            r[f"{name}_{f}"] = float(np.mean([s[f] for s in part]))
    for phase, acts in (("learn", act_l), ("recall", act_r)):
        for area in ("dg", "ca3"):
            for f in ("hz", "active"):
                r[f"{phase}_{area}_{f}"] = float(np.mean([a[area][f] for a in acts]))
    r["minutes"] = (time.time() - t_start) / 60
    return r


def job(task):
    return task, run(task)


def simulate(tasks, path):
    """Run the tasks that are not saved in `path` yet. Returns {task: result}."""
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue                     # a line cut off by a crash: that job reruns
                done[tuple(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} already done, {len(todo)} to run", flush=True)
    if todo:
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")                      # never join onto a cut-off last line
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo), 1):
                out.write(json.dumps(dict(task=task, r=r)) + "\n")
                out.flush()
                done[task] = r
                if n % 12 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)} done", flush=True)
    return {t: done[t] for t in tasks}


def check():
    """12 jobs at once (the real run's load) on training seeds. Not a result."""
    settings = [(1.0, 1.0), (0.5, 1.0), (1.5, 1.0), (1.0, 0.5), (1.0, 1.5)]
    tasks = [(CHECK_SEEDS[0], dg, ca3, on) for dg, ca3 in settings for on in (True, False)]
    tasks += [(CHECK_SEEDS[1], 1.0, 1.0, on) for on in (True, False)]
    t0 = time.time()
    R = simulate(tasks, os.path.join(ROOT, "results", "inhibition_check.jsonl"))
    print(f"wall time {(time.time() - t0) / 60:.1f} min; per job "
          f"{min(r['minutes'] for r in R.values()):.1f}-{max(r['minutes'] for r in R.values()):.1f} min")
    print("seed   dg  ca3 learn | distinct right/own | similar right/own | input only | "
          "learn DG/CA3 Hz | recall DG/CA3 Hz")
    for (seed, dg, ca3, on), r in R.items():
        print(f"{seed:4d} {dg:4.1f} {ca3:4.1f} {'on ' if on else 'off':>5} | "
              f"{r['distinct_right']:.2f} / {r['distinct_own']:.2f} | {r['similar_right']:.2f} / {r['similar_own']:.2f} | "
              f"{r['distinct_input_only']:.2f} {r['similar_input_only']:.2f} | "
              f"{r['learn_dg_hz']:.2f} / {r['learn_ca3_hz']:.2f} | {r['recall_dg_hz']:.2f} / {r['recall_ca3_hz']:.2f}")


if __name__ == "__main__":
    if sys.argv[1:] != ["--check"]:
        sys.exit("Only --check exists: the counted run needs its rules in the spec first.")
    check()
