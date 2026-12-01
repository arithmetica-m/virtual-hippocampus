"""Training seed 21: what differs between two copies just before recall, when list 2 changed no
connections and the drug has been removed? Compares every stored state variable. A diagnostic, not a result
(spec change log 2026-12-01).

    python scripts/brain_carryover.py [extra rest before recall, ms]
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from ame.brain.cells import Receptors
from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to
from ame.brain.drugs import receptors

KW = json.load(open(os.path.join(ROOT, "results", "frozen_setting.json")))["kw"]
EXTRA_REST = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0


def snapshot(h):
    out = {}
    for name, o in [("cells", h.cells), ("ec", h.ec)] + list(h.S.items()):
        for var, val in o.get_states(units=False, read_only_variables=False).items():
            if isinstance(val, np.ndarray) and val.dtype.kind == "f":
                out[f"{name}.{var}"] = np.array(val, float)
    return out


def build(doses):
    L = Layout(**KW)
    h = Hippocampus(L, seed=21)
    rng = np.random.default_rng(21)
    A = make_patterns(3, L.n_ec, 20, rng)
    B = [similar_to(p, L.n_ec, 0.5, rng) for p in A]
    cue = rng.choice(A[0], 10, replace=False)
    for p in A:
        h.learn(p)
    h.apply(receptors(doses))
    h.can_learn = False
    for p in B:
        h.learn(p)
    h.apply(Receptors())
    if EXTRA_REST:
        h.rest(EXTRA_REST)
    snap = snapshot(h)
    t = float(h.net.t)
    out = h.recall(cue)
    return snap, out, t


a, ra, ta = build({})
b, rb, tb = build({"scopolamine": 0.9})
print(f"extra rest before recall: {EXTRA_REST:.0f} ms; model time {ta:.2f} s / {tb:.2f} s")
print("recall response identical:", bool((ra == rb).all()), f"| total spikes {ra.sum():.0f} vs {rb.sum():.0f}")
rows = []
for k in a:
    if a[k].shape != b[k].shape:
        rows.append((k, "SHAPE"))
        continue
    d = np.abs(a[k] - b[k])
    if d.max() > 0:
        scale = max(np.abs(a[k]).mean(), np.abs(b[k]).mean(), 1e-30)
        rows.append((k, f"{(d > 0).mean():6.1%} of values differ; mean |difference| / mean size = {d.mean() / scale:.3g}"))
print("state variables that differ (time stamps such as lastspike/t_last are expected to):")
for k, v in rows:
    print(f"  {k:24s} {v}")
print("connection weights identical:", all((a[k] == b[k]).all() for k in a if k.endswith("w_plastic")))
