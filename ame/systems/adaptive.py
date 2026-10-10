"""
Step 4 -- the Adaptive Memory Engine.

One system, built from switchable mechanisms, each taken from memory research
(see docs/neuroscience.md for the findings and sources). Versions are just
settings of the switches, and an ablation turns a single switch off.

    v1  two memory systems + nightly consolidation      (complementary learning systems)
    v2  + change detection with learned volatility       (latent causes; Behrens 2007)
        + reconsolidation                                (Nader 2000; Sevenster 2013)
    v3  + emotional tagging: strength set at encoding     (McGaugh 2004)
        + sleep triage: weak traces not consolidated     (Stickgold & Walker 2013)
    v4  + retroactive tagging: an emotional moment lends  (Frey & Morris 1997;
          strength to ordinary moments around it, and      Dunsmoor et al. 2015)
          links them, so recalling it brings them back   (Howard & Kahana 2002; Talmi 2019)
    v5  + transformation: when an old belief must be      (Winocur & Moscovitch 2011)
          forgotten, its detail is folded into a compact
          per-topic summary ("considered medicine; changed 2x") instead of deleted

  learn=True (step 5) -- the engine keeps learning about THIS person while it runs:
      * what deserves keeping: every question is evidence of what gets needed; the
        weights that turn cues (emotion, "remember this") into strength are updated
        online                        (Anderson & Schooler 1991; Shohamy & Adcock 2010)
      * retrieval strengthens: a memory that is asked about is refreshed
                                      (Roediger & Karpicke 2006)
      * how much to trust statements: the noise rate eps is estimated from how often
        contradicting statements turn out to be blips
                                      (acetylcholine ~ expected uncertainty:
                                       Yu & Dayan 2005; Doya 2002)
    It never sees answers -- only which memories get asked about.

  adaptive=True (step 5b) -- learning at the right rate for this person:
      * arbitration by reliability: the built-in rule and the learned rule each keep a
        running score of how well they predicted what got asked about; whichever is more
        reliable for THIS person gets more say (Daw, Niv & Dayan 2005; Lee, Shimojo &
        O'Doherty 2014)
      * surprise-driven learning rate: learn fast while predictions keep failing, slow
        down once they succeed (Pearce & Hall 1980)
      * familiarity traces: a forgotten moment leaves a content-free record of its cues
        (no description -- "I know I knew something"). Being asked about it cannot be
        answered, but it is the strongest lesson: "I threw away something that mattered,
        and it looked like this". Without it, learning suffers survivorship bias -- it only
        ever learns from memories it kept (recollection vs familiarity: Yonelinas 2002)
      * one currency -- probability of being needed: each night (offline, as in sleep) the
        need model is refitted on EVERYTHING encountered, kept or forgotten, and whether it
        was ever asked about. That estimates real probabilities (not just a ranking), so an
        event's strength can be compared fairly with an old belief's
        (need probability: Anderson & Schooler 1991; offline consolidation: Diekelmann &
        Born 2010). Old BELIEFS are put on the same scale: each superseded belief is an item
        too, labelled by whether the person later asked about that time, so events and
        beliefs compete for space on one common currency.

Storage (everything counted against the budget):
    buffer     today's episodic traces, awaiting consolidation   (hippocampus-like)
    episodes   consolidated one-off moments                      (long-term episodic)
    topics     one belief record per topic; each entry in its     (neocortex-like)
               history of values counts as one item
"""
from __future__ import annotations

import math
import hashlib

import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..memory import MemorySystem, SeenObservation, SeenQuery, nearest_around
from ..world import volatility_label


def _robustness(*key) -> float:
    """A memory's fixed robustness, 0..1, derived from the memory itself -- the same memory
    always gets the same draw, different memories (and different lives) independent ones.
    (A shared random stream would give the k-th memory of EVERY life the same draw.)"""
    return int.from_bytes(hashlib.blake2b(repr(key).encode(), digest_size=8).digest(), "big") / 2 ** 64


@dataclass
class Topic:
    """Semantic memory for one topic: current belief plus its history."""
    first_day: float
    history: List[Tuple[float, str]] = field(default_factory=list)   # (from_day, value)
    post: Dict[str, float] = field(default_factory=dict)             # P(current value)
    last_day: float = 0.0
    n_changes: int = 0
    since: Dict[str, float] = field(default_factory=dict)            # candidate run starts
    snapshot: Optional[tuple] = None     # state before the last surprise (for reconsolidation)
    gist: set = field(default_factory=set)   # v5: values once held whose details have faded
    last_used: float = -1.0              # step 5: history last retrieved (testing effect)
    why: Dict[str, str] = field(default_factory=dict)        # value -> the reason they gave
    why_day: Dict[str, float] = field(default_factory=dict)  # when that reason was given
    cons: Dict[tuple, list] = field(default_factory=dict)  # (from_day, value) -> [ctx, u]  (step 7)
    held_gone: Dict[str, float] = field(default_factory=dict)  # days held, of forgotten history

    def held(self, value: str, now: float) -> float:
        """How many days this value was the belief, in total (long-held beliefs are kept
        longer and are more likely to come back)."""
        days = self.held_gone.get(value, 0.0)
        for i, (start, v) in enumerate(self.history):
            if v == value:
                end = self.history[i + 1][0] if i + 1 < len(self.history) else now
                days += max(end - start, 0.0)
        return days

    @property
    def current(self) -> Optional[str]:
        return self.history[-1][1] if self.history else None

    def value_at(self, day: float) -> Optional[str]:
        value = None
        for start, v in self.history:
            if start <= day:
                value = v
        return value


@dataclass
class Trace:
    """An episodic memory of a one-off moment."""
    day: float
    slot: str
    value: str
    tag: float = 0.0            # encoding strength (used from v3 on)
    links: List[str] = field(default_factory=list)   # neighbours bound to this moment (v4)
    phi: tuple = ()             # cues seen at encoding: (1, emotion, remember)   (step 5)
    bonus: float = 0.0          # strength lent by nearby emotional moments      (step 5)
    last_used: float = -1.0     # last time it was retrieved (testing effect)    (step 5)
    ctx: float = 0.0            # cortical copy built by replay, 0..1               (step 7)
    u: float = 0.0              # fixed robustness draw: recallable if u <= ctx + 1 - damage


class AdaptiveMemory(MemorySystem):
    def __init__(self, changepoint: bool = False, reconsolidation: bool = False,
                 tagging: bool = False, triage: bool = False, retro: bool = False,
                 anchor_threshold: float = 0.7, retro_gain: float = 0.5, retro_window: float = 2.0,
                 gist: bool = False, learn: bool = False, learn_rate: float = 0.1,
                 w0: tuple = (-2.0, 2.0, 3.0), eps_prior_n: float = 50.0,
                 prior_strength: float = 20.0, learn_need: Optional[bool] = None,
                 learn_noise: Optional[bool] = None, adaptive: bool = False,
                 reliability_rate: float = 0.05, arbitration_sharpness: float = 30.0,
                 lr_min: float = 0.02, lr_max: float = 0.6,
                 eps: float = 0.1, prior_rate: float = 1.0 / 365, prior_days: float = 365.0,
                 revert_window: float = 14.0, beta: float = 6.0, remember_bonus: float = 1.0,
                 decay: float = 0.5, history_strength: float = 3.0, triage_threshold: float = 0.4,
                 explicit_h: float = 0.9, tenure: float = 0.0, recovery: float = 0.0,
                 consolidation: Optional[float] = None, replay_emotion: float = 1.0,
                 repeat_replay: float = 3.0, retrieval_replay: float = 1.0,
                 interference: float = 0.0,
                 name: Optional[str] = None):
        self.changepoint = changepoint
        self.reconsolidation = reconsolidation
        self.tagging = tagging                      # strength-based forgetting (else oldest-first)
        self.triage = triage                        # nightly: drop weakly tagged traces
        self.retro = retro                          # emotional moments strengthen neighbours
        self.anchor_threshold = anchor_threshold    # tag needed to act as an anchor
        self.retro_gain = retro_gain                # share of the anchor's tag lent to neighbours
        self.retro_window = retro_window            # days either side (tag-and-capture window)
        self.use_gist = gist                        # fold forgotten beliefs into a summary
        self.learn = learn                          # keep learning about this person (step 5)
        self.learn_need = learn if learn_need is None else learn_need      # what gets needed
        self.learn_noise = learn if learn_noise is None else learn_noise   # how noisy they are
        self.learn_rate = learn_rate
        self.w0 = tuple(w0)                         # starting weights for (1, emotion, remember)
        self.eps_prior_n = eps_prior_n              # how many statements the prior eps is worth
        self.prior_strength = prior_strength        # how many retrievals the built-in rule is worth
        self.adaptive = adaptive                    # step 5b: arbitration + surprise-driven rate
        self.reliability_rate = reliability_rate    # how fast reliability scores follow results
        self.arbitration_sharpness = arbitration_sharpness
        self.lr_min, self.lr_max = lr_min, lr_max
        self.beta = beta                            # how much the emotional tag adds to strength
        self.remember_bonus = remember_bonus        # extra tag for "please remember this"
        self.decay = decay                          # power-law forgetting (as in ACT-R)
        self.history_strength = history_strength    # base strength of superseded beliefs
        self.triage_threshold = triage_threshold
        self.eps = eps                      # assumed share of misleading statements
        self.prior_rate = prior_rate        # prior changes per day, before any evidence
        self.prior_days = prior_days        # how many days of evidence the prior is worth
        self.revert_window = revert_window
        self.explicit_h = explicit_h        # P(change) when the person SAYS it is a change
        self.tenure = tenure                # step 6e: long-held beliefs resist forgetting
        self.recovery = recovery            # step 6e: share of a jump that goes back to old values
        # step 7: gradual systems consolidation (None = off: the engine as before)
        self.consolidation = consolidation  # kappa: share of the remaining gap replay closes per night
        self.replay_emotion = replay_emotion  # emotional / flagged memories are replayed more
        self.repeat_replay = repeat_replay  # a repeated belief counts as this many nights of replay
        self.retrieval_replay = retrieval_replay  # a retrieval counts as this many nights of replay
        self.interference = interference    # step 7b: cortical erosion per unit of squared learning
        self.name = name or "adaptive"

    # ------------------------------------------------------------------ lifecycle
    def reset(self):
        self.topics: Dict[str, Topic] = {}
        self.buffer: List[Trace] = []
        self.episodes: Dict[str, Trace] = {}
        self.last_sleep = None
        self.now = 0.0
        self.budget = getattr(self, "budget", None)
        self.w = np.array(self.w0, float)           # learned: which cues predict being needed
        self.n_retrievals = 0                       # evidence gathered so far
        self._scale = 1.0
        self.rel_builtin = 0.6                      # step 5b: running reliability of each rule;
        self.rel_learned = 0.5                      # the learned rule must earn trust
        self.surprise = 0.5                         # running rate of the learned rule's errors
        self.familiar: Dict[str, tuple] = {}        # forgotten moments: cues only, no content
        self.w_cal = None                           # nightly-calibrated need model (adaptive)
        self.beliefs: Dict[tuple, bool] = {}        # (slot, from_day) -> ever asked about?
        self.asked: set = set()                     # moments the person has asked about
        self.n_statements = 0                       # learned: how noisy this person is
        self.n_blips = 0
        self.rng = np.random.default_rng(0)
        self.damage = 0.0                           # step 7: hippocampal damage, 0..1
        self._day_sq = 0.0                          # step 7b: squared cortical learning since last night

    def advance(self, day):
        self.now = max(self.now, day)
        night = math.floor(day)
        if self.last_sleep is None:
            self.last_sleep = night
        elif night > self.last_sleep:
            self.sleep()
            self.last_sleep = night

    def sleep(self):
        """Nightly consolidation: move the day's episodic traces into long-term memory.
        With triage, only traces tagged above threshold are consolidated; the rest fade."""
        if self.adaptive and self.learn_need:
            self._refit_need()
        if self.consolidation is not None:
            self._replay()
        for tr in self.buffer:
            if not self.triage or self._tag(tr) >= self.triage_threshold:
                self.episodes[tr.slot] = tr
            else:
                self._remember_cues(tr)
        self.buffer = []

    # ------------------------------------------------------------------ consolidation (step 7)
    def _replay_gain(self, nights: float, extra: float = 0.0) -> float:
        """Share of the gap to a full cortical copy that `nights` of replay close. Replay
        needs the hippocampus, so damage slows it (Alvarez & Squire 1994)."""
        rate = min(self.consolidation * (1.0 - self.damage) * (1.0 + extra), 1.0)
        return 1.0 - (1.0 - rate) ** nights

    def _replay(self):
        """Nightly replay: every memory's cortical copy grows a little; emotional and
        flagged memories are replayed more (McGaugh 2004).

        Catastrophic interference (step 7b): the cortex is one shared store, so learning
        anything changes what the others rest on. A well-learned memory sits at a minimum
        of its own error, so a change of size s raises that error ~ s^2 (no first-order
        term at a minimum). The night's total squared learning S therefore erodes every
        cortical copy by a factor (1 - interference * S). Many small steps (slow,
        interleaved learning) do far less harm than one big step -- the reason the brain
        consolidates slowly (McClelland, McNaughton & O'Reilly 1995)."""
        cells = []
        for tr in list(self.buffer) + list(self.episodes.values()):
            g = self._replay_gain(1.0, self._trace_extra(tr))
            step = g * (1.0 - tr.ctx)
            tr.ctx += step
            self._day_sq += step * step
            cells.append(tr)
        for t in self.topics.values():
            for key in t.history:
                c = self._cons(t, key)
                step = self._replay_gain(1.0, self._belief_extra(t, key)) * (1.0 - c[0])
                c[0] += step
                self._day_sq += step * step
                cells.append(c)
        if self.interference and self._day_sq > 0:
            keep = max(0.0, 1.0 - self.interference * self._day_sq)
            for cell in cells:
                if isinstance(cell, list):
                    cell[0] *= keep
                else:
                    cell.ctx *= keep
        self._day_sq = 0.0

    def _trace_extra(self, tr) -> float:
        """Extra replay a trace gets beyond the baseline (hook for step-8 repairs)."""
        return self.replay_emotion * max(self._tag_raw(tr), 0.0)

    def _belief_extra(self, t, key) -> float:
        return 0.0

    def _tag_raw(self, tr) -> float:
        return tr.tag                       # emotion + "remember this", as encoded

    def _cons(self, t: "Topic", key) -> list:
        c = t.cons.get(key)
        if c is None:
            c = t.cons[key] = [0.0, _robustness(t.first_day, *key)]
        return c

    def _ok(self, ctx: float, u: float) -> bool:
        """Can this memory be recalled? Its hippocampal link (weakened by damage) plus its
        cortical copy must reach its robustness draw. Undamaged: always."""
        return self.consolidation is None or u <= ctx + (1.0 - self.damage)

    def _ok_trace(self, tr) -> bool:
        return tr is not None and self._ok(tr.ctx, tr.u)

    def _ok_belief(self, t: "Topic", key) -> bool:
        return self.consolidation is None or self._ok(*self._cons(t, key))

    def _rehearse_trace(self, tr):
        if self.consolidation is not None and self.retrieval_replay:
            step = self._replay_gain(self.retrieval_replay) * (1.0 - tr.ctx)
            tr.ctx += step
            self._day_sq += step * step         # this learning interferes too (applied at night)

    def _rehearse_belief(self, t, key, nights):
        if self.consolidation is not None and nights:
            c = self._cons(t, key)
            step = self._replay_gain(nights) * (1.0 - c[0])
            c[0] += step
            self._day_sq += step * step

    def _recallable_history(self, t: "Topic"):
        return [(d, v) for d, v in t.history if self._ok_belief(t, (d, v))]

    def _refit_need(self, steps: int = 8, l2: float = 1.0):
        """Nightly: fit P(asked about | cues) on every moment encountered (kept or
        forgotten), pulled toward the built-in weights by an L2 prior. Newton steps on a
        regularised logistic regression -- small data, so this is quick."""
        items = [(t.slot, t.phi) for t in list(self.episodes.values()) + self.buffer if t.phi]
        items += list(self.familiar.items())
        if len(items) < 20 or sum(1 for s, _ in items if s in self.asked) < 5:
            return
        X = [tuple(p) + (0.0,) for _, p in items]                      # events
        y = [1.0 if s in self.asked else 0.0 for s, _ in items]
        X += [(1.0, 0.0, 0.0, 1.0)] * len(self.beliefs)                  # superseded beliefs
        y += [1.0 if asked else 0.0 for asked in self.beliefs.values()]
        X, y = np.array(X, float), np.array(y, float)
        w0 = np.array(tuple(self.w0) + (self._belief_prior(),), float)
        w = self.w_cal.copy() if self.w_cal is not None else w0.copy()
        for _ in range(steps):
            p = 1.0 / (1.0 + np.exp(-(X @ w)))
            g = X.T @ (p - y) + l2 * (w - w0)
            H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(len(w))
            w -= np.linalg.solve(H, g)
        self.w_cal = w

    def _belief_prior(self) -> float:
        """Prior weight of the 'belief' cue, chosen so the starting belief strength equals
        the built-in `history_strength` on the same probability scale."""
        p = min(max(self.history_strength / (self.beta * (1.0 + self.remember_bonus)), 1e-3), 0.999)
        return math.log(p / (1 - p)) - self.w0[0]

    def _belief_base(self) -> float:
        """Strength base of a superseded belief: built-in, or (adaptive, once calibrated)
        its learned probability of being needed, on the same scale as events."""
        if not (self.adaptive and self.learn_need and self.w_cal is not None):
            return self.history_strength
        p = 1.0 / (1.0 + math.exp(-float(self.w_cal[0] + self.w_cal[3])))
        learned = self.beta * (1.0 + self.remember_bonus) * p
        a = self._trust()
        return (1 - a) * self.history_strength + a * learned

    def _note_belief(self, slot, from_day):
        if self.adaptive and self.learn_need:
            self.beliefs.setdefault((slot, from_day), False)

    # ------------------------------------------------------------------ learning (step 5)
    def _tag(self, tr: "Trace") -> float:
        """Encoding strength.

        Fixed rule (built in, like the amygdala's inborn response): emotion + request bonus.
        Learning: starts FROM the built-in rule and shifts toward what experience shows --
        the learned probability that a memory with these cues gets needed -- in proportion
        to the evidence gathered (a prior worth `prior_strength` retrievals)."""
        if not self.learn_need:
            return tr.tag
        built_in = self._built_in(tr)
        if self.adaptive and self.w_cal is not None:
            # common currency: calibrated probability of being needed (no re-scaling --
            # it may lower ALL events if this person's events are rarely needed)
            p = 1.0 / (1.0 + math.exp(-float(self.w_cal[:3] @ np.array(tr.phi))))
            learned = (1.0 + self.remember_bonus) * p
        else:
            learned = self._scale * self._p_need(tr)   # re-ranks events, same average level
        return (1 - self._trust()) * built_in + self._trust() * learned + tr.bonus

    def _trust(self) -> float:
        """How much say the learned rule gets. Default: grows with evidence gathered.
        Adaptive: arbitration -- whichever rule has been predicting better for this person
        (a softmax of their running reliabilities) gets the say."""
        if self.adaptive:
            d = self.rel_learned - self.rel_builtin
            return 1.0 / (1.0 + math.exp(-self.arbitration_sharpness * d))
        return self.n_retrievals / (self.n_retrievals + self.prior_strength)

    def _built_in(self, tr):
        return self._built_in_phi(tr.phi)

    def _p_need(self, tr):
        return self._p_need_phi(tr.phi)

    def _built_in_phi(self, phi):
        return phi[1] + (self.remember_bonus if phi[2] else 0.0)

    def _p_need_phi(self, phi):
        return 1.0 / (1.0 + math.exp(-float(self.w @ np.array(phi))))

    def _rescale(self):
        """Learning may change which events rank higher, but not how strong events are
        overall relative to beliefs: keep the learned tags' average equal to the built-in's."""
        stored = list(self.episodes.values()) + self.buffer
        if stored:
            p = sum(self._p_need(t) for t in stored)
            self._scale = sum(self._built_in(t) for t in stored) / p if p > 0 else 1.0

    def _eps(self) -> float:
        if not self.learn_noise:
            return self.eps
        return (self.n_blips + self.eps * self.eps_prior_n) / (self.n_statements + self.eps_prior_n)

    def _remember_cues(self, tr: "Trace"):
        """Forgetting a moment keeps only a content-free familiarity record of its cues."""
        if self.learn_need and tr.phi:
            self.familiar[tr.slot] = tr.phi
            if len(self.familiar) > 500:                       # bounded, oldest go first
                self.familiar.pop(next(iter(self.familiar)))

    def _learn_from_miss(self, slot: str):
        """Asked about a moment that was forgotten: the clearest lesson there is."""
        phi = self.familiar.get(slot)
        if phi is not None:
            self._learn(phi, slot)

    def _learn_from_retrieval(self, tr: "Trace"):
        """Asked about a moment still in memory: refresh it and learn from its cues."""
        tr.last_used = self.now
        self._learn(tr.phi, tr.slot)

    def _learn(self, pos_phi, pos_slot):
        """One learning step: the asked-about cues against those of a random moment never
        asked about -- drawn from EVERYTHING encountered (kept or forgotten), so learning
        is not biased toward what the current rule already chose to keep."""
        self.n_retrievals += 1
        self.asked.add(pos_slot)
        pool = [t.phi for t in list(self.episodes.values()) + self.buffer
                if t.slot not in self.asked and t.phi]
        pool += [p for s, p in self.familiar.items() if s not in self.asked]
        neg_phi = pool[self.rng.integers(len(pool))] if pool else None
        lr = self.learn_rate
        if self.adaptive and neg_phi is not None:
            def hit(a, b):
                return 1.0 if a > b else 0.5 if a == b else 0.0
            ok_b = hit(self._built_in_phi(pos_phi), self._built_in_phi(neg_phi))
            wl = self.w_cal[:3] if self.w_cal is not None else self.w
            ok_l = hit(float(wl @ np.array(pos_phi)), float(wl @ np.array(neg_phi)))
            r = self.reliability_rate
            self.rel_builtin += r * (ok_b - self.rel_builtin)
            self.rel_learned += r * (ok_l - self.rel_learned)
            self.surprise += r * ((1.0 - ok_l) - self.surprise)
            lr = self.lr_min + (self.lr_max - self.lr_min) * self.surprise
        for phi, target in [(pos_phi, 1.0)] + ([(neg_phi, 0.0)] if neg_phi is not None else []):
            phi = np.array(phi)
            p = 1.0 / (1.0 + math.exp(-float(self.w @ phi)))
            step = lr * (target - p) * phi
            step[0] = 0.0                      # learn which cues matter, not the base rate
            self.w += step
        self._rescale()

    def _old_learn_from_retrieval(self, tr: "Trace"):
        """The person asked about this memory: evidence that memories like it get needed.
        One step of online logistic regression, contrasted with a random memory that has
        never been asked about. The retrieved memory is also refreshed (testing effect)."""
        tr.last_used = self.now
        self.n_retrievals += 1
        stored = [t for t in list(self.episodes.values()) + self.buffer
                  if t is not tr and t.last_used < 0]
        neg = stored[self.rng.integers(len(stored))] if stored else None
        lr = self.learn_rate
        if self.adaptive and neg is not None:
            # score both rules on this event: did each rank the asked memory above the other?
            def hit(a, b):
                return 1.0 if a > b else 0.5 if a == b else 0.0
            ok_b = hit(self._built_in(tr), self._built_in(neg))
            ok_l = hit(self._p_need(tr), self._p_need(neg))
            r = self.reliability_rate
            self.rel_builtin += r * (ok_b - self.rel_builtin)
            self.rel_learned += r * (ok_l - self.rel_learned)
            self.surprise += r * ((1.0 - ok_l) - self.surprise)
            # Pearce-Hall: learn fast while the learned rule keeps getting it wrong
            lr = self.lr_min + (self.lr_max - self.lr_min) * self.surprise
        for x, target in [(tr, 1.0)] + ([(neg, 0.0)] if neg is not None else []):
            phi = np.array(x.phi)
            p = 1.0 / (1.0 + math.exp(-float(self.w @ phi)))
            # learn only WHICH cues predict being needed (the slopes). The intercept -- how
            # often memories get needed at all -- is not learnable from a 1-to-1 comparison
            # of asked vs not-asked memories, so it stays at its prior value.
            step = lr * (target - p) * phi
            step[0] = 0.0
            self.w += step
        self._rescale()

    # ------------------------------------------------------------------ encoding
    def observe(self, o: SeenObservation):
        if o.retracts is not None:
            if self.reconsolidation:
                self._reconsolidate(o.slot, o.day)
            return
        self.now = max(self.now, o.day)
        if self.last_sleep is None:              # start the nightly clock on first contact
            self.last_sleep = math.floor(o.day)
        if o.value is None:
            return
        if o.category == "episode":
            tag = o.emotion + (self.remember_bonus if o.remember_request else 0.0)
            tr = Trace(o.day, o.slot, o.value, tag,
                       phi=(1.0, o.emotion, 1.0 if o.remember_request else 0.0),
                       u=_robustness(o.slot, o.day, o.value) if self.consolidation is not None else 0.0)
            if self.retro:
                self._capture(tr)
            self.buffer.append(tr)
        else:
            before = self.topics.get(o.slot)
            was_current = before is not None and before.current == o.value
            if self.changepoint:
                self._update_changepoint(o.slot, o.value, o.day, o.explicit_change)
            else:
                self._update_latest(o.slot, o.value, o.day)
            if o.reason and o.slot in self.topics:
                self._note_reason(self.topics[o.slot], o.value, o.reason, o.day, was_current)
        self._enforce_budget()

    def _note_reason(self, t: Topic, value, reason, day, was_current):
        """Keep the reason given AT a change ("...the coding club made me realise...").
        A later remark while the value is already held ("I started a Python course") only
        fills in a reason if there is none for this stint -- it doesn't overwrite the why."""
        stint = max((d for d, v in t.history if v == value), default=day)
        old = t.why_day.get(value)
        if not was_current or value not in t.why or old < stint:
            t.why[value] = reason
            t.why_day[value] = day

    def _capture(self, new: Trace):
        """Synaptic tagging and capture, in both directions: a strong moment lends part of
        its tag to ordinary moments within the window, and they become linked to it."""
        field_ = "bonus" if self.learn_need else "tag"
        new_tag = self._tag(new)
        for tr in list(self.buffer) + list(self.episodes.values()):
            if abs(tr.day - new.day) > self.retro_window:
                continue
            old_tag = self._tag(tr)
            if new_tag >= self.anchor_threshold and old_tag < new_tag:     # new anchor -> past
                setattr(tr, field_, getattr(tr, field_) + self.retro_gain * new_tag)
                new.links.append(tr.slot)
            elif old_tag >= self.anchor_threshold and new_tag < old_tag:   # past anchor -> new
                setattr(new, field_, getattr(new, field_) + self.retro_gain * old_tag)
                tr.links.append(new.slot)

    def _update_latest(self, slot, value, day):
        """v1 belief rule: the latest statement wins, but old values are kept as history."""
        t = self.topics.get(slot)
        if t is None:
            self.topics[slot] = Topic(first_day=day, history=[(day, value)], last_day=day)
            return
        if value != t.current:
            self._note_belief(slot, t.history[-1][0])
            t.history.append((day, value))
            t.n_changes += 1
        t.last_day = day

    def _update_changepoint(self, slot, value, day, explicit: bool = False):
        """v2 belief rule: Bayesian change detection.

        Hidden state = the topic's true current value, which occasionally jumps. Between
        statements, a jump happens with probability h = 1 - exp(-rate * dt), where `rate`
        is this topic's volatility learned from its own past changes. Each statement is
        assumed misleading with probability eps. Evidence, not sheer repetition, decides.

        Step 6e:
          * explicit -- the person SAYS the old value no longer holds ("...instead of
            medicine"). That is a direct signal that the world changed (unexpected uncertainty,
            Yu & Dayan 2005), so the jump probability is raised to `explicit_h` for this
            statement and one clear statement is enough.
          * recovery -- if a jump happens, it more likely goes BACK to a value held for a long
            time than to a random one: an old belief that was replaced is suppressed, not
            erased, and can return (spontaneous recovery / renewal, Bouton 2004)."""
        t = self.topics.get(slot)
        if t is None:
            self.topics[slot] = Topic(first_day=day, history=[(day, value)],
                                      post={value: 1.0}, last_day=day)
            return
        if value not in t.post:
            t.post[value] = 0.0
        self.n_statements += 1
        eps = self._eps()
        k = len(t.post)
        rate = (t.n_changes + self.prior_rate * self.prior_days) / \
               (max(day - t.first_day, 0.0) + self.prior_days)
        h = 1.0 - math.exp(-rate * max(day - t.last_day, 0.0))
        surprising = value != t.current
        if explicit and surprising:
            h = max(h, self.explicit_h)
        jump = {v: 1.0 / k for v in t.post}             # where a jump lands: uniform, or ...
        if self.recovery > 0:
            held = {v: t.held(v, day) for v in t.post if v != t.current}
            total = sum(held.values())
            if total > 0:                               # ... partly back to long-held values
                jump = {v: (1 - self.recovery) / k + self.recovery * held.get(v, 0.0) / total
                        for v in t.post}
        if surprising and t.snapshot is None:
            t.snapshot = (dict(t.post), len(t.history), t.n_changes, day)
        new = {}
        for v, p in t.post.items():
            pred = (1 - h) * p + h * jump[v]
            lik = (1 - eps) if v == value else (eps / (k - 1) if k > 1 else 1.0)
            new[v] = pred * lik
        z = sum(new.values())
        t.post = {v: p / z for v, p in new.items()}
        t.last_day = day

        # remember when a run of evidence for a candidate value began
        if value == t.current:
            self._rehearse_belief(t, t.history[-1], self.repeat_replay)
            # the old belief was confirmed again: any contradicting run was a blip
            self.n_blips += sum(getattr(t, "run", {}).values())
            t.run = {}
            t.since = {}
            t.snapshot = None if not surprising else t.snapshot
        else:
            t.since.setdefault(value, day)
            t.run = getattr(t, "run", {})
            t.run[value] = t.run.get(value, 0) + 1

        best = max(t.post, key=t.post.get)
        if best != t.current:
            if (self.reconsolidation and len(t.history) >= 2 and t.history[-2][1] == best
                    and day - t.history[-1][0] <= self.revert_window):
                # the "change" was never confirmed: reopen and remove it (false alarm)
                t.history.pop()
                t.n_changes = max(0, t.n_changes - 1)
            else:
                self._note_belief(slot, t.history[-1][0])
                t.history.append((t.since.get(best, day), best))
                t.n_changes += 1
            t.since = {}
            t.run = {}                                  # the run was a real change, not a blip

    def _reconsolidate(self, slot, day):
        """An explicit retraction is a prediction error: it reopens the belief and
        restores the state from before the last surprising statement."""
        t = self.topics.get(slot)
        if t is None:
            return
        if t.snapshot is None and len(t.history) == 1 and day - t.first_day <= self.revert_window:
            # the take-back is about the ONLY thing ever said on this topic: nothing to restore,
            # so the belief itself goes (it was never true)
            del self.topics[slot]
            self.n_blips += 1
            return
        if t.snapshot is None or day - t.snapshot[3] > self.revert_window:
            return
        self.n_blips += 1                               # an explicit take-back is a blip
        post, n_hist, n_changes, _ = t.snapshot
        t.post = post
        del t.history[n_hist:]
        t.n_changes = n_changes
        t.since = {}
        t.snapshot = None

    # ------------------------------------------------------------------ budget
    def size(self):
        return (len(self.buffer) + len(self.episodes)
                + sum(len(t.history) + (1 if t.gist else 0) for t in self.topics.values()))

    def _forget_history(self, slot, index):
        """Drop a superseded belief. With v5 (transformation) the topic's whole old history
        is folded into one compact summary at once -- details fade, the gist stays -- so the
        summary actually frees space instead of costing as much as it saves."""
        t = self.topics[slot]
        for i in (range(index, index + 1) if not self.use_gist else range(len(t.history) - 1)):
            start, v = t.history[i]
            t.held_gone[v] = t.held_gone.get(v, 0.0) + max(t.history[i + 1][0] - start, 0.0)
        if not self.use_gist:
            t.history.pop(index)
            return
        old, t.history = t.history[:-1], t.history[-1:]
        t.gist.update(v for _, v in old)

    def _enforce_budget(self):
        if self.budget is None:
            return
        while self.size() > self.budget:
            self._evict_one()

    def _strength(self, tag_or_base, since):
        """Strength = base (emotional tag or history base) minus power-law decay with age."""
        return tag_or_base - self.decay * math.log(max(self.now - since, 0.01))

    def _evict_one(self):
        """Forget one item. v1/v2: the oldest. v3 (tagging): the weakest, where episodes are
        strengthened by their emotional tag and superseded beliefs by `history_strength`.
        Current beliefs are protected until nothing else is left."""
        if self.tagging:
            cands = [(self._strength(self.beta * self._tag(tr), max(tr.day, tr.last_used)),
                      "buffer", i) for i, tr in enumerate(self.buffer)]
            cands += [(self._strength(self.beta * self._tag(tr), max(tr.day, tr.last_used)),
                       "episode", k) for k, tr in self.episodes.items()]
            for s, t in self.topics.items():
                for i in range(len(t.history) - 1):
                    ended = max(t.history[i + 1][0], t.last_used)   # retrieval refreshes history too
                    base = self._belief_base()
                    if self.tenure:                     # held longer -> needed more often
                        held = t.history[i + 1][0] - t.history[i][0]
                        base += self.tenure * math.log1p(max(held, 0.0) / 30.0)
                    cands.append((self._strength(base, ended), "hist", (s, i)))
            if cands:
                _, kind, key = min(cands)
                if kind == "buffer":
                    self._remember_cues(self.buffer.pop(key))
                elif kind == "episode":
                    self._remember_cues(self.episodes.pop(key))
                else:
                    self._forget_history(*key)
                return
            oldest = min(self.topics, key=lambda s: self.topics[s].last_day)
            del self.topics[oldest]
            return
        cands = [(tr.day, "buffer", i) for i, tr in enumerate(self.buffer)]
        cands += [(tr.day, "episode", k) for k, tr in self.episodes.items()]
        cands += [(t.history[0][0], "history", s) for s, t in self.topics.items()
                  if len(t.history) > 1]
        if cands:
            _, kind, key = min(cands)
            if kind == "buffer":
                self.buffer.pop(key)
            elif kind == "episode":
                del self.episodes[key]
            else:
                self._forget_history(key, 0)
            return
        oldest = min(self.topics, key=lambda s: self.topics[s].last_day)
        del self.topics[oldest]

    # ------------------------------------------------------------------ recall
    def answer(self, q: SeenQuery):
        if q.kind in ("considered", "volatility", "previous", "reason"):
            t = self.topics.get(q.slot)
            if t is None:
                return None
            if self.learn_need:
                t.last_used = self.now
                for key in self.beliefs:
                    if key[0] == q.slot:
                        self.beliefs[key] = True
            if q.kind == "volatility":
                return volatility_label(t.n_changes)
            hist = self._recallable_history(t)          # step 7: only what damage left recallable
            current = hist[-1][1] if hist else None
            if q.kind == "previous":            # the most recent value before the current one
                older = [v for _, v in hist if v != current]
                return older[-1] if older else (next(iter(sorted(t.gist - {current})), None))
            if q.kind == "reason":
                return t.why.get(current)
            return tuple(sorted({v for _, v in hist} | t.gist)) or None
        if q.kind == "context":
            stored = {tr.slot: tr for tr in list(self.episodes.values()) + self.buffer
                      if self._ok_trace(tr)}
            anchor = stored.get(q.slot)
            if anchor is None:
                if self.learn_need:
                    self._learn_from_miss(q.slot)
                return None
            if self.learn_need:
                self._learn_from_retrieval(anchor)
            if anchor.links:                      # recall what was bound to the moment
                linked = [stored[k] for k in anchor.links if k in stored]
                if linked:
                    return min(linked, key=lambda tr: abs(tr.day - anchor.day)).value
            return nearest_around(anchor.day, ((tr.day, tr.slot, tr.value)
                                               for tr in stored.values()), q.slot)
        if q.slot.startswith("episode:"):
            tr = next((t for t in self.buffer if t.slot == q.slot), None) or self.episodes.get(q.slot)
            if self.learn_need:
                if tr is not None:
                    self._learn_from_retrieval(tr)
                else:
                    self._learn_from_miss(q.slot)
            if not self._ok_trace(tr):
                return None
            self._rehearse_trace(tr)                    # recalling is replaying (step 7)
            return tr.value
        t = self.topics.get(q.slot)
        if t is None:
            return None
        if q.at_day is not None:
            if self.learn_need:
                t.last_used = self.now                  # asking about the past strengthens it
                # look the belief up in the registry, which outlives forgetting -- otherwise a
                # question about an already-forgotten belief would teach nothing (survivorship)
                start = max((d for (sl, d) in self.beliefs if sl == q.slot and d <= q.at_day),
                            default=None)
                if start is not None:
                    self.beliefs[(q.slot, start)] = True
            if self.consolidation is None:
                return t.value_at(q.at_day)
            hit = [(d, v) for d, v in self._recallable_history(t) if d <= q.at_day]
            if not hit:
                return None
            self._rehearse_belief(t, hit[-1], self.retrieval_replay)
            return hit[-1][1]
        if self.consolidation is None:
            return t.current
        hist = self._recallable_history(t)
        if not hist:
            return None
        self._rehearse_belief(t, hist[-1], self.retrieval_replay)
        return hist[-1][1]


def version(n: int, **kw) -> AdaptiveMemory:
    """The named versions of the engine."""
    if n == 1:
        return AdaptiveMemory(name="v1_two_systems", **kw)
    if n == 2:
        return AdaptiveMemory(changepoint=True, reconsolidation=True,
                              name="v2_change_detection", **kw)
    if n == 3:
        return AdaptiveMemory(changepoint=True, reconsolidation=True, tagging=True, triage=True,
                              name="v3_emotional_tagging", **kw)
    if n == 4:
        return AdaptiveMemory(changepoint=True, reconsolidation=True, tagging=True, triage=True,
                              retro=True, name="v4_emotional_anchors", **kw)
    if n == 5:
        return AdaptiveMemory(changepoint=True, reconsolidation=True, tagging=True, triage=True,
                              retro=True, gist=True, name="v5_transformation", **kw)
    raise ValueError(f"version {n} not built yet")
