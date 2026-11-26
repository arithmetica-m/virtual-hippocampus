"""
Week 2 calibration tests C1 and C2 (spec 7.1), no drugs. Writes results/brain_week2.md.

C1  store and recall: 10 experiences are each shown once in learning mode, then each is cued with
    half of its input cells in recall mode. Recall is the correlation between the CA3 activity
    during the cue and the CA3 code stored during learning.
    Pass: the right memory is the best match for >= 80% of cues, AND recall is at least 0.15
    higher than in the same circuit with learning switched off (the control).
C2  pattern separation: 5 pairs of experiences that share 80% of their input cells.
    Pass: DG codes are less similar than the inputs were (by >= 0.1), AND CA3 codes are less
    similar with DG than with DG bypassed. "DG bypassed" = mossy fibres off and replaced by
    mossy-like input straight from EC (same inputs per CA3 cell, same facilitation), strength
    chosen to match CA3 activity with DG (spec change log 2026-11-24; the 2026-11-05 version,
    raising EC -> CA3, left CA3 silent).
Settings come from the memory calibration (training seeds 21-22); these tests use FRESH seeds
41-44 (round 2; round 1 used 31-34), run in parallel; results are averaged with their spread.

    python scripts/brain_week2.py
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

# Freeze run (2026-11-26): fresh seeds 51-56 and the frozen setting. Earlier rounds used 31-34
# and 41-44 with results/brain_calibration_memory*.json.
SEEDS = [int(a) for a in sys.argv[1:]] or [51, 52, 53, 54, 55, 56]
N_MEM, K_ACTIVE = 10, 20


def layout_kw():
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        return json.load(f)["kw"]


def c1(args):
    seed, learning = args
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    L = Layout(**layout_kw())
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    P = make_patterns(N_MEM, L.n_ec, K_ACTIVE, rng)
    h.can_learn = learning
    codes = [h.learn(p)["ca3"] for p in P]
    own, hits = [], 0
    for i, p in enumerate(P):
        cue = rng.choice(p, K_ACTIVE // 2, replace=False)
        out = h.recall(cue)
        cs = [corr(out, c) for c in codes]
        own.append(cs[i])
        hits += int(np.argmax(cs) == i)
    return dict(seed=seed, learning=learning, own=float(np.mean(own)), hit=hits / N_MEM)


def _pairs_run(kw, seed):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed + 100)
    ec_c, dg_c, ca3_c, act = [], [], [], []
    for p in make_patterns(5, L.n_ec, K_ACTIVE, rng):
        q = similar_to(p, L.n_ec, 0.8, rng)
        a, b = h.learn(p), h.learn(q)
        va, vb = np.zeros(L.n_ec), np.zeros(L.n_ec)
        va[p], vb[q] = 1, 1
        ec_c.append(corr(va, vb))
        dg_c.append(corr(a["dg"], b["dg"]))
        ca3_c.append(corr(a["ca3"], b["ca3"]))
        act += [np.mean(a["ca3"] / (L.learn_ms / 1000) > 10), np.mean(b["ca3"] / (L.learn_ms / 1000) > 10)]
    return dict(ec=float(np.mean(ec_c)), dg=float(np.mean(dg_c)), ca3=float(np.mean(ca3_c)),
                active=float(np.mean(act)))


def c2(seed):
    """With DG; then DG bypassed: mossy-like input straight from EC (spec change log 2026-11-24),
    strength x0.25..x2 of the mossy strength, the one closest to the DG circuit's CA3 activity kept."""
    kw = layout_kw()
    on = _pairs_run({**kw, "use_dg": True}, seed)
    best = None
    for f in (0.25, 0.5, 1, 2):
        off = _pairs_run({**kw, "use_dg": False, "dg_bypass": f}, seed)
        off["ec_boost"] = f
        if best is None or abs(off["active"] - on["active"]) < abs(best["active"] - on["active"]):
            best = off
    return dict(seed=seed, on=on, off=best)


def ms_(xs):
    xs = np.asarray(xs, float)
    return f"{xs.mean():.2f} ± {xs.std(ddof=1) / np.sqrt(len(xs)):.2f}"


def main():
    with Pool(12) as pool:
        r1 = pool.map(c1, [(s, l) for s in SEEDS for l in (True, False)])
        r2 = pool.map(c2, SEEDS)
    with open(os.path.join(ROOT, "results", "brain_week2_raw.json"), "w") as f:      # keep raw numbers first
        json.dump(dict(c1=r1, c2=r2), f, indent=1)
    tr = [r for r in r1 if r["learning"]]
    ct = [r for r in r1 if not r["learning"]]
    hit = np.mean([r["hit"] for r in tr])
    gain = np.mean([a["own"] - b["own"] for a, b in zip(tr, ct)])
    c1_ok = hit >= 0.8 and gain >= 0.15
    on = [r["on"] for r in r2]
    off = [r["off"] for r in r2]
    sep = np.mean([r["ec"] - r["dg"] for r in on])
    ca3_gain = np.mean([b["ca3"] - a["ca3"] for a, b in zip(on, off)])
    c2_ok = sep >= 0.1 and ca3_gain > 0
    lines = [
        "# Virtual brain, week 2: the hippocampus stores and recalls (calibration, no drugs)\n",
        f"Produced by scripts/brain_week2.py; seeds {SEEDS}; ± is the standard error.\n",
        "## C1 store and recall from half a cue\n",
        "| | recall (correlation with the stored code) | right memory is best match |",
        "|---|---|---|",
        f"| learning on | {ms_([r['own'] for r in tr])} | {ms_([r['hit'] for r in tr])} |",
        f"| learning off (control) | {ms_([r['own'] for r in ct])} | {ms_([r['hit'] for r in ct])} |",
        f"\n**C1 {'PASS' if c1_ok else 'FAIL'}**: best-match rate {hit:.2f} (needs ≥ 0.80), "
        f"gain over control {gain:+.2f} (needs ≥ +0.15).\n",
        "## C2 pattern separation (pairs sharing 80% of input cells)\n",
        "| | input similarity | DG similarity | CA3 similarity |", "|---|---|---|---|",
        f"| with DG | {ms_([r['ec'] for r in on])} | {ms_([r['dg'] for r in on])} | {ms_([r['ca3'] for r in on])} |",
        f"| DG bypassed (EC→CA3 mossy-like ×{[r['ec_boost'] for r in off]}) | {ms_([r['ec'] for r in off])} | – | {ms_([r['ca3'] for r in off])} |",
        f"\nCA3 activity (share of cells > 10 Hz): with DG {ms_([r['active'] for r in on])}, DG removed {ms_([r['active'] for r in off])}.",
        f"\n**C2 {'PASS' if c2_ok else 'FAIL'}**: DG makes inputs less similar by {sep:+.2f} (needs ≥ 0.10); "
        f"CA3 similarity is {ca3_gain:+.2f} lower with DG than without (needs > 0).\n",
    ]
    text = "\n".join(lines)
    print(text.encode("ascii", "replace").decode())
    with open(os.path.join(ROOT, "results", "brain_week2.md"), "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
