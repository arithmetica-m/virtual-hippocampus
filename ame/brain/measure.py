"""
Controls and measurements for the follow-up experiments (spec change log 2026-11-30).
The frozen circuit is not edited: everything here works on a built Hippocampus.

Why: "found the right memory" does not isolate learning. In C1 it was 90% with learning switched
off. So every trial also records how complete the recall is, and each condition is run with
learning on and off. The difference between the two is the effect of learning.
"""
from __future__ import annotations

import numpy as np
from brian2 import ms

from ame.brain.circuit import corr

AREAS = ("dg", "ca3")


class Inhibition:
    """Reversible dial for inhibition onto DG and CA3 (1 = frozen value, < 1 weaker, > 1 stronger).
    It always scales the ORIGINAL strengths, so set(1, 1) restores them exactly and repeated calls
    do not add up. Create it after any disease has been applied. It changes no learned weights."""

    def __init__(self, h):
        self.s = h.S["inh"]
        self.base = np.array(self.s.g_unit_)
        j = np.asarray(self.s.j)
        self.onto = {a: (j >= h.off[a][0]) & (j < h.off[a][1]) for a in AREAS}

    def set(self, dg: float = 1.0, ca3: float = 1.0):
        if dg < 0 or ca3 < 0:
            raise ValueError("inhibition scale must be >= 0")
        g = self.base.copy()
        g[self.onto["dg"]] *= dg
        g[self.onto["ca3"]] *= ca3
        self.s.g_unit_ = g


def activity(counts: np.ndarray, dur_ms: float) -> dict:
    """Mean firing rate, and the share of cells above 10 Hz (a true rate for any window length)."""
    hz = np.asarray(counts) / (dur_ms / 1000.0)
    return dict(hz=float(hz.mean()), active=float((hz > 10).mean()))


def learn(h, pattern) -> tuple[np.ndarray, dict]:
    """Learn one pattern. Returns its CA3 code and the activity while learning."""
    c = h.learn(pattern)
    return c["ca3"], {a: activity(c[a], h.L.learn_ms) for a in AREAS}


def recall(h, cue) -> tuple[np.ndarray, dict]:
    """Recall from a cue. Returns the CA3 response and the activity during the cue only."""
    t0 = float(h.net.t / ms)
    out = h.recall(cue)
    dg = h._counts("dg", t0, t0 + h.L.test_ms)
    return out, {"dg": activity(dg, h.L.test_ms), "ca3": activity(out, h.L.test_ms)}


def recall_quick(h, cue) -> tuple[np.ndarray, dict]:
    """The same as recall(), without the 150 ms rest the circuit adds after every cue. Use it ONLY
    when the next step restores a saved state, which throws that rest away. The counts are taken
    before that rest, so they are identical (tests/test_brain_measure.py checks this)."""
    t0 = float(h.net.t / ms)
    h.mode(h.L.ach_recall, plastic=False)
    h._present(cue, h.L.test_ms)
    out = h._counts("ca3", t0, t0 + h.L.test_ms)
    dg = h._counts("dg", t0, t0 + h.L.test_ms)
    return out, {"dg": activity(dg, h.L.test_ms), "ca3": activity(out, h.L.test_ms)}


def score(out: np.ndarray, codes: list[np.ndarray], k: int) -> dict:
    """Score one recall of memory k. right: best match among all codes (NOT learning by itself);
    own: completeness, the match with its own code; margin: own minus the best other match.
    A silent response scores 0 on `right`, instead of winning the tie as memory 0.
    hit: the original D/AD rule (a tie goes to the first memory), used only to repeat those tests."""
    cs = np.array([corr(out, c) for c in codes])
    other = float(np.delete(cs, k).max())
    return dict(right=float(cs[k] > other), hit=float(np.argmax(cs) == k), own=float(cs[k]),
                margin=float(cs[k] - other))


def input_only(cue, patterns, k: int) -> float:
    """Control with no brain at all: compare the cue's cells with every input pattern.
    1 = the cue alone identifies memory k; a tie shares the credit (two equal fits = 0.5)."""
    n = np.array([len(np.intersect1d(cue, p)) for p in patterns])
    best = np.flatnonzero(n == n.max())
    return 1.0 / len(best) if k in best else 0.0
