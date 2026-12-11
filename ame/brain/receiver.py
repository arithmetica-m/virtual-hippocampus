"""
A minimal cortical receiver: a computational stand-in for the cortex in consolidation, not a model
of cortical neurons (spec change log 2026-12-11).

It sees each experience once, directly (a fixed random projection of the EC pattern, like the
cortex's own input), and links its own code to the hippocampus's CA3 code then ("index" links,
one shot, Teyler & DiScenna 1986). In sleep it receives only CA3 replay bursts, never labels: a
burst drives its units through the index links, the most driven k units become active, and the
links among active units strengthen a little, on top of random background links (slow
learning, McClelland et al. 1995). Tested
alone: a partial EC cue drives it through the direct path, its own links complete the pattern,
and the result is compared with each memory's code.

Everything is plain NumPy, so one recorded sleep can be replayed into it many times.
"""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Settings:
    n: int = 1000          # receiver units
    k: int = 50            # active units in any pattern (5%)
    fan_in: int = 20       # EC inputs per unit (direct path)
    noise: float = 0.0     # input noise at test, in units of the direct drive's SD
    gain: float = 1.0      # weight of the receiver's own links against its input at test
    steps: int = 5         # pattern-completion steps at test
    rate: float = 0.02     # link change per event, relative to the background links (SD 1)


def top_k(u: np.ndarray, k: int) -> np.ndarray:
    r = np.zeros(len(u))
    r[np.argpartition(u, -k)[-k:]] = 1.0
    return r


class Receiver:
    def __init__(self, n_ec: int, n_ca3: int, s: Settings, seed: int):
        self.s, self.n_ec, self.n_ca3 = s, n_ec, n_ca3
        rng = np.random.default_rng(seed)
        self.rng = np.random.default_rng(seed + 1)                  # test noise only
        self.P = np.zeros((s.n, n_ec))
        for u in range(s.n):
            self.P[u, rng.choice(n_ec, s.fan_in, replace=False)] = 1.0
        # the receiver's own links start as random background (the cortex is not a blank slate);
        # each event adds a little on top, so a memory must be replayed many times to stand out
        B = rng.standard_normal((s.n, s.n))
        self.W = (B + B.T) / np.sqrt(2)
        np.fill_diagonal(self.W, 0.0)
        self.idx = np.zeros((n_ca3, s.n))                           # CA3 -> receiver, binary
        self.codes: list[np.ndarray] = []

    def _direct(self, ec_cells: np.ndarray) -> np.ndarray:
        x = np.zeros(self.n_ec)
        x[ec_cells] = 1.0
        return self.P @ x

    def _strengthen(self, r: np.ndarray):
        self.W += self.s.rate * np.outer(r, r)
        np.fill_diagonal(self.W, 0.0)

    def experience(self, ec_cells: np.ndarray, ca3_cells: np.ndarray):
        """One awake exposure: own code from the direct path, one-shot index links, one event of
        link strengthening (as one replay would give)."""
        r = top_k(self._direct(ec_cells) + 1e-9 * np.arange(self.s.n), self.s.k)
        self.codes.append(r)
        self.idx[np.ix_(ca3_cells, np.flatnonzero(r))] = 1.0
        self._strengthen(r)

    def replay(self, ca3_cells: np.ndarray):
        """One sleep burst: CA3 cells active in it drive the receiver through the index links."""
        u = self.idx[ca3_cells].sum(0)
        if u.max() <= 0:
            return
        self._strengthen(top_k(u + 1e-9 * self.rng.random(self.s.n), self.s.k))

    def recall(self, cue_cells: np.ndarray) -> np.ndarray:
        """Receiver alone (hippocampus disconnected): noisy direct drive, then completion."""
        d = self._direct(cue_cells)
        d = (d - d.mean()) / (d.std() + 1e-12)
        d = d + self.s.noise * self.rng.standard_normal(self.s.n)
        d = (d - d.mean()) / d.std()                  # input and own links on the same scale
        r = top_k(d, self.s.k)
        for _ in range(self.s.steps):
            rec = self.W @ r
            sd = rec.std()
            rec = (rec - rec.mean()) / sd if sd > 0 else np.zeros_like(rec)
            r = top_k(d + self.s.gain * rec, self.s.k)
        return r

    def completeness(self, cues: list[np.ndarray]) -> float:
        """Mean share of each memory's code recovered from its half cue (0 = none, 1 = all).
        The main measure, as in the hippocampus experiments: a half cue alone gives part of the
        code; the rest has to come from the receiver's own links."""
        return float(np.mean([self.recall(c) @ self.codes[m] / self.s.k for m, c in enumerate(cues)]))

    def best_match(self, cues: list[np.ndarray]) -> float:
        """Share of cues whose recalled pattern is closest to the right memory's code (chance 1/n)."""
        C = np.array(self.codes)
        hit = [int(np.argmax(C @ self.recall(c)) == m) for m, c in enumerate(cues)]
        return float(np.mean(hit))
