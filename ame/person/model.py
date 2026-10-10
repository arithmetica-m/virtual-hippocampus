"""
The memory model fitted to one person (docs/spec_person_model.md, Part 1).

One set of equations is shared by the simulated patient (who knows the hidden truth) and the
estimator (who must infer it). Everything is written for arrays shaped [guesses, memories], so
the patient is simply the case of one guess.

For each memory:
    long-term copy  c   grows by nightly replay toward a ceiling K = 1 + gamma * emotion
    short-term link h   fades as a power law since it was last brought to mind
    recall strength R   = c * (1 - d_c) + h * (1 - d_h), limited to 0..1
    it comes to mind if its fixed hidden robustness u <= R
The disease stage s (0..1) sets the damage: hippocampal d_h first, cortical d_c later.

This is a simplified computational model of memory. It is not a model of a brain.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Params:
    kappa: float = 0.0115      # nightly replay rate (step 7)
    gamma: float = 1.0         # how much emotion adds to replay and to the ceiling
    tau: float = 0.5           # days: scale of the link's fading (brain mode)
    beta: float = 0.5          # power of the link's fading
    a_show: float = 0.3        # how much a showing adds to the long-term copy
    slip: float = 0.1          # came to mind, but no visible sign
    guess: float = 0.1         # did not come to mind, but looked recognised
    hip_full: float = 0.5      # stage at which hippocampal damage is complete
    ctx_start: float = 0.3     # stage at which cortical damage begins
    history: int = 730         # days before day 0 that are simulated step by step


def damage(s, prm: Params):
    """Disease stage -> (hippocampal damage, cortical damage), in the order the disease spreads."""
    s = np.asarray(s, float)
    d_h = np.clip(s / prm.hip_full, 0.0, 1.0)
    d_c = np.clip((s - prm.ctx_start) / (1.0 - prm.ctx_start), 0.0, 1.0)
    return d_h, d_c


def ceiling(emotion, prm: Params):
    return 1.0 + prm.gamma * np.asarray(emotion, float)


def link(now, last, prm: Params):
    """Strength of the short-term link, given when each memory was last brought to mind."""
    return (1.0 + np.maximum(now - np.asarray(last, float), 0.0) / prm.tau) ** (-prm.beta)


def recall_strength(c, h, d_h, d_c):
    """c: [G, M]; h: [M]; d_h, d_c: [G]. Returns R: [G, M], limited to 0..1."""
    return np.clip(c * (1.0 - d_c)[:, None] + h[None, :] * (1.0 - d_h)[:, None], 0.0, 1.0)


def night(c, emotion, d_h, prm: Params):
    """One night of replay: every long-term copy grows toward its ceiling; damage slows it."""
    rate = prm.kappa * (1.0 + prm.gamma * emotion)[None, :] * (1.0 - d_h)[:, None]
    return c + rate * (ceiling(emotion, prm)[None, :] - c)


def initial_copies(formed, emotion, s0, r, prm: Params):
    """Long-term copies on day 0, for guesses (s0, r) about the stage on day 0 and its rate.

    Memories older than `history` days are fully consolidated before the disease matters, so
    they start at their closed-form value; the last `history` days are simulated night by
    night, with the damage each guess implies for that night."""
    formed, emotion = np.asarray(formed, float), np.asarray(emotion, float)
    s0, r = np.atleast_1d(np.asarray(s0, float)), np.atleast_1d(np.asarray(r, float))
    K = ceiling(emotion, prm)
    start = -float(prm.history)
    age_before = np.maximum(start - formed, 0.0)
    c = np.tile(K * (1.0 - np.exp(-prm.kappa * (1.0 + prm.gamma * emotion) * age_before)), (len(s0), 1))
    for day in range(int(start), 0):
        s = np.clip(s0 + r * day, 0.0, 1.0)              # stage on that (past) day
        d_h, _ = damage(s, prm)
        grown = night(c, emotion, d_h, prm)
        c = np.where((formed <= day)[None, :], grown, 0.0)
    return c


def show_gain(c_i, R_i, K_i, d_h, prm: Params):
    """Showing a memory with full support adds to its long-term copy -- more when it was
    harder to bring to mind, less when the hippocampus is damaged."""
    return prm.a_show * (1.0 - d_h) * (1.0 - R_i) * (K_i - c_i)


def make_memories(n: int, rng: np.random.Generator, n_new: int = 0, days: int = 180):
    """A person's memories: a mix of early-life, mid-life and recent ones, plus `n_new` events
    that happen DURING the period of use (a family logging "Anna visited on Sunday").
    Returns formed (day; negative = before day 0), emotion, importance."""
    kind = rng.choice(3, size=n, p=[0.4, 0.3, 0.3])
    formed = np.where(kind == 0, -rng.uniform(40 * 365, 65 * 365, n),          # early life
             np.where(kind == 1, -rng.uniform(2 * 365, 40 * 365, n),            # mid life
                      -rng.uniform(1, 2 * 365, n)))                             # last two years
    formed = np.concatenate([formed, np.sort(rng.integers(0, days, n_new)).astype(float)])
    emotion = rng.beta(2, 3, n + n_new)
    importance = np.clip(0.5 * emotion + 0.5 * rng.uniform(0, 1, n + n_new), 0, 1)
    return formed, emotion, importance


class SimPatient:
    """A simulated person whose true stage, rate and robustness are known to the simulation
    but never shown to the estimator."""

    def __init__(self, formed, emotion, s0: float, r: float, prm: Params, rng: np.random.Generator):
        self.prm, self.rng = prm, rng
        self.formed, self.emotion = np.asarray(formed, float), np.asarray(emotion, float)
        self.s, self.r = float(s0), float(r)
        self.u = rng.uniform(0, 1, len(self.formed))             # hidden robustness
        self.c = initial_copies(self.formed, self.emotion, s0, r, prm)   # [1, M]
        self.last = self.formed.copy()
        self.day = 0.0

    def strength(self):
        d_h, d_c = damage([self.s], self.prm)
        return recall_strength(self.c, link(self.day, self.last, self.prm), d_h, d_c)[0]

    def active(self):
        """Memories that exist yet (events logged during use appear on their day)."""
        return self.formed <= self.day

    def can_recall(self):
        return (self.u <= self.strength()) & self.active()

    def show(self, i: int) -> bool:
        """Show memory i. Returns the noisy signal: did they appear to recognise it?"""
        R = self.strength()[i]
        recalled = self.u[i] <= R
        signal = (self.rng.random() > self.prm.slip) if recalled else (self.rng.random() < self.prm.guess)
        d_h, _ = damage([self.s], self.prm)
        K = ceiling(self.emotion[i], self.prm)
        self.c[0, i] += show_gain(self.c[0, i], R, K, d_h[0], self.prm)
        self.last[i] = self.day
        return bool(signal)

    def end_day(self):
        d_h, _ = damage([self.s], self.prm)
        self.c = np.where(self.active()[None, :], night(self.c, self.emotion, d_h, self.prm), 0.0)
        self.s = min(1.0, self.s + self.r)
        self.day += 1.0
