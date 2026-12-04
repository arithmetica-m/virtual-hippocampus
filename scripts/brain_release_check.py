"""
Levetiracetam stand-in (ame/brain/release.py): the checks that stopped it (spec change log
2026-12-04). A check on one training circuit, not a counted result. Kept so it can be rerun.

Training seed 21, CA3 inhibition at 30% (70% lost, the level chosen for the planned test), the
same 4 memories learned in every variant, same random input. For each variant and drug level it
reports the mean firing of DG and CA3 cells and of their interneurons while learning.

    python scripts/brain_release_check.py      -> results/release_check.txt
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

import brian2 as b2  # noqa: E402
from ame.brain.circuit import Hippocampus, Layout, make_patterns  # noqa: E402
from ame.brain.measure import Inhibition  # noqa: E402
from ame.brain.release import ReleaseDrug  # noqa: E402

with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
    L = Layout(**json.load(f)["kw"])
PATS = make_patterns(4, L.n_ec, 20, np.random.default_rng(21))
AREAS = ("dg", "ca3", "dg_i", "ca3_i")
VARIANTS = {"input synapses too": dict(inputs=True, inhibitory=False),
            "excitatory only, input fixed": dict(inputs=False, inhibitory=False),
            "inhibitory terminals too, input fixed": dict(inputs=False, inhibitory=True)}


def run(level, inputs, inhibitory):
    h = Hippocampus(L, seed=21)
    Inhibition(h).set(ca3=0.3)
    d = ReleaseDrug(h, inputs=inputs)
    if inhibitory:                                  # check only: not part of the layer
        s = h.S["inh"]
        d.paths.append((s, "cells", np.asarray(s.i), np.array(s.g_unit_)))
    b2.seed(5)
    d.set(level)
    hz = {a: [] for a in AREAS}
    for p in PATS:
        h.mode(h.L.ach_learn, plastic=True)
        t0, t1 = h._present(p, h.L.learn_ms)
        for a in AREAS:
            hz[a].append(h._counts(a, t0, t1).mean() / (h.L.learn_ms / 1000))
        h.mode(h.L.ach_learn, plastic=False)
        h.rest()
    return {a: float(np.mean(v)) for a, v in hz.items()}


def main():
    lines = ["# Levetiracetam stand-in: check on training seed 21 (CA3 inhibition 70% lost)", "",
             "Mean firing while learning 4 memories (Hz). Level 0 = no drug (identical in every variant).", "",
             "| variant | level | DG | CA3 | DG interneurons | CA3 interneurons |", "|---|---|---|---|---|---|"]
    for name, kw in VARIANTS.items():
        for lv in (0.0, 0.1, 0.3, 0.5):
            r = run(lv, **kw)
            lines.append(f"| {name} | {lv} | " + " | ".join(f"{r[a]:.2f}" for a in AREAS) + " |")
            print(lines[-1], flush=True)
    with open(os.path.join(ROOT, "results", "release_check.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
