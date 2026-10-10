"""
Step 3 -- baseline memory systems: the simple, standard designs to beat.

Every baseline obeys the memory budget by throwing away its weakest item, where
"weakest" is defined by that baseline's own logic.

  Log          stores every statement; when full, drops the oldest (= a recency
               window, like keeping the last N chat messages). Latest statement wins.
  Profile      one note per topic, overwritten on every mention (like "saved
               memories" in chat assistants). No history. "Forget that" deletes the note.
  FixedDecay   one item per (topic, value); every item fades at the same rate unless
               mentioned again, and is forgotten after `lifetime` days of silence.
  ACTR         the ACT-R base-level learning equation (Anderson & Schooler 1991;
               Anderson et al. 2004), a standard cognitive-science model of human
               memory strength:   A = ln( sum_j (now - t_j)^(-d) )
               summed over every past mention t_j. Items below the retrieval
               threshold tau cannot be recalled. The strongest candidate wins.

Deliberately NOT included here: similarity search over text ("RAG"). The exam is
structured (no wording to compare), so it would be a strawman. It becomes a
baseline in step 6, when questions are real sentences.
"""
from __future__ import annotations

import math
from collections import OrderedDict
from typing import Dict, List, Optional, Tuple

from ..memory import MemorySystem, SeenObservation, SeenQuery, nearest_around
from ..world import volatility_label


class Log(MemorySystem):
    name = "log"

    def reset(self):
        self.items: List[SeenObservation] = []      # time-ordered
        self.budget = getattr(self, "budget", None)

    def observe(self, o):
        self.items.append(o)
        if self.budget is not None:
            while len(self.items) > self.budget:
                self.items.pop(0)                   # forget the oldest statement

    def answer(self, q):
        if q.kind in ("considered", "volatility"):
            said = [o.value for o in self.items if o.slot == q.slot and o.value is not None]
            if not said:
                return None
            if q.kind == "considered":
                return tuple(sorted(set(said)))            # everything written down
            switches = sum(1 for a, b in zip(said, said[1:]) if a != b)
            return volatility_label(switches)
        if q.kind == "context":
            anchor = next((o for o in self.items if o.slot == q.slot), None)
            return None if anchor is None else nearest_around(
                anchor.day, ((o.day, o.slot, o.value) for o in self.items), q.slot)
        day = q.at_day if q.at_day is not None else q.day
        for o in reversed(self.items):
            if o.slot == q.slot and o.value is not None and o.day <= day:
                return o.value
        return None

    def size(self):
        return len(self.items)


class Profile(MemorySystem):
    name = "profile"

    def reset(self):
        self.notes: "OrderedDict[str, str]" = OrderedDict()   # least recently updated first
        self.said: Dict[int, Tuple[str, str]] = {}             # statement id -> (slot, value)
        self.budget = getattr(self, "budget", None)

    def observe(self, o):
        if o.retracts is not None:
            slot, value = self.said.get(o.retracts, (None, None))
            if slot is not None and self.notes.get(slot) == value:
                del self.notes[slot]                # no history to fall back on
            return
        if o.value is None:
            return
        self.said[o.id] = (o.slot, o.value)
        self.notes.pop(o.slot, None)
        self.notes[o.slot] = o.value
        if self.budget is not None:
            while len(self.notes) > self.budget:
                self.notes.popitem(last=False)      # forget the least recently updated

    def answer(self, q):
        if q.kind == "context":
            return None                             # notes carry no dates
        if q.kind == "considered":
            return (self.notes[q.slot],) if q.slot in self.notes else None
        if q.kind == "volatility":
            return None                             # overwritten notes keep no record
        return self.notes.get(q.slot)               # no history: "past" gets today's value

    def size(self):
        return len(self.notes)


class _Chunk:
    """One remembered (topic, value) pair and every time it was mentioned."""
    __slots__ = ("slot", "value", "times")

    def __init__(self, slot, value):
        self.slot, self.value, self.times = slot, value, []


class _ChunkMemory(MemorySystem):
    """Shared machinery: chunks keyed by (slot, value); subclasses define strength."""

    def reset(self):
        self.chunks: Dict[Tuple[str, str], _Chunk] = {}
        self.now = 0.0
        self.budget = getattr(self, "budget", None)

    def strength(self, c: _Chunk, at: float) -> float:
        raise NotImplementedError

    def alive(self, c: _Chunk) -> bool:
        return True

    def advance(self, day):
        self.now = day
        night = int(day)
        if night != getattr(self, "_last_purge", None):     # forget faded items once a night
            self._last_purge = night
            for k in [k for k, c in self.chunks.items() if not self.alive(c)]:
                del self.chunks[k]

    def observe(self, o):
        self.now = o.day
        if o.value is None:
            return
        c = self.chunks.setdefault((o.slot, o.value), _Chunk(o.slot, o.value))
        c.times.append(o.day)
        if self.budget is not None:
            while len(self.chunks) > self.budget:
                weakest = min(self.chunks, key=lambda k: self.strength(self.chunks[k], self.now))
                del self.chunks[weakest]

    def conclusion(self, q):
        values = [c.value for c in self.chunks.values()
                  if c.slot == q.slot and self.recallable(c)]
        if not values:
            return None
        if q.kind == "considered":
            return tuple(sorted(values))
        return volatility_label(len(values) - 1)

    def context(self, q):
        anchor = next((c for c in self.chunks.values() if c.slot == q.slot), None)
        if anchor is None or not self.recallable(anchor):
            return None
        return nearest_around(anchor.times[0], ((c.times[0], c.slot, c.value)
                                                for c in self.chunks.values()
                                                if self.recallable(c)), q.slot)

    def recallable(self, c):
        return True

    def candidates(self, slot, before):
        return [c for c in self.chunks.values()
                if c.slot == slot and c.times and c.times[0] <= before]

    def size(self):
        return len(self.chunks)


class FixedDecay(_ChunkMemory):
    """Strength falls with time since the last mention, at one fixed rate for everything;
    an item is forgotten after `lifetime` days without being mentioned."""

    def __init__(self, lifetime: float = 60.0):
        self.lifetime = lifetime
        self.name = f"fixed_decay(L={lifetime:g})"

    def strength(self, c, at):
        last = max([t for t in c.times if t <= at], default=None)
        return -math.inf if last is None else -(at - last) / self.lifetime

    def alive(self, c):
        return self.now - c.times[-1] <= self.lifetime

    def answer(self, q):
        if q.kind == "context":
            return self.context(q)
        if q.kind in ("considered", "volatility"):
            return self.conclusion(q)
        at = q.at_day if q.at_day is not None else q.day
        cands = self.candidates(q.slot, at)
        if not cands:
            return None
        # the value mentioned most recently as of `at`
        return max(cands, key=lambda c: max(t for t in c.times if t <= at)).value


class ACTR(_ChunkMemory):
    """ACT-R base-level activation with a retrieval threshold."""

    def __init__(self, d: float = 0.5, tau: float = -2.0, min_age: float = 0.01):
        self.d, self.tau, self.min_age = d, tau, min_age
        self.name = f"act_r(d={d:g},tau={tau:g})"

    def strength(self, c, at):
        ages = [max(at - t, self.min_age) for t in c.times if t <= at]
        if not ages:
            return -math.inf
        return math.log(sum(a ** -self.d for a in ages))

    def alive(self, c):
        return self.strength(c, self.now) > self.tau

    def recallable(self, c):
        return self.strength(c, self.now) > self.tau

    def answer(self, q):
        if q.kind == "context":
            return self.context(q)
        if q.kind in ("considered", "volatility"):
            return self.conclusion(q)
        at = q.at_day if q.at_day is not None else q.day
        cands = [c for c in self.candidates(q.slot, at) if self.strength(c, self.now) > self.tau]
        if not cands:
            return None
        # competition: the most active chunk (as of the day asked about) is retrieved
        return max(cands, key=lambda c: self.strength(c, at)).value
