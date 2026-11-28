"""
Disease layer (Step C; spec 5.4 and change log 2026-11-28). The circuit itself is frozen (git tag
freeze-v1): the disease is applied to a built circuit by removing or weakening existing synapses,
never by changing its settings. Like the drugs, the severity is swept (LEVELS), not chosen.

Two early Alzheimer's changes in the parts this model has, each its own dial:

  ec_loss    Loss of entorhinal (EC) layer II neurons, the first cells lost (Braak stage I-II;
             Gomez-Isla et al. 1996: large EC layer II loss already in very mild disease).
             A dead EC cell sends nothing: all its synapses onto DG, DG interneurons and CA3 are
             removed. Level = share of EC cells lost.

  inh_loss   Early hyperactivity of DG/CA3 (Yassa et al. 2010; Bakker et al. 2012), modelled as
             failing local inhibition (interneuron dysfunction; Palop & Mucke 2016). The
             inhibitory synapses onto DG and CA3 cells are weakened. Level = share of inhibitory
             strength lost. This is a mechanism we put in; the hyperactivity it causes is
             therefore not counted as a result.

Both use the circuit's per-synapse strength (g_unit), not the shared receptor dials, so no drug
mapping can cancel a disease change exactly (lesson from D4, change log 2026-11-28).
Dead EC cells are chosen from their own random stream, so the rest of the circuit is unchanged.
"""
from __future__ import annotations

import numpy as np


def apply_disease(h, ec_loss: float = 0.0, inh_loss: float = 0.0, seed: int = 0) -> dict:
    """Damage a built Hippocampus in place. Returns what was removed (for the report)."""
    if not (0.0 <= ec_loss < 1.0 and 0.0 <= inh_loss < 1.0):
        raise ValueError("levels must be in [0, 1)")
    L = h.L
    rng = np.random.default_rng(seed + 300007)
    dead = rng.choice(L.n_ec, int(round(ec_loss * L.n_ec)), replace=False)
    out = dict(ec_dead=len(dead), syn_cut=0, inh_weakened=0)
    if len(dead):
        for key in ("ec_fixed", "ec_ca3"):
            s = h.S[key]
            cut = np.isin(np.asarray(s.i), dead)
            g = np.array(s.g_unit_)             # siemens, per synapse (raw values)
            g[cut] = 0.0
            s.g_unit_ = g
            out["syn_cut"] += int(cut.sum())
        h.ec_dead = dead
    if inh_loss > 0:
        s = h.S["inh"]
        j = np.asarray(s.j)
        onto = ((j >= h.off["dg"][0]) & (j < h.off["dg"][1])) | ((j >= h.off["ca3"][0]) & (j < h.off["ca3"][1]))
        g = np.array(s.g_unit_)
        g[onto] *= (1.0 - inh_loss)
        s.g_unit_ = g
        out["inh_weakened"] = int(onto.sum())
    return out
