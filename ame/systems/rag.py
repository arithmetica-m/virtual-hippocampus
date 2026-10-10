"""
Similarity-search memory ("RAG") -- how most chatbot memory works today.

    store:   every sentence, with its meaning vector (pretrained all-MiniLM-L6-v2)
    ask:     turn the question into a sentence, find the k stored sentences most similar
             in meaning, and read the answer out of them (the most recent relevant one)

It uses the same meaning-aware reader as everything else in step 6, so the comparison
is about MEMORY design, not language skill. Like standard RAG it has no forgetting
policy (under a budget it drops the oldest sentences) and does not act on take-backs.
"""
from __future__ import annotations

from typing import List

import numpy as np

from ..language import TOPIC_WORDS
from ..memory import MemorySystem, nearest_around
from ..reader import embed
from ..world import volatility_label


class RAG(MemorySystem):
    def __init__(self, k: int = 5):
        self.k = k
        self.name = f"rag(k={k})"

    def reset(self):
        self.items: List = []          # SeenObservation, time-ordered
        self.vecs: List[np.ndarray] = []
        self.budget = getattr(self, "budget", None)

    def observe(self, o):
        self.items.append(o)
        self.vecs.append(embed([o.text])[0])
        if self.budget is not None:
            while len(self.items) > self.budget:
                self.items.pop(0)
                self.vecs.pop(0)

    def size(self):
        return len(self.items)

    def _retrieve(self, question: str, before: float, k: int):
        if not self.items:
            return []
        q = embed([question])[0]
        sims = np.array(self.vecs) @ q
        order = np.argsort(-sims)
        return [self.items[i] for i in order if self.items[i].day <= before][:k]

    def answer(self, q):
        if q.slot.startswith("episode:"):
            anchor = next((o for o in self.items if o.slot == q.slot), None)
            if q.kind == "context":
                return None if anchor is None else nearest_around(
                    anchor.day, ((o.day, o.slot, o.value) for o in self.items), q.slot)
            return None if anchor is None else anchor.value
        topic = TOPIC_WORDS.get(q.slot, [q.slot.replace("_", " ")])[0]
        before = q.at_day if q.at_day is not None else q.day
        k = self.k * 2 if q.kind in ("considered", "volatility") else self.k
        hits = [o for o in self._retrieve(f"What about {topic}?", before, k)
                if o.slot == q.slot and o.value is not None]
        if not hits:
            return None
        if q.kind == "considered":
            return tuple(sorted({o.value for o in hits}))
        if q.kind == "volatility":
            seq = [o.value for o in sorted(hits, key=lambda o: o.day)]
            return volatility_label(sum(1 for a, b in zip(seq, seq[1:]) if a != b))
        return max(hits, key=lambda o: o.day).value     # most recent relevant sentence
