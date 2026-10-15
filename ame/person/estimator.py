"""
The estimator (docs/spec_person_model.md, Part 2): works out a person's hidden memory state
from noisy everyday signals.

It keeps many guesses ("particles"). Each guess is a possible (disease stage, rate of change),
and carries its own simulated copy of the person's memories under that guess. After every signal
it applies Bayes' rule:

    new weight of a guess  =  old weight  x  how well that guess predicted the signal

For each memory it also tracks what the signals imply about that memory's hidden robustness u:
a memory recognised when its recall strength was only 0.4 must have u below 0.4. That part is
done exactly for every guess (a "Rao-Blackwellised" particle filter), so a memory seen twice is
not counted as two independent pieces of evidence.

The same mathematics is used to track a robot's position from noisy sensors.
"""
from __future__ import annotations

import numpy as np

from .model import Params, ceiling, damage, initial_copies, link, night, show_gain


class Estimator:
    def __init__(self, formed, emotion, prm: Params = Params(), n: int = 400, n_u: int = 40,
                 s_max: float = 0.7, r_range=(0.0003, 0.003), seed: int = 0):
        self.prm, self.n, self.n_u = prm, n, n_u
        self.rng = np.random.default_rng(seed)
        self.formed, self.emotion = np.asarray(formed, float), np.asarray(emotion, float)
        self.K = ceiling(self.emotion, prm)
        # prior: any stage up to s_max on day 0; any rate in r_range (even on a log scale)
        self.s = self.rng.uniform(0.0, s_max, n)
        self.r = np.exp(self.rng.uniform(np.log(r_range[0]), np.log(r_range[1]), n))
        self.w = np.full(n, 1.0 / n)
        self.c = initial_copies(self.formed, self.emotion, self.s, self.r, prm)     # [n, M]
        self.post = np.full((n, len(self.formed), n_u), 1.0 / n_u)   # belief about each u, per guess
        self.bins = np.arange(n_u)[None, :]
        self.last = self.formed.copy()
        self.day = 0.0

    # ------------------------------------------------------------------ the model under each guess
    def _strength_of(self, i):
        d_h, d_c = damage(self.s, self.prm)
        h = link(self.day, self.last[i], self.prm)
        return np.clip(self.c[:, i] * (1.0 - d_c) + h * (1.0 - d_h), 0.0, 1.0), d_h

    def _below(self, R):
        """For recall strength R [n], the share of each robustness bin that lies below R: [n, n_u]."""
        return np.clip(R[:, None] * self.n_u - self.bins, 0.0, 1.0)

    # ------------------------------------------------------------------ predictions
    def predict(self, i):
        """Before showing memory i: (chance of a 'recognised' signal, chance it truly comes to mind)."""
        R, _ = self._strength_of(i)
        recalled = (self.post[:, i, :] * self._below(R)).sum(axis=1)                 # per guess
        signal = (1.0 - self.prm.slip) * recalled + self.prm.guess * (1.0 - recalled)
        return float(self.w @ signal), float(self.w @ recalled)

    def recall_probability(self):
        """For every memory, the probability it can be brought to mind right now."""
        d_h, d_c = damage(self.s, self.prm)
        h = link(self.day, self.last, self.prm)
        R = np.clip(self.c * (1.0 - d_c)[:, None] + h[None, :] * (1.0 - d_h)[:, None], 0.0, 1.0)
        below = np.clip(R[:, :, None] * self.n_u - np.arange(self.n_u)[None, None, :], 0.0, 1.0)
        return self.w @ (self.post * below).sum(axis=2)

    # ------------------------------------------------------------------ learning from a signal
    def update(self, i, recognised: bool):
        """Memory i was shown and the person did / did not appear to recognise it."""
        R, d_h = self._strength_of(i)
        below = self._below(R)
        if recognised:
            like = (1.0 - self.prm.slip) * below + self.prm.guess * (1.0 - below)
        else:
            like = self.prm.slip * below + (1.0 - self.prm.guess) * (1.0 - below)
        joint = self.post[:, i, :] * like
        evidence = joint.sum(axis=1)                        # how well each guess predicted it
        self.post[:, i, :] = joint / np.maximum(evidence, 1e-300)[:, None]
        self.w = self.w * evidence
        self.w /= self.w.sum()
        # the showing itself changes the memory (under every guess)
        self.c[:, i] += show_gain(self.c[:, i], R, self.K[i], d_h, self.prm)
        self.last[i] = self.day
        if 1.0 / np.sum(self.w ** 2) < self.n / 2:          # too few guesses carry the weight
            self._resample()

    def end_day(self):
        d_h, _ = damage(self.s, self.prm)
        exists = (self.formed <= self.day)[None, :]          # events logged during use
        self.c = np.where(exists, night(self.c, self.emotion, d_h, self.prm), 0.0)
        self.s = np.minimum(1.0, self.s + self.r)
        self.day += 1.0

    def _resample(self):
        """Replace unlikely guesses with copies of likely ones, slightly varied."""
        pos = (self.rng.random() + np.arange(self.n)) / self.n
        idx = np.minimum(np.searchsorted(np.cumsum(self.w), pos), self.n - 1)
        self.s = np.clip(self.s[idx] + self.rng.normal(0.0, 0.01, self.n), 0.0, 1.0)
        self.r = self.r[idx] * np.exp(self.rng.normal(0.0, 0.05, self.n))
        self.c, self.post = self.c[idx].copy(), self.post[idx].copy()
        self.w = np.full(self.n, 1.0 / self.n)

    # ------------------------------------------------------------------ growing memory
    def add_memory(self, formed: float, emotion: float) -> int:
        """A memory added later (e.g. a family member adds an old photo, or logs today's visit).
        Its long-term copy is worked out under every guess, as if it had been known all along.
        Returns its index."""
        f, e = float(formed), float(emotion)
        new_c = initial_copies(np.array([f - self.day]), np.array([e]), self.s, self.r, self.prm)
        self.formed = np.append(self.formed, f)
        self.emotion = np.append(self.emotion, e)
        self.K = np.append(self.K, float(ceiling(e, self.prm)))
        self.c = np.concatenate([self.c, new_c], axis=1)
        self.post = np.concatenate([self.post, np.full((self.n, 1, self.n_u), 1.0 / self.n_u)], axis=1)
        self.last = np.append(self.last, f)
        return len(self.formed) - 1

    # ------------------------------------------------------------------ summaries
    def _quantile(self, x, q):
        order = np.argsort(x)
        return float(np.interp(q, np.cumsum(self.w[order]), x[order]))

    def stage(self):
        """(estimate, low end of the 90% range, high end)."""
        return float(self.w @ self.s), self._quantile(self.s, 0.05), self._quantile(self.s, 0.95)

    def hippocampal_damage(self):
        return float(self.w @ damage(self.s, self.prm)[0])

    def forecast(self, days: float):
        return float(self.w @ np.minimum(1.0, self.s + self.r * days))
