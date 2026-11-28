"""
Drug layer (spec section 6; change log 2026-11-26). A drug is only a change to the receptor
scale factors in `Receptors`; the circuit itself is frozen (git tag freeze-v1).

Each drug is described by its target and the kind of action, from its known pharmacology
(data/drugs.json, with sources). The strength is not chosen: every drug runs across the same
sweep of LEVELS, the share of the target that is engaged (receptor occupancy for receptor
drugs, enzyme inhibition for cholinesterase inhibitors), from light to near-complete. A test
passes only if the predicted pattern holds at most levels (spec 7.4).

Mapping rules, written once for all drugs:
  antagonist           (blocks a receptor)        scale  x (1 - level)
  release inhibitor    (less transmitter release) AMPA and NMDA  x (1 - level)
  positive modulator   (strengthens a receptor)   scale  x (1 + level)      [up to ~2x]
  enzyme inhibitor     (slows acetylcholine       ach_gain = 1 / (1 - level)
                        breakdown)                 (steady state: level = production / clearance,
                                                    and clearance falls by the inhibited share)
"""
from __future__ import annotations

import json
import os
from dataclasses import replace

from ame.brain.cells import Receptors

LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
DATA = os.path.join(os.path.dirname(__file__), "..", "..", "data", "drugs.json")

# receptor target -> Receptors field
FIELD = {"muscarinic": "muscarinic", "nmda": "nmda", "gaba_a": "gaba_a", "ampa": "ampa",
         "acetylcholinesterase": "ach_gain",
         "glutamate_release": ("ampa", "nmda")}   # less release lowers both (levetiracetam, AD2)


def load(path: str = DATA) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["drugs"]


def effect(action: str, level: float) -> float:
    """Multiplier on the target's Receptors field for one action at one level."""
    if not 0.0 <= level < 1.0:
        raise ValueError("level must be in [0, 1)")
    if action in ("antagonist", "release_inhibitor"):
        return 1.0 - level
    if action == "positive_modulator":
        return 1.0 + level
    if action == "enzyme_inhibitor":
        return 1.0 / (1.0 - level)
    raise ValueError(f"unknown action {action!r}")


def receptors(doses: dict[str, float], drugs: dict | None = None, base: Receptors | None = None) -> Receptors:
    """Receptor state for one or more drugs given together, e.g. {"scopolamine": 0.5}.
    Effects on the same field multiply. Level 0 = drug absent (placebo)."""
    drugs = drugs or load()
    r = base or Receptors()
    for name, level in doses.items():
        if level == 0:
            continue
        for t in drugs[name]["targets"]:
            fs = FIELD[t["target"]]
            for f in (fs,) if isinstance(fs, str) else fs:
                r = replace(r, **{f: getattr(r, f) * effect(t["action"], level)})
    return r
