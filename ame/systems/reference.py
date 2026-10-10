"""Reference systems: not contenders, but sanity checks for the grader.

If the grader is right, Amnesic scores 0 on recall and 1 on honesty ("I don't know"),
and FirstImpression is badly out of date. The Oracle (in the tests) cheats with the
answer key and must score perfectly.
"""
from ..memory import MemorySystem


class Amnesic(MemorySystem):
    """Remembers nothing, always says "I don't know"."""
    name = "amnesic"

    def reset(self):
        pass

    def observe(self, obs):
        pass

    def answer(self, query):
        return None

    def size(self):
        return 0


class FirstImpression(MemorySystem):
    """Believes the first thing it hears about each topic, forever."""
    name = "first_impression"

    def reset(self):
        self.first = {}

    def observe(self, obs):
        if obs.value is not None:
            self.first.setdefault(obs.slot, obs.value)

    def answer(self, query):
        return self.first.get(query.slot)

    def size(self):
        return len(self.first)
