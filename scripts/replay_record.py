"""
Record hippocampal replay from the FROZEN circuit for the cortical receiver (spec change log
2026-12-11). Per circuit: learn 10 distinct memories (as C1/D6), rest 0.5 s, sleep 60 s with
hippocampal learning off, and save each memory's EC pattern, its half cue, its CA3 code, and the
CA3 cells of every replay burst (the D6 burst definition). Nothing is scored here.

    python scripts/replay_record.py SEED [SEED ...]   -> results/replay_recordings/seed_<n>.json
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "results", "replay_recordings")
SLEEP_MS = 60000.0
BURST_MIN = 24          # > max(15, 0.03 x 800) CA3 spikes in a 10 ms bin (D6)
CORE_SPIKES = 10        # a memory's CA3 code: cells above 10 Hz during its 1 s of learning (D6)


def record(seed):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    P = make_patterns(10, L.n_ec, 20, rng)
    cues = [rng.choice(p, 10, replace=False) for p in P]
    codes = [h.learn(p)["ca3"] for p in P]
    h.rest(500)
    t, i = h.sleep(SLEEP_MS, plastic=False)
    keep = t > 300
    t, i = t[keep], i[keep]
    counts = np.histogram(t, bins=np.arange(300, SLEEP_MS + 1, 10))[0]
    bursts = []
    for b in np.flatnonzero(counts > BURST_MIN):
        a = 300 + 10 * b
        bursts.append(dict(t=float(a), cells=np.unique(i[(t >= a) & (t < a + 10)]).tolist()))
    out = dict(seed=seed, n_ec=L.n_ec, n_ca3=L.n_ca3, sleep_ms=SLEEP_MS,
               patterns=[p.tolist() for p in P], cues=[c.tolist() for c in cues],
               codes=[np.flatnonzero(c >= CORE_SPIKES).tolist() for c in codes],
               code_counts=[c.astype(int).tolist() for c in codes], bursts=bursts)
    with open(os.path.join(OUT, f"seed_{seed}.json"), "w") as f:
        json.dump(out, f)
    return seed, len(bursts)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    seeds = [int(a) for a in sys.argv[1:]]
    t0 = time.time()
    with Pool(min(12, len(seeds))) as pool:
        for seed, n in pool.imap_unordered(record, seeds):
            print(f"seed {seed}: {n} bursts ({(time.time() - t0) / 60:.1f} min)", flush=True)
