"""
Step 8 -- engineering repairs for a damaged memory (a model, not a treatment).

Each repair is an engineering strategy inspired by a real finding. Every one of them decides
WHAT to protect using the engine's own estimate of what will be needed (its learned encoding
tag) -- never the answer key.

  R1  prioritised replay       -- the same total replay, redistributed toward what will be
                                  needed (targeted reactivation in sleep, Rudoy et al. 2009;
                                  prioritised replay, Mattar & Daw 2018). Cost: none extra.
  R2  spaced self-retrieval    -- self-test the most-needed memories at expanding intervals;
                                  a test only works if the memory can still be recalled
                                  (spaced-retrieval training in Alzheimer's, Oren et al. 2014).
                                  Cost: rehearsal events, plus the interference they cause.
  R3  schema acceleration      -- what fits existing knowledge consolidates faster
                                  (Tse et al. 2007). Cost: bigger learning steps -> interference.
  R4  external notebook        -- K damage-proof slots written at the moment of learning,
                                  holding the most-needed events and the CURRENT value of
                                  topics (memory books in dementia care). Cost: K items.
  R5  redundant traces         -- the most-needed memories get several independent traces;
                                  any survivor allows recall (multiple trace theory, Nadel &
                                  Moscovitch 1997; RAID-style redundancy). Cost: extra items.
"""
from __future__ import annotations

from typing import Callable, Dict, Optional, Tuple

import numpy as np

from ..memory import SeenObservation, SeenQuery
from .adaptive import AdaptiveMemory, _robustness


class Repaired(AdaptiveMemory):
    def __init__(self, schedule: Optional[Callable[[float], float]] = None,
                 r1: bool = False, r2_top: float = 0.0, r3: float = 0.0,
                 r4: int = 0, r5: Tuple[int, float] = (1, 0.0),
                 belief_priority_q: float = 0.8, r4_beliefs_first: bool = True, **kw):
        super().__init__(**kw)
        self.schedule = schedule
        self.r1 = r1                        # prioritised replay on/off
        self.r2_top = r2_top                # share of memories (by estimated need) self-tested
        self.r3 = r3                        # schema speed-up s: rate x (1 + s)
        self.r4 = r4                        # notebook slots K
        self.r5_copies, self.r5_top = r5    # traces per protected memory, share protected
        self.belief_priority_q = belief_priority_q   # beliefs rank like this quantile of events
        # iteration 2: the notebook keeps CURRENT facts first (like a memory book: "you live in
        # Boston now"), events fill the remaining slots. Iteration 1 let events crowd them out.
        self.r4_beliefs_first = r4_beliefs_first

    # ------------------------------------------------------------------ lifecycle
    def reset(self):
        super().reset()
        self.notebook: Dict[str, Tuple[float, str]] = {}    # slot -> (priority, value)
        self.spaced: Dict[tuple, Tuple[float, float]] = {}  # key -> (next day, interval)
        self.copies: Dict[str, int] = {}                     # slot -> extra traces held
        self.prio_seen: list = []
        self.last_value: Dict[str, str] = {}              # topic -> value when last scheduled
        self.n_rehearsals = 0
        self._r1_scale = 1.0

    def advance(self, day):
        if self.schedule is not None:
            self.damage = self.schedule(day)
        super().advance(day)
        if self.r2_top > 0:
            self._spaced_practice(day)

    def size(self):
        held = sum(n for s, n in self.copies.items() if self._find(s) is not None)
        return super().size() + len(self.notebook) + held

    # ------------------------------------------------------------------ helpers
    def _find(self, slot):
        return self.episodes.get(slot) or next((t for t in self.buffer if t.slot == slot), None)

    def _top(self, share: float, p: float) -> bool:
        """Is priority p in the top `share` of everything seen so far?"""
        if share <= 0 or not self.prio_seen:
            return False
        return p >= np.quantile(self.prio_seen, 1.0 - share)

    def _belief_priority(self) -> float:
        return float(np.quantile(self.prio_seen, self.belief_priority_q)) if self.prio_seen else 1.0

    # ------------------------------------------------------------------ encoding
    def observe(self, o: SeenObservation):
        super().observe(o)
        if o.value is None or o.retracts is not None:
            return
        if o.category == "episode":
            tr = self._find(o.slot)
            if tr is None:
                return
            p = self._tag(tr)
            self.prio_seen.append(p)
            if self.r5_copies > 1 and self._top(self.r5_top, p):
                # several independent traces: recall needs only one of them to survive
                tr.u = min(_robustness(o.slot, o.day, o.value, c) for c in range(self.r5_copies))
                self.copies[o.slot] = self.r5_copies - 1
            if self._top(self.r2_top, p):
                self.spaced[("event", o.slot)] = (o.day + 1.0, 1.0)
            if self.r4:
                self._write_notebook(o.slot, p, o.value)
        else:
            t = self.topics.get(o.slot)
            if t is None:
                return
            if self.r2_top > 0 and self.last_value.get(o.slot) != t.current:
                # practise a belief when it is NEW or has CHANGED -- iteration 1 restarted the
                # schedule at every mention, which cost ~3 self-tests a day for no gain
                self.spaced[("belief", o.slot)] = (o.day + 1.0, 1.0)
            self.last_value[o.slot] = t.current
            if self.r4:
                p = float("inf") if self.r4_beliefs_first else self._belief_priority()
                self._write_notebook(o.slot, p, t.current)

    def _write_notebook(self, slot, priority, value):
        if slot in self.notebook:                      # keep the entry up to date
            self.notebook[slot] = (max(priority, self.notebook[slot][0]), value)
            return
        self.notebook[slot] = (priority, value)
        if len(self.notebook) > self.r4:
            drop = min(self.notebook, key=lambda s: self.notebook[s][0])
            del self.notebook[drop]

    # ------------------------------------------------------------------ R2: practice
    def _spaced_practice(self, day):
        for key, (due, gap) in list(self.spaced.items()):
            if due > day:
                continue
            kind, slot = key
            if kind == "event":
                tr = self._find(slot)
                if tr is None:                         # forgotten for good: stop practising
                    del self.spaced[key]
                    continue
                self.n_rehearsals += 1
                if self._ok_trace(tr):                 # only what can be recalled is strengthened
                    self._rehearse_trace(tr)
            else:
                t = self.topics.get(slot)
                if t is None:
                    del self.spaced[key]
                    continue
                self.n_rehearsals += 1
                key_b = t.history[-1]
                if self._ok_belief(t, key_b):
                    self._rehearse_belief(t, key_b, self.retrieval_replay)
            self.spaced[key] = (day + 2 * gap, 2 * gap)    # expanding interval

    # ------------------------------------------------------------------ R1 / R3: replay
    def _replay(self):
        if self.r1:
            stored = list(self.buffer) + list(self.episodes.values())
            if stored:
                base = sum(1.0 + super(Repaired, self)._trace_extra(tr) for tr in stored)
                need = sum(max(self._tag(tr), 1e-3) for tr in stored)
                self._r1_scale = base / need           # same total replay, new distribution
        super()._replay()

    def _trace_extra(self, tr) -> float:
        w = (self._r1_scale * max(self._tag(tr), 1e-3) if self.r1
             else 1.0 + super()._trace_extra(tr))
        if self.r3 and tr.links:                       # bound to an emotional anchor: fits a schema
            w *= 1.0 + self.r3
        return w - 1.0

    def _belief_extra(self, t, key) -> float:
        if self.r3 and key[0] - t.first_day > 30.0:     # a new value on a long-known topic
            return self.r3
        return 0.0

    # ------------------------------------------------------------------ R4: recall
    def answer(self, q: SeenQuery):
        a = super().answer(q)
        if self.r4 and q.slot in self.notebook:
            if q.kind == "current" and not q.slot.startswith("episode:"):
                return self.notebook[q.slot][1]        # the notebook holds the CURRENT value
            if a is None and q.slot.startswith("episode:"):
                return self.notebook[q.slot][1]
        return a
