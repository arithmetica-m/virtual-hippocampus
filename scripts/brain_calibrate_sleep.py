"""
Recalibration for recall AND sleep replay (no drugs; spec change log 2026-11-13).

Stage 1: a random search over synaptic strengths and learning speeds, scored on training seeds
         21-23.
Stage 2: the best 6 settings are re-scored on six OTHER training seeds (24-29); the stage-2
         winner is kept. This guards against fitting the search seeds (the round-2 mistake).

Score per circuit:
    best-match rate of cued recall                      (0..1)
  + 2 x recall gain over the no-learning control        (gain capped at 0.3)
  + 2 x replay selectivity: in each sleep burst, the share of the winning memory's cells that
        fire minus the share of the runner-up's         (0..1)
  + 0.5 x share of the 10 memories that win at least one burst
  - penalty for runaway recall activity (> 30% of CA3 above 10 Hz)

Writes results/brain_calibration_sleep.json (stage-2 order, best first).

    python scripts/brain_calibrate_sleep.py [n_trials]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

STAGE1_SEEDS = (21, 22, 23)
STAGE2_SEEDS = (24, 25, 26, 27, 28, 29)
SLEEP_MS = 3000.0
FIXED = dict(learn_ms=1000.0, fixed_in=True, spont_hz=1000.0)
RANGES = dict(g_dg_ca3=(8, 40), g_inh_ca3=(10, 80), g_to_inh_ca3=(3, 15), p_mossy_i=(0.01, 0.3),
              g_mossy_i=(0.5, 5), g_ec_ca3=(0.3, 4), g_rec=(3, 20), w0_rec=(0.02, 0.2),
              eta_rec=(2, 20), eta_ec=(2, 20), ach_recall=(0.1, 0.6), g_spont=(1.3, 3.0),
              f_mossy=(0.3, 2.0))
CHOICES = dict(n_ca3=(400, 800))
CENTRE = dict(k_post=0.8, g_rec=18.17, eta_rec=20.0, eta_ec=20.0, b_ahp=0.03)


def base():
    with open(os.path.join(ROOT, "results", "brain_calibration.json")) as f:     # DG settings (week 2)
        return json.load(f)[0]["kw"]


def measure(kw, seed, learning, sleep=True):
    """One circuit: learn 10 memories, cue each with half, then sleep. Returns raw measures."""
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    h.can_learn = learning
    rng = np.random.default_rng(seed)
    P = make_patterns(10, L.n_ec, 20, rng)
    codes = [h.learn(p)["ca3"] for p in P]
    hz = np.array(codes) / (L.learn_ms / 1000)
    own, hit, act = [], 0, []
    for k, p in enumerate(P):
        out = h.recall(rng.choice(p, 10, replace=False))
        cs = [corr(out, c) for c in codes]
        own.append(cs[k])
        hit += int(np.argmax(cs) == k)
        act.append(np.mean(out / (L.test_ms / 1000) > 10))
    res = dict(own=float(np.mean(own)), hit=hit / 10, active=float(np.mean(act)),
               sparsity=float((hz > 10).mean()), bursts=0, sel=0.0, distinct=0, top=0.0, other=0.0)
    if not (sleep and learning):
        return res
    core = [np.flatnonzero(c > 10) for c in hz]
    if min(len(c) for c in core) < 3:
        return res
    h.rest(500)
    t, i = h.sleep(SLEEP_MS)
    keep = t > 300
    t, i = t[keep], i[keep]
    counts = np.histogram(t, bins=np.arange(300, SLEEP_MS + 1, 10))[0]
    top, second, other, which = [], [], [], []
    for b in np.flatnonzero(counts > max(15, 0.03 * L.n_ca3)):
        a = 300 + 10 * b
        cells = np.unique(i[(t >= a) & (t < a + 10)])
        frac = np.array([np.isin(c, cells).mean() for c in core])
        o = np.sort(frac)[::-1]
        top.append(o[0]); second.append(o[1]); other.append(np.median(frac)); which.append(int(frac.argmax()))
    if top:
        res.update(bursts=len(top), sel=float(np.mean(np.array(top) - np.array(second))),
                   distinct=len(set(which)), top=float(np.mean(top)), other=float(np.mean(other)))
    return res


def job(args):
    return measure(*args)


def score(on, off):
    gain = min(on["own"] - off["own"], 0.3)
    replay = (2 * on["sel"] + 0.5 * on["distinct"] / 10) if on["bursts"] >= 5 else 0.0
    return on["hit"] + 2 * gain + replay - 2.0 * max(0.0, on["active"] - 0.30)


def evaluate(pool, trials, seeds):
    jobs = [(kw, s, l) for kw in trials for s in seeds for l in (True, False)]
    res = pool.map(job, jobs)
    out, n = [], 2 * len(seeds)
    for t, kw in enumerate(trials):
        r = res[t * n:(t + 1) * n]
        on, off = r[0::2], r[1::2]
        m = lambda key: float(np.mean([x[key] for x in on]))          # noqa: E731
        out.append(dict(kw=kw, score=float(np.mean([score(a, b) for a, b in zip(on, off)])),
                        hit=m("hit"), gain=float(np.mean([a["own"] - b["own"] for a, b in zip(on, off)])),
                        sparsity=m("sparsity"), bursts=m("bursts"), sel=m("sel"), distinct=m("distinct"),
                        top=m("top"), other=m("other"), active=m("active")))
    return out


def show(x):
    print(f"{x['score']:.2f} | recall: hit {x['hit']:.2f} gain {x['gain']:+.2f} | codes use {x['sparsity']:.3f}"
          f" | sleep: {x['bursts']:.0f} bursts, winner {x['top']:.2f} vs typical other {x['other']:.2f},"
          f" selectivity {x['sel']:+.2f}, distinct {x['distinct']:.1f}/10 | n_ca3 {x['kw']['n_ca3']}", flush=True)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    rng = np.random.default_rng(4)
    # Round 2 (change log 2026-11-13): refine around the setting found by the first search plus
    # burst-dependent learning and the slow fatigue current. Each trial multiplies every searched
    # strength by a random factor (log-normal, sd 0.3); trial 0 is the centre itself.
    with open(os.path.join(ROOT, "results", "brain_calibration_sleep_round1.json")) as f:
        centre = json.load(f)[0]["kw"]
    centre.update(CENTRE)
    keys = list(RANGES) + ["k_post", "b_ahp"]
    trials = [dict(centre)]
    for _ in range(n - 1):
        kw = dict(centre)
        for k in keys:
            kw[k] = float(centre[k] * np.exp(rng.normal(0, 0.3)))
        kw["p_mossy_i"] = min(kw["p_mossy_i"], 0.5)
        kw["ach_recall"] = min(kw["ach_recall"], 0.9)
        trials.append(kw)
    with Pool(12) as pool:
        s1 = sorted(evaluate(pool, trials, STAGE1_SEEDS), key=lambda x: -x["score"])
        print("STAGE 1 (seeds 21-23), best 6:", flush=True)
        for x in s1[:6]:
            show(x)
        with open(os.path.join(ROOT, "results", "brain_calibration_sleep_stage1.json"), "w") as f:
            json.dump(s1, f, indent=1)
        s2 = sorted(evaluate(pool, [x["kw"] for x in s1[:6]], STAGE2_SEEDS), key=lambda x: -x["score"])
    print("STAGE 2 (seeds 24-29), re-scored:", flush=True)
    for x in s2:
        show(x)
    with open(os.path.join(ROOT, "results", "brain_calibration_sleep.json"), "w") as f:
        json.dump(s2, f, indent=1)


if __name__ == "__main__":
    main()
