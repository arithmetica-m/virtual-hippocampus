"""
Calibration (no drugs; spec 7.1): find synaptic strengths that give realistic sparse activity.

Targets, from recordings in rodents:
  - DG: only a few percent of granule cells active for one place or experience
    (Chawla et al. 2005; Leutgeb et al. 2007): we aim for 2-8% of cells above 10 Hz.
  - CA3: sparse too, though less than DG (Guzowski et al. 2004; Leutgeb 2004): aim for 4-12%.
  - Interneurons fire much faster than principal cells (10-60 Hz).
A random search over the strengths runs in parallel; the best one is written to
results/brain_calibration.json. Nothing here involves a drug.

    python scripts/brain_calibrate_activity.py [n_trials]
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

RANGES = dict(g_ec_dg=(4, 14), g_inh_dg=(2, 30), g_ec_inh=(0.5, 6), g_to_inh=(1, 8),
              g_dg_ca3=(10, 60), g_inh_ca3=(2, 30), g_ec_ca3=(0.5, 3))


def measure(kw):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, b2
    from ame.brain.cells import ms
    L = Layout(**kw)
    h = Hippocampus(L, seed=1)
    mi, mc = b2.SpikeMonitor(h.dg_i), b2.SpikeMonitor(h.ca3_i)
    h.net.add(mi, mc)
    P = make_patterns(2, L.n_ec, 20, np.random.default_rng(1))
    c = [h.learn(p) for p in P]
    T = float(h.net.t / ms) / 1000
    dg = np.mean([np.mean(x["dg"] / 0.2 > 10) for x in c])
    ca3 = np.mean([np.mean(x["ca3"] / 0.2 > 10) for x in c])
    inh = (mi.num_spikes / L.n_dg_inh / T, mc.num_spikes / L.n_ca3_inh / T)
    # distance from the middle of each target band (log scale), inhibition must be active
    loss = abs(np.log((dg + 1e-3) / 0.05)) + abs(np.log((ca3 + 1e-3) / 0.08)) \
        + sum(max(0.0, np.log(10 / (x + 1e-3))) for x in inh)
    return dict(kw=kw, dg=float(dg), ca3=float(ca3), inh=[float(x) for x in inh], loss=float(loss))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    rng = np.random.default_rng(0)
    trials = [{k: float(np.exp(rng.uniform(np.log(a), np.log(b)))) for k, (a, b) in RANGES.items()}
              for _ in range(n)]
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        out = pool.map(measure, trials)
    out.sort(key=lambda r: r["loss"])
    for r in out[:5]:
        print(round(r["loss"], 2), "DG", round(r["dg"], 3), "CA3", round(r["ca3"], 3),
              "inh", [round(x, 1) for x in r["inh"]], {k: round(v, 2) for k, v in r["kw"].items()})
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "brain_calibration.json"), "w") as f:
        json.dump(out[:10], f, indent=1)


if __name__ == "__main__":
    main()
