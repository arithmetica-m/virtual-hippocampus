"""
A simulated patient built from the neural-network model (ame/neural.py) instead of the
equations. Used for the mismatch test (spec T5): the estimator assumes the equation model, but
this "person" works differently, as a real person would --

  * memories are patterns in a CA3 attractor network and a replay-trained cortex network;
  * damage is the death of CA3 neurons (no cortical damage at all);
  * a showing teaches the cortex directly from what is seen, whatever the hippocampus's state.

The estimator is told only when each memory was formed and whether it seemed recognised.
"""
from __future__ import annotations

import numpy as np

from ..neural import NeuralMemory, random_items

CUE = 200


class NeuralPatient:
    def __init__(self, n_mem: int = 60, life_days: int = 60, loss_per_day: float = 0.006,
                 replays: int = 15, slip: float = 0.1, guess: float = 0.1, seed: int = 0):
        self.rng = np.random.default_rng(seed)
        self.items = random_items(n_mem, seed=seed + 1)
        self.net = NeuralMemory(n_ca3=600, seed=seed)
        self.replays, self.loss_per_day = replays, loss_per_day
        self.slip, self.guess = slip, guess
        self.formed = -np.sort(self.rng.integers(1, life_days + 1, n_mem))[::-1].astype(float)
        self.formed = np.sort(self.formed)                       # oldest first
        self.emotion = np.full(n_mem, 0.2)
        order = np.argsort(self.formed)
        day = int(self.formed.min())
        k = 0
        while day < 0:                                          # the life before day 0
            while k < n_mem and self.formed[order[k]] <= day:
                self.net.store(self.items[order[k]])
                k += 1
            self.net.replay(replays)
            day += 1
        # net.items is in storage order; map memory index -> stored position
        self.pos = np.empty(n_mem, int)
        self.pos[order] = np.arange(n_mem)
        self.lost = 0.0                                          # true share of CA3 neurons dead
        self.day = 0.0
        self.candidates = list(range(n_mem))

    def active(self):
        return np.ones(len(self.formed), bool)

    def _recalled(self, i: int) -> bool:
        return self.net.recall(self.items[i][:CUE], self.candidates) == self.pos[i]

    def can_recall(self):
        return np.array([self._recalled(i) for i in range(len(self.formed))])

    def show(self, i: int) -> bool:
        recalled = self._recalled(i)
        signal = (self.rng.random() > self.slip) if recalled else (self.rng.random() < self.guess)
        cue, content = self.items[i][:CUE], self.items[i][CUE:]   # seeing it teaches the cortex directly
        self.net.W_ctx += self.net.eta * np.outer(content - self.net.W_ctx @ cue, cue) / cue.sum()
        return bool(signal)

    def end_day(self):
        self.net.replay(self.replays)
        new = min(1.0, self.lost + self.loss_per_day)
        if new > self.lost and self.lost < 1.0:
            self.net.lesion((new - self.lost) / (1.0 - self.lost))
        self.lost = new
        self.day += 1.0
