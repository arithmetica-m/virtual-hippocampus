"""
Cortex calibration (week 3; spec change log 2026-11-23). No drugs. Training seeds only.

Goal: a cortex that cannot recall well on its own right after learning, but can after a sleep
with replay. The hippocampus setting (results/brain_calibration_sleep.json) is fixed; only
cortical strengths and the sleep up-state are searched. Hippocampal learning is gated by
acetylcholine (ach_ltp = 1), so sleep replays without re-encoding.

Score per circuit (cortex read-out, hippocampus disconnected, half cues):
    2 x (best-match rate after sleep - before sleep)
  - 2 x max(0, before-sleep rate - 0.3)             (cortex must not already know it)
  - 2 x max(0, CA3 rate before - CA3 rate after)     (sleep must not damage the hippocampus)
  - 1 x max(0, connected-cortex rate before - after)

Stage 1: seeds 21-23. Stage 2: best 6 on seeds 24-29. Writes results/brain_calibration_cortex.json.

    python scripts/brain_calibrate_cortex.py [n_trials]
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
SLEEP_MS = 10000.0
FIXED = dict(n_ctx=400, ach_ltp=1.0)
RANGES = dict(g_spont_ctx=(1.0, 2.0), g_idx=(3.0, 12.0), g_ec_ctx=(5.0, 8.0), eta_ctx=(1.0, 30.0),
              k_post_ctx=(1.0, 3.0), g_ctx_rec=(4.0, 25.0), w0_ctx=(0.02, 0.2), g_inh_ctx=(10.0, 30.0))
LOG = ("eta_ctx", "g_ctx_rec", "w0_ctx")          # searched on a log scale
# Round 2 (spec change log 2026-11-24): the one pre-registered fallback idea, cortical NMDA
# plateaus. Adds nmda_ctx to the search; lower g_ec_ctx ceiling because round-1 stage-2 cortex
# already knew ~half the memories before sleep.
ROUND = sys.argv[2] if len(sys.argv) > 2 else "1"
OUT = "" if ROUND == "1" else "_r" + ROUND
if ROUND == "2":
    RANGES = dict(RANGES, nmda_ctx=(0.3, 1.5), g_ec_ctx=(5.0, 6.5))


def hippocampus():
    with open(os.path.join(ROOT, "results", "brain_calibration_sleep.json")) as f:
        return json.load(f)[0]["kw"]


def measure(kw, seed):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    P = make_patterns(10, L.n_ec, 20, rng)
    codes = [h.learn(p) for p in P]
    cx = [c["ctx"] for c in codes]
    ch = [c["ca3"] for c in codes]
    cues = [rng.choice(p, 10, replace=False) for p in P]

    def test():
        out = {}
        for name in ("with", "alone"):
            h.disconnect_hippocampus(name == "alone")
            hx = hh = 0
            for k, cue in enumerate(cues):
                h.recall(cue)
                hx += int(np.argmax([corr(h.last["ctx"], c) for c in cx]) == k)
                hh += int(np.argmax([corr(h.last["ca3"], c) for c in ch]) == k)
            out[name] = (hx / 10, hh / 10)
        h.disconnect_hippocampus(False)
        return out

    before = test()
    h.sleep(SLEEP_MS, plastic=True)
    after = test()
    return dict(alone_before=before["alone"][0], alone_after=after["alone"][0],
                with_before=before["with"][0], with_after=after["with"][0],
                ca3_before=before["with"][1], ca3_after=after["with"][1])


def job(args):
    return measure(*args)


def score(r):
    return (2 * (r["alone_after"] - r["alone_before"]) - 2 * max(0.0, r["alone_before"] - 0.3)
            - 2 * max(0.0, r["ca3_before"] - r["ca3_after"]) - max(0.0, r["with_before"] - r["with_after"]))


def evaluate(pool, trials, seeds):
    res = pool.map(job, [(kw, s) for kw in trials for s in seeds])
    n, out = len(seeds), []
    for t, kw in enumerate(trials):
        r = res[t * n:(t + 1) * n]
        m = {k: float(np.mean([x[k] for x in r])) for k in r[0]}
        out.append(dict(kw=kw, score=float(np.mean([score(x) for x in r])), **m))
    return sorted(out, key=lambda x: -x["score"])


def show(x):
    print(f"{x['score']:+.2f} | cortex alone {x['alone_before']:.2f} -> {x['alone_after']:.2f}"
          f" | cortex connected {x['with_before']:.2f} -> {x['with_after']:.2f}"
          f" | CA3 {x['ca3_before']:.2f} -> {x['ca3_after']:.2f} | "
          + " ".join(f"{k} {x['kw'][k]:.3g}" for k in RANGES), flush=True)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    rng = np.random.default_rng(7)
    base = dict(hippocampus(), **FIXED)
    trials = []
    for _ in range(n):
        kw = dict(base)
        for k, (a, b) in RANGES.items():
            kw[k] = float(np.exp(rng.uniform(np.log(a), np.log(b))) if k in LOG else rng.uniform(a, b))
        trials.append(kw)
    with Pool(12) as pool:
        s1 = evaluate(pool, trials, STAGE1_SEEDS)
        print("STAGE 1 (seeds 21-23), best 6:", flush=True)
        for x in s1[:6]:
            show(x)
        with open(os.path.join(ROOT, "results", f"brain_calibration_cortex{OUT}_stage1.json"), "w") as f:
            json.dump(s1, f, indent=1)
        s2 = evaluate(pool, [x["kw"] for x in s1[:6]], STAGE2_SEEDS)
    print("STAGE 2 (seeds 24-29), re-scored:", flush=True)
    for x in s2:
        show(x)
    keep = [dict(x, kw={k: x["kw"][k] for k in list(RANGES) + list(FIXED)}) for x in s2]
    with open(os.path.join(ROOT, "results", f"brain_calibration_cortex{OUT}.json"), "w") as f:
        json.dump(keep, f, indent=1)


if __name__ == "__main__":
    main()
