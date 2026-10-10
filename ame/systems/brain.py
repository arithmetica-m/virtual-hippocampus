"""
Brain mode -- the engine with the forgetting healthy people show, plus a study/test API so the
classic memory experiments can be run on it the way they are run on people.

In AI mode (steps 1-8), an undamaged engine never loses what it stores: good for an assistant,
not how people work. Brain mode (docs/validation_plan.md, change log for why each part exists):

  * two strengths per memory -- New Theory of Disuse (Bjork & Bjork 1992):
      retrieval strength h: the hippocampus. Every study and every SUCCESSFUL retrieval lays
          down a new trace (multiple trace theory, Nadel & Moscovitch 1997); retrieval traces
          weigh more (Bjork 1975). Each trace fades as a power law of experienced time
          (Wixted & Ebbesen 1991): h = sum_k w_k (1 + dt_k / tau)^-beta.
      storage strength ctx: the cortical copy built by replay (step 7), which does not fade.
    Recall if  u <= ctx + h * (1 - damage).
  * experienced time: forgetting happens mostly through waking experience; time asleep
    (23:00-07:00) counts only `sleep_rate` (Jenkins & Dallenbach 1924; Ellenbogen et al. 2006).
  * emotion slows forgetting: beta * (1 - emotion_slowing * emotion) (amygdala binding,
    Yonelinas & Ritchey 2015).
  * learning is bigger when recall is harder: each event adds storage strength in proportion to
    (1 - current recallability) (Bjork & Bjork 1992); it runs through the hippocampus, so
    damage scales it by (1 - damage).
  * the ORDER of events needs the hippocampus (Fortin, Agster & Eichenbaum 2002): with damage d,
    a share d of choices between competing answers go to the STRONGER one rather than the
    newer one -- and retrieving an answer strengthens it, right or wrong (Baddeley & Wilson 1994).

With brain=False the class behaves exactly like the AI-mode engine.
"""
from __future__ import annotations

import bisect
import math
from typing import Optional

from ..memory import SeenObservation, SeenQuery
from .adaptive import _robustness
from .repair import Repaired

SLEEP_START, SLEEP_END = 23 / 24, 7 / 24        # 23:00 to 07:00


SLEEP_LEN = 1.0 - SLEEP_START + SLEEP_END


def _asleep_until(x: float) -> float:
    """Total time asleep from a fixed origin up to day x (closed form)."""
    m = math.floor(x - SLEEP_START)                 # the last night that started by x
    return m * SLEEP_LEN + min(SLEEP_LEN, x - (m + SLEEP_START))


def experienced(a: float, b: float, sleep_rate: float) -> float:
    """Experienced time between days a and b: time asleep counts only `sleep_rate`."""
    if b <= a:
        return 0.0
    asleep = _asleep_until(b) - _asleep_until(a)
    return (b - a) - (1.0 - sleep_rate) * asleep


class BrainMemory(Repaired):
    def __init__(self, brain: bool = True, tau: float = 0.5, beta_h: float = 0.5,
                 a_study: float = 0.3, a_test: float = 0.6, w_study: float = 1.0,
                 w_test: float = 1.5, sleep_rate: float = 0.1, emotion_slowing: float = 0.6,
                 direct: float = 0.0, psi: float = 0.001, psi_damage: float = 2.0,
                 fragile: float = 1 / 24, deficient: float = 0.8, implicit_life: float = 0.1,
                 produce_gain: float = 2.0, fluency_threshold: float = 0.5, **kw):
        kw.setdefault("consolidation", 0.0115)
        kw.setdefault("interference", 0.1)
        kw.setdefault("changepoint", True)
        kw.setdefault("reconsolidation", True)
        super().__init__(**kw)
        self.brain = brain
        self.tau, self.beta_h = tau, beta_h
        self.a_study, self.a_test = a_study, a_test      # storage gain per study / retrieval
        self.w_study, self.w_test = w_study, w_test      # weight of the trace each one lays down
        self.sleep_rate = sleep_rate
        self.emotion_slowing = emotion_slowing
        self.direct = direct                             # cortical learning bypassing the hippocampus
        self.psi, self.psi_damage = psi, psi_damage      # retroactive interference per new memory
        self.fragile = fragile                           # how long a new trace stays fragile (days)
        self.deficient = deficient                       # round 4: fresh memories -> weaker new trace
        self.implicit_life = implicit_life               # round 4: how long priming lasts (days)
        self.produce_gain = produce_gain                 # producing an answer primes it more
        self.fluency_threshold = fluency_threshold

    def reset(self):
        super().reset()
        self.btraces = {}                                # belief entry -> traces
        self.enc_times = []                              # when each new memory was encoded
        self.fluency = {}                                # (slot, value) -> [(time, amount)]

    # ------------------------------------------------------------------ strengths
    def _h(self, traces, emotion: float) -> float:
        """Each trace is an independent chance of recall (more traces help, with diminishing
        returns). A trace is weakened by every new memory encoded while it was still fragile."""
        beta = self.beta_h * (1.0 - self.emotion_slowing * emotion)
        vuln = self.psi * (1.0 + self.psi_damage * self.damage)
        miss = 1.0
        for t, w in traces:
            n = bisect.bisect_right(self.enc_times, t + self.fragile) - bisect.bisect_right(self.enc_times, t)
            f = w * (1.0 - vuln) ** n * (1.0 + experienced(t, self.now, self.sleep_rate) / self.tau) ** (-beta)
            miss *= 1.0 - min(f, 1.0)
        return 1.0 - miss

    def _recall_strength(self, ctx, traces, emotion) -> float:
        return ctx + self._h(traces, emotion) * (1.0 - self.damage)

    def _traces(self, tr):
        if not hasattr(tr, "traces"):
            tr.traces = [(tr.day, self.w_study)]
        return tr.traces

    def _ok_trace(self, tr) -> bool:
        if not self.brain:
            return super()._ok_trace(tr)
        return tr is not None and tr.u <= self._recall_strength(tr.ctx, self._traces(tr), tr.phi[1])

    def _btr(self, t, key):
        return self.btraces.setdefault((t.first_day, key), [(key[0], self.w_study)])

    def _ok_belief(self, t, key) -> bool:
        if not self.brain:
            return super()._ok_belief(t, key)
        c = self._cons(t, key)
        return c[1] <= self._recall_strength(c[0], self._btr(t, key), 0.2)

    # ------------------------------------------------------------------ learning events
    def _event(self, ctx, traces, emotion, a, w) -> float:
        """One study / successful retrieval: storage gain (bigger when recall is harder),
        plus a new hippocampal trace."""
        r = min(1.0, self._recall_strength(ctx, traces, emotion))
        step = a * (1.0 - self.damage) * (1.0 - r) * (1.0 - ctx)
        step += self.direct * (1.0 - ctx - step)
        self._day_sq += step * step                      # learning interferes (step 7b)
        # deficient processing: a memory that is still fresh gets a weaker new trace
        traces.append((self.now, w * (1.0 - self.deficient * self._h(traces, emotion))))
        return ctx + step

    # ------------------------------------------------------------------ implicit system
    def _prime(self, slot, value, amount=1.0):
        """Implicit fluency: spared by hippocampal damage; produced answers count more."""
        if self.brain and value is not None:
            self.fluency.setdefault((slot, value), []).append((self.now, amount))

    def _fluent(self, slot, value) -> float:
        return sum(a * math.exp(-(self.now - t) / self.implicit_life)
                   for t, a in self.fluency.get((slot, value), ()))

    def observe(self, o):
        super().observe(o)
        if o.value is not None and o.retracts is None:
            self._prime(o.slot, o.value, 1.0)            # perceiving primes it

    def complete(self, slot, candidates):
        """Word completion: say the first answer that comes to mind (implicit only)."""
        if not candidates:
            return None
        best = max(candidates, key=lambda v: self._fluent(slot, v))
        return best if self._fluent(slot, best) >= self.fluency_threshold else None

    def _rehearse_trace(self, tr):                       # after a SUCCESSFUL retrieval
        if not self.brain:
            return super()._rehearse_trace(tr)
        tr.ctx = self._event(tr.ctx, self._traces(tr), tr.phi[1], self.a_test, self.w_test)

    def _rehearse_belief(self, t, key, nights):
        if not self.brain:
            return super()._rehearse_belief(t, key, nights)
        # the parent calls this for a repeated statement (repeat_replay) = a re-study,
        # and for a successful retrieval (retrieval_replay) = a test
        test = nights == self.retrieval_replay
        c = self._cons(t, key)
        c[0] = self._event(c[0], self._btr(t, key), 0.2,
                           self.a_test if test else self.a_study, self.w_test if test else self.w_study)

    # ------------------------------------------------------------------ choosing an answer
    def answer(self, q: SeenQuery):
        if not (self.brain and q.kind == "current" and not q.slot.startswith("episode:")):
            return super().answer(q)
        a = self._brain_current(q)
        if self.r4 and q.slot in self.notebook:            # the notebook holds the CURRENT value
            return self.notebook[q.slot][1]               # (bug fix: this path skipped it before)
        return a

    def _brain_current(self, q: SeenQuery):
        t = self.topics.get(q.slot)
        if t is None:
            return None
        hist = self._recallable_history(t)
        if not hist:
            # nothing recalled consciously: the most fluent answer may still come to mind
            fluent = self.complete(q.slot, list(dict.fromkeys(v for _, v in t.history)))
            self._prime(q.slot, fluent, self.produce_gain)
            return fluent
        pick = hist[-1]                                  # order intact: the newest answer
        if len(hist) > 1 and _robustness("order", q.slot, round(q.day, 4)) < self.damage:
            # order lost (hippocampal damage): the answer that comes to mind most easily wins
            pick = max(hist, key=lambda k: (self._fluent(q.slot, k[1]),
                                            self._recall_strength(self._cons(t, k)[0],
                                                                  self._btr(t, k), 0.2)))
        self._rehearse_belief(t, pick, self.retrieval_replay)    # retrieving strengthens it
        self._prime(q.slot, pick[1], self.produce_gain)          # ... and primes it
        return pick[1]

    # ------------------------------------------------------------------ lab API
    def study(self, slot: str, value: str, day: float, emotion: float = 0.2):
        """Present an item (a one-off event to remember). Re-presenting it is a re-study."""
        self.advance(day)
        bisect.insort(self.enc_times, day)               # new learning (interferes with fragile traces)
        self._prime(slot, value, 1.0)
        tr = self._find(slot)
        if tr is None:
            self.observe(SeenObservation(len(self.prio_seen), day, slot, value, "episode", "",
                                         emotion, False, None))
            tr = self._find(slot)
            if tr is not None:
                tr.traces = [(day, self.w_study)]
        elif self.brain:
            tr.ctx = self._event(tr.ctx, self._traces(tr), tr.phi[1], self.a_study, self.w_study)
        return tr

    def test(self, slot: str, day: float, feedback: Optional[str] = None):
        """Ask for an item. A successful retrieval strengthens it; with feedback, a failure is
        followed by re-presenting the answer (a re-study)."""
        self.advance(day)
        answer = self.answer(SeenQuery(day, "episode", slot))
        self._prime(slot, answer, self.produce_gain)
        if answer is None and feedback is not None:
            self.study(slot, feedback, day)
        return answer
