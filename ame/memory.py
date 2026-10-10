"""
The rulebook every memory system follows, so any system can be graded the same way.

A memory system is shown what the person says, one statement at a time and in time
order, and is asked questions along the way. It only ever receives *visible* copies:
the hidden ground truth (whether a statement was a real change, a misleading remark,
its true importance, whether a question is unanswerable) is stripped out first. That
makes it impossible for a system to cheat by peeking at the answer key.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from .world import Observation, Query


@dataclass(frozen=True)
class SeenObservation:
    """Exactly what a person said -- nothing a real listener couldn't know."""
    id: int
    day: float
    slot: str
    value: Optional[str]
    category: str
    text: str
    emotion: float
    remember_request: bool
    retracts: Optional[int]      # an explicit "forget what I said" points at a statement
    explicit_change: bool = False    # they SAY it's a change ("...instead of medicine")
    reason: Optional[str] = None     # why, if they said ("I loved the coding club")


@dataclass(frozen=True)
class SeenQuery:
    """A question as the memory system sees it. `kind` is one of
        current / past / episode  -- answer with a value (None = "I don't know")
        context                   -- "what else happened around the moment `slot`?"
        considered                -- "what has the person considered?" -> a set of values
        volatility                -- "how settled is it?" -> "stable" / "changed once" /
                                     "changes often"
        previous                  -- "what was it before the current one?" -> a value
        reason                    -- "why did it change?" -> the reason they gave
    Unanswerable questions look exactly like normal ones."""
    day: float
    kind: str
    slot: str
    at_day: Optional[float] = None


def visible(o: Observation) -> SeenObservation:
    return SeenObservation(o.id, o.day, o.slot, o.value, o.category, o.text, o.emotion,
                           o.remember_request, o.retracts)


def visible_query(q: Query) -> SeenQuery:
    kind = q.qtype
    if kind == "unknown":        # disguise: looks like any other question
        kind = "episode" if q.slot.startswith("episode:") else "current"
    return SeenQuery(q.day, kind, q.slot, q.at_day)


def nearest_around(anchor_day, stored, exclude, window=2.0):
    """Shared fair rule for context questions: the stored moment closest in time to the
    anchor (within `window` days). `stored` is an iterable of (day, slot, value)."""
    best = None
    for day, slot, value in stored:
        if slot == exclude or not slot.startswith("episode:"):
            continue
        gap = abs(day - anchor_day)
        if gap <= window and (best is None or gap < best[0]):
            best = (gap, value)
    return None if best is None else best[1]


class MemorySystem(ABC):
    """Subclass this. Four things to implement; `advance` is optional."""

    name = "memory"

    @abstractmethod
    def reset(self) -> None:
        """Forget everything -- called before each new life."""

    @abstractmethod
    def observe(self, obs: SeenObservation) -> None:
        """The person just said something."""

    @abstractmethod
    def answer(self, query: SeenQuery) -> Optional[str]:
        """Answer a question. Return None for "I don't know"."""

    @abstractmethod
    def size(self) -> int:
        """How many items are stored right now (the memory's cost)."""

    def advance(self, day: float) -> None:
        """Time has moved on to `day` (a hook for decay, sleep, consolidation...)."""

    def set_budget(self, budget: Optional[int]) -> None:
        """The most items this system may hold (None = unlimited). Systems that
        manage their memory should store it and stay under it."""
        self.budget = budget
