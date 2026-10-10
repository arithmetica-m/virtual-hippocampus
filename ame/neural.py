"""
Neural prototype: the hippocampus-cortex system built from artificial neurons (docs/neural_plan.md).

    input (entorhinal cortex): a memory = cue units + content units (sparse binary pattern)
      |-- dentate gyrus: fixed random projection + k-winners-take-all  -> pattern SEPARATION
      |      (used to store: the "teaching" input to CA3; Treves & Rolls 1992)
      |-- perforant path: one-shot Hebbian input -> CA3 (used to CUE recall)
    CA3: recurrent attractor network, one-shot covariance learning -> pattern COMPLETION
      |-- back-projection: one-shot Hebbian CA3 -> full input pattern (recall gives content)
    cortex: cue -> content associator trained ONLY by nightly replay, small delta-rule steps
            (its learning rate eta is the neural counterpart of the engine's kappa)
    damage: kill a fraction of CA3 neurons (their activity and synapses)

Simplified neurons (activity levels, not spikes). Everything is numpy.
"""
from __future__ import annotations

import numpy as np


def kwta(h: np.ndarray, k: int) -> np.ndarray:
    """k-winners-take-all: the k most driven units fire (1), the rest are silent (0)."""
    out = np.zeros_like(h)
    if k > 0:
        out[np.argpartition(-h, k - 1)[:k]] = 1.0
    return out


class NeuralMemory:
    def __init__(self, n_in: int = 400, n_cue: int = 200, n_ca3: int = 1000, k_ca3: float = 0.03,
                 dg: bool = True, k_dense: float = 0.2, eta: float = 0.05, iters: int = 6,
                 cue_gain: float = 0.5, seed: int = 0):
        self.rng = np.random.default_rng(seed)
        self.n_in, self.n_cue, self.n = n_in, n_cue, n_ca3
        if not dg:
            n_ca3 = n_in                                          # control: CA3 gets the raw input
        self.k = max(1, int(k_ca3 * n_ca3)) if dg else int(0.1 * n_in)
        self.dg = dg
        self.eta, self.iters = eta, iters
        self.cue_gain = cue_gain                                  # how strongly the cue keeps driving CA3
        self.W_dg = self.rng.normal(size=(n_ca3, n_in))          # fixed (dentate gyrus)
        # centre each neuron's weights: otherwise neurons with a slightly positive average
        # weight win the k-winners contest for almost every memory, and all memories blur
        self.W_dg -= self.W_dg.mean(axis=1, keepdims=True)
        self.W_pp = np.zeros((n_ca3, n_in))                       # perforant path (learned)
        self.W3 = np.zeros((n_ca3, n_ca3))                        # CA3 recurrent (learned)
        self.W_out = np.zeros((n_in, n_ca3))                      # back-projection (learned)
        self.W_ctx = np.zeros((n_in - n_cue, n_cue))              # cortex: cue -> content
        self.alive = np.ones(n_ca3)                               # CA3 neurons still alive
        self.codes, self.items = [], []                           # stored CA3 codes / patterns

    # ------------------------------------------------------------------ storage (one shot)
    def store(self, x: np.ndarray):
        if self.dg:
            s = kwta((self.W_dg @ x) * self.alive - 1e9 * (1 - self.alive), self.k) * self.alive
        else:
            s = x * self.alive                                    # no pattern separation
        a = self.k / self.n
        self.W3 += np.outer(s - a, s - a) / self.k                # covariance (Hebbian) rule
        np.fill_diagonal(self.W3, 0.0)
        self.W_pp += np.outer(s, x) / max(x.sum(), 1.0)
        self.W_out += np.outer(x, s) / self.k
        self.codes.append(s)
        self.items.append(x.copy())

    # ------------------------------------------------------------------ hippocampal recall
    def settle(self, s: np.ndarray, drive: np.ndarray = None) -> np.ndarray:
        """Let CA3 activity settle into the nearest stored attractor (pattern completion).
        The external input (`drive`, from the entorhinal cortex) keeps arriving while the
        network settles, as in standard attractor models of CA3."""
        for _ in range(self.iters):
            h = self.W3 @ s
            if drive is not None:
                h = h / (np.abs(h).max() + 1e-12) + self.cue_gain * drive / (np.abs(drive).max() + 1e-12)
            h = h * self.alive - 1e9 * (1 - self.alive)
            s = kwta(h, self.k) * self.alive
        return s

    def recall_hpc(self, cue: np.ndarray) -> np.ndarray:
        x = np.concatenate([cue, np.zeros(self.n_in - self.n_cue)])
        drive = self.W_pp @ x
        h = drive * self.alive - 1e9 * (1 - self.alive)
        s = self.settle(kwta(h, self.k) * self.alive, drive)
        return (self.W_out @ s)[self.n_cue:]                       # the content part

    # ------------------------------------------------------------------ cortex
    def recall_ctx(self, cue: np.ndarray) -> np.ndarray:
        return self.W_ctx @ cue

    def replay(self, n: int):
        """Night: CA3 reactivates n stored memories (as well as it still can); the cortex
        takes one small error-correcting step on each (interleaved learning)."""
        if not self.codes:
            return
        for i in self.rng.integers(len(self.codes), size=n):
            s = self.settle(self.codes[i] * self.alive)
            x = self.W_out @ s                                     # what the hippocampus replays
            cue, content = x[:self.n_cue], x[self.n_cue:]
            if cue.sum() <= 0:
                continue
            cue_b = kwta(cue, int(self.items[i][:self.n_cue].sum()))
            content_b = kwta(content, int(self.items[i][self.n_cue:].sum()))
            err = content_b - self.W_ctx @ cue_b
            self.W_ctx += self.eta * np.outer(err, cue_b) / cue_b.sum()

    # ------------------------------------------------------------------ answers
    def decode(self, content: np.ndarray, candidates) -> tuple:
        """The stored item whose content best matches the output, and how well it matches."""
        C = np.array([self.items[i][self.n_cue:] for i in candidates])
        c = content - content.mean()
        Cn = C - C.mean(axis=1, keepdims=True)
        score = Cn @ c / (np.linalg.norm(Cn, axis=1) * (np.linalg.norm(c) + 1e-12) + 1e-12)
        j = int(np.argmax(score))
        return candidates[j], float(score[j])

    def recall(self, cue: np.ndarray, candidates, route: str = "both"):
        """Answer with the hippocampus, the cortex, or whichever is more confident."""
        answers = []
        if route in ("both", "hpc") and self.alive.sum() >= self.k:
            answers.append(self.decode(self.recall_hpc(cue), candidates))
        if route in ("both", "ctx") and np.abs(self.W_ctx).sum() > 0:
            answers.append(self.decode(self.recall_ctx(cue), candidates))
        return max(answers, key=lambda a: a[1])[0] if answers else None

    def lesion(self, frac: float):
        """Kill a random fraction of the CA3 neurons that are still alive."""
        live = np.flatnonzero(self.alive)
        dead = self.rng.choice(live, size=int(frac * len(live)), replace=False)
        self.alive[dead] = 0.0


def random_items(m: int, n_in: int = 400, n_cue: int = 200, active: float = 0.1, seed: int = 1):
    """m random sparse memories (cue part + content part)."""
    rng = np.random.default_rng(seed)
    X = np.zeros((m, n_in))
    for i in range(m):
        X[i, rng.choice(n_cue, int(active * n_cue), replace=False)] = 1
        X[i, n_cue + rng.choice(n_in - n_cue, int(active * (n_in - n_cue)), replace=False)] = 1
    return X
