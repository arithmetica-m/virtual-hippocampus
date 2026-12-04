"""
Release-modulation layer: a simplified stand-in for levetiracetam (change log 2026-12-04; stopped at the check).

Levetiracetam is not a receptor blocker. It binds SV2A, a protein of synaptic vesicles, and in
hippocampal slices it deepens short-term depression: during a train of spikes each spike releases
less than the one before, more so at higher rates, and the readily releasable pool shrinks
(PMC3174821 and related work; the exact mechanism is not settled). The earlier mapping (AD2) cut
AMPA and NMDA by a fixed share everywhere, which is not what the drug does.

This layer adds, for every excitatory cell (EC and all circuit cells), an "available release"
x between 0 and 1. Each spike uses up a share `level` of what is available; x recovers towards 1
with time constant TAU. Every excitatory synapse transmits base strength x (its presynaptic cell's
x). A cell that fires more keeps less available, so the drug acts most where activity is high.
Without the drug nothing depletes, x stays exactly 1 and the circuit is exactly the frozen one.

What it represents: use-dependent loss of release at every excitatory synapse, as a drug taken by
mouth reaches all of them, including those onto interneurons. What it leaves out: binding and
loading over minutes to hours, SV2A itself, effects on inhibitory synapses, and calcium at the
synapse (in this model the learning signal does not depend on release, so the drug acts on
learning only through activity). TAU is the circuit's existing short-term plasticity time scale
(mossy-fibre facilitation, 1 s), not a number fitted to the drug. The level is swept, never chosen.

The circuit itself is not edited: the layer adds its own objects to a built circuit.
"""
from __future__ import annotations

import brian2 as b2
import numpy as np
from brian2 import ms, second

TAU = 1 * second         # recovery of available release; = tau_fac, the circuit's short-term time scale
EVERY = 1 * ms           # how often synapse strengths follow x (spikes in one cell are >= 2 ms apart)


class ReleaseDrug:
    """Attach to a built Hippocampus (after any disease) before storing its state.
    set(level) turns the drug on (0 < level < 1) or off (0: removed at once, x back to 1)."""

    def __init__(self, h, inputs: bool = False):
        self.h, self.level = h, 0.0
        self.x = {}
        objs = []
        for key, src in (("ec", h.ec), ("cells", h.cells)):
            g = b2.NeuronGroup(len(src), "dx/dt = (1 - x) / tau_rel : 1", method="exact",
                               namespace=dict(tau_rel=TAU), name=f"release_x_{key}")
            g.x = 1.0
            s = b2.Synapses(src, g, "use : 1 (shared)", on_pre="x_post -= use * x_post",
                            name=f"release_use_{key}")
            s.connect(j="i")
            s.use = 0.0
            self.x[key] = (g, s)
            objs += [g, s]
        # every excitatory pathway, with its presynaptic cell indices and frozen strengths
        self.paths = []
        for k, s in h.S.items():
            if k in ("inh", "spont") or (s.source is h.ec and not inputs):
                continue
            src = "ec" if s.source is h.ec else "cells" if s.source is h.cells else None
            if src is None:
                continue
            self.paths.append((s, src, np.asarray(s.i), np.array(s.g_unit_)))
        self.op = b2.NetworkOperation(self._follow, dt=EVERY, name="release_follow")
        objs.append(self.op)
        h.net.add(*objs)

    def _follow(self):
        if self.level == 0.0:
            return
        x = {k: np.asarray(g.x_) for k, (g, _) in self.x.items()}
        for s, src, i, base in self.paths:
            s.g_unit_ = base * x[src][i]

    def set(self, level: float = 0.0):
        if not 0.0 <= level < 1.0:
            raise ValueError("level must be in [0, 1)")
        self.level = float(level)
        for g, s in self.x.values():
            s.use = self.level
            if self.level == 0.0:
                g.x = 1.0
        if self.level == 0.0:
            for s, _, _, base in self.paths:
                s.g_unit_ = base

    def available(self, area: str | None = None) -> float:
        """Mean available release of the circuit cells in one area (or of EC with area='ec')."""
        if area == "ec":
            return float(np.mean(self.x["ec"][0].x_))
        a0, a1 = self.h.off[area]
        return float(np.mean(self.x["cells"][0].x_[a0:a1]))
