"""
Calibration of memory behaviour (no drugs; spec 7.1, change log 2026-11-05).

A random search over synaptic strengths, scored on the C1 recall test using TRAINING seeds only
(21, 22). The final C1/C2 result is reported separately on fresh seeds by brain_week2.py.

Score = best-match rate + 2 x (recall gain over the no-learning control), with a penalty when
recall activity is runaway (> 30% of CA3 above 10 Hz, seizure-like) or silent (< 2%).
Writes results/brain_calibration_memory.json (best first).

    python scripts/brain_calibrate_memory.py [n_trials]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

TRAIN_SEEDS = (21, 22)
FIXED = dict(learn_ms=1000.0)
RANGES = dict(g_rec=(3, 20), g_inh_ca3=(5, 40), p_mossy_i=(0.01, 0.3), g_mossy_i=(0.5, 5),
              g_dg_ca3=(10, 60), g_ec_ca3=(0.5, 4), f_mossy=(0.3, 2.0), ach_recall=(0.05, 0.6),
              p_rec=(0.05, 0.25), theta_depth=(0.05, 1.0))
CHOICES = dict(n_ca3=(400, 800))          # round 2 (change log 2026-11-05): size and theta searched too


def base():
    with open(os.path.join(ROOT, "results", "brain_calibration.json")) as f:
        return json.load(f)[0]["kw"]


def c1_once(kw, seed, learning):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    h.can_learn = learning
    rng = np.random.default_rng(seed)
    P = make_patterns(10, L.n_ec, 20, rng)
    codes = [h.learn(p)["ca3"] for p in P]
    own, hit, act = [], 0, []
    for i, p in enumerate(P):
        out = h.recall(rng.choice(p, 10, replace=False))
        cs = [corr(out, c) for c in codes]
        own.append(cs[i])
        hit += int(np.argmax(cs) == i)
        act.append(np.mean(out / (L.test_ms / 1000) > 10))
    return float(np.mean(own)), hit / 10, float(np.mean(act))


def job(args):
    kw, seed, learning = args
    return c1_once(kw, seed, learning)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 36
    rng = np.random.default_rng(1)
    b = {**base(), **FIXED}
    trials = []
    for _ in range(n):
        kw = dict(b)
        for k, (lo, hi) in RANGES.items():
            kw[k] = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        for k, opts in CHOICES.items():
            kw[k] = int(rng.choice(opts))
        kw["n_ca3_inh"] = kw["n_ca3"] // 400 * 60
        trials.append(kw)
    jobs = [(kw, s, l) for kw in trials for s in TRAIN_SEEDS for l in (True, False)]
    with Pool(12) as pool:
        res = pool.map(job, jobs)
    out = []
    for t, kw in enumerate(trials):
        r = res[t * 4:(t + 1) * 4]                       # seed A on/off, seed B on/off
        on, off = [r[0], r[2]], [r[1], r[3]]
        hit = np.mean([x[1] for x in on])
        gain = np.mean([a[0] - c[0] for a, c in zip(on, off)])
        act = np.mean([x[2] for x in on])
        pen = 2.0 * max(0.0, act - 0.30) + 2.0 * max(0.0, 0.02 - act) * 10
        out.append(dict(kw=kw, hit=float(hit), gain=float(gain), active=float(act),
                        score=float(hit + 2 * gain - pen)))
    out.sort(key=lambda x: -x["score"])
    for x in out[:6]:
        print(round(x["score"], 2), "hit", round(x["hit"], 2), "gain", round(x["gain"], 2),
              "active", round(x["active"], 2), {k: round(x["kw"][k], 2) for k in list(RANGES) + list(CHOICES)})
    tag = sys.argv[2] if len(sys.argv) > 2 else ""
    with open(os.path.join(ROOT, "results", f"brain_calibration_memory{tag}.json"), "w") as f:
        json.dump(out[:10], f, indent=1)


if __name__ == "__main__":
    main()
