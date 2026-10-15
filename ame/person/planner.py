"""
The planner (docs/spec_person_model.md, Part 3): which memories should the panel show today?

Rules of the model-based planner, each from research on memory support:
  * only show what is likely to succeed (estimated probability >= 0.5) -- errorless learning:
    failing is distressing and strengthens the error (Baddeley & Wilson 1994; Clare et al. 2002)
  * among those, prefer important memories that are fading, at growing intervals -- spaced
    retrieval (reviewed for Alzheimer's by Oren et al. 2014)
  * one showing a day is a strong, important memory, for comfort -- reminiscence

The other planners are simple strategies to compare against.
"""
from __future__ import annotations

import numpy as np


class Planner:
    def __init__(self, kind: str, importance, k: int = 3, seed: int = 0):
        self.kind, self.k = kind, k
        self.importance = np.asarray(importance, float)
        self.rng = np.random.default_rng(seed)
        m = len(self.importance)
        self.next_due = np.zeros(m)          # day each memory may next be shown
        self.gap = np.ones(m)                # current spacing, in days
        self.cursor = 0

    def choose(self, day: float, active, estimator=None):
        """`active`: which memories exist yet (events logged during use appear on their day)."""
        ids = np.flatnonzero(active)
        if self.kind == "random":
            return [int(j) for j in self.rng.choice(ids, self.k, replace=False)]
        if self.kind == "rotation":
            pick = [int(ids[(self.cursor + j) % len(ids)]) for j in range(self.k)]
            self.cursor = (self.cursor + self.k) % len(ids)
            return pick
        if self.kind == "important first":
            return [int(j) for j in ids[np.argsort(-self.importance[ids])[:self.k]]]
        q = np.where(active, estimator.recall_probability(), 0.0)
        due = (self.next_due <= day) & active
        comfort = int(np.argmax(np.where(due, self.importance * q, -1.0)))     # strong and important
        likely = (q >= 0.5) & due
        likely[comfort] = False
        score = np.where(likely, self.importance * (1.0 - q), -1.0)            # important and fading
        rest = [int(j) for j in np.argsort(-score)[:self.k - 1] if score[j] >= 0]
        pick = [comfort] + rest
        if len(pick) < self.k:                                                  # nothing else is safe
            spare = [int(j) for j in np.argsort(-self.importance * q) if j not in pick and active[j]]
            pick += spare[:self.k - len(pick)]
        return pick

    def add(self, importance: float):
        """A memory added later."""
        self.importance = np.append(self.importance, float(importance))
        self.next_due = np.append(self.next_due, 0.0)
        self.gap = np.append(self.gap, 1.0)

    def feedback(self, i: int, day: float, recognised: bool):
        """Spacing grows after a success and restarts after a miss."""
        self.gap[i] = min(self.gap[i] * 2.0, 32.0) if recognised else 1.0
        self.next_due[i] = day + self.gap[i]
