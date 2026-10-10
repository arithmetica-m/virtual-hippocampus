"""
Redesign after the first real-conversation test (docs/redesign_plan.md).

The engine becomes the MEMORY MANAGER for an AI model, organised like the brain:

  episodic store (hippocampus)  -- real messages kept AS WRITTEN; under a memory limit the engine
                                   keeps the strongest: emotion + "remember this" + surprise
                                   (the message changed a belief; Lisman & Grace 2005) + use,
                                   minus a power-law decay with time since last used
  belief timeline (cortex)      -- the engine's topics: values over time, reasons, change
                                   detection, protection of long-held beliefs
  answering                     -- an AI model sees the timeline + the most relevant kept messages
                                   (dated up to the question's day) and answers ONLY from them

Competitors under the same limit, measured in characters kept (like a context window):
  ChatbotMemory  -- re-reads the latest messages that fit
  RagMemory      -- keeps the latest messages that fit, retrieves the most relevant ones
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .reader import embed

ANSWER_RULES = """Answer each question using ONLY the memory above. Return JSON {{"answers": [ ... ]}} with
exactly one entry per question, in order: a short answer of a few words; for questions asking for
several things, the items separated by commas; for "have I changed my mind" questions exactly one of
"stable", "changed once", "changes often"; or null if the memory doesn't tell you."""

ENGINE_PROMPT = """You are a personal AI assistant. Today is {today}. This is what your memory holds about the
person (it may be incomplete -- some things were forgotten):

BELIEF TIMELINE (how facts about them changed, oldest first, with the reasons they gave):
{timeline}

REMEMBERED MESSAGES (dated):
{messages}

""" + ANSWER_RULES + """
Questions:
{questions}"""

MESSAGES_PROMPT = """You are a personal AI assistant. Today is {today}. These are messages the person sent you
(dated, oldest first):
{messages}

""" + ANSWER_RULES + """
Questions:
{questions}"""


@dataclass
class Episode:
    date: str
    day: float
    text: str
    emotion: float = 0.0
    remember: bool = False
    surprise: bool = False
    last_used: float = 0.0
    vec: np.ndarray = field(default=None, repr=False)


def _clean(a):
    if isinstance(a, str) and a.strip().lower() in ("", "null", "none", "unknown", "i don't know"):
        return None
    return a


def _ask(llm, prompt, n, log=None):
    if log is not None:
        log.append(len(prompt))                         # how much text the AI had to read
    res = llm.json(prompt) or {}
    got = res.get("answers", []) if isinstance(res, dict) else []
    return [_clean(got[k]) if k < len(got) else None for k in range(n)]


def _relevant(episodes, questions, k):
    """The k kept messages most similar in meaning to any of the questions."""
    if not episodes:
        return []
    qv = embed(questions)
    ev = np.array([e.vec for e in episodes])
    score = (ev @ qv.T).max(axis=1)
    keep = sorted(np.argsort(-score)[:k])
    return [episodes[i] for i in keep]


class EngineMemory:
    """The engine as the memory manager of an AI model.

    Run 3 (docs/redesign_plan.md):
      A. working memory -- the newest messages (last `wm_days` days, at most `wm_max`) can't be
         forgotten: working memory holds the most recent few items (Cowan 2001).
      B. one forgetting rule for the whole memory -- messages (hippocampus) and belief-timeline
         topics (cortex) compete for the same space on the same scale; the weakest goes first.
    """
    name = "engine + AI"

    def __init__(self, engine, llm, budget_chars: Optional[int] = None, k: int = 8,
                 w_remember: float = 1.0, w_surprise: float = 0.5, decay: float = 0.5,
                 wm_days: float = 2.0, wm_max: int = 4, topics_used: int = 4,
                 beta: float = 10.0, topic_base: float = 5.0, tenure: float = 2.0):
        self.engine, self.llm, self.budget, self.k = engine, llm, budget_chars, k
        self.w_remember, self.w_surprise, self.decay = w_remember, w_surprise, decay
        self.wm_days, self.wm_max, self.topics_used = wm_days, wm_max, topics_used
        # run 7: values copied from the simulation-validated engine (steps 4-6e), not re-tuned --
        # beta scales the emotional tag against time; beliefs have base strength 5 plus the
        # long-held bonus. (The first redesign left beta out, so time swamped emotion.)
        self.beta, self.topic_base, self.tenure = beta, topic_base, tenure
        self.episodes: List[Episode] = []
        self.dates: Dict[float, str] = {}
        self.topic_meta: Dict[str, dict] = {}          # slot -> {"remember": bool, "last": day}
        self.context_log: List[int] = []                # characters sent to the AI per answer
        engine.reset()

    # ---------------------------------------------------------------- storage
    def add(self, date, day, text, observations):
        self.dates[day] = date
        self.engine.advance(day)
        before = {s: t.current for s, t in self.engine.topics.items()}
        for o in observations:
            if o.category != "episode":                     # beliefs go to the cortex layer
                self.engine.observe(o)
                if o.slot in self.engine.topics:
                    meta = self.topic_meta.setdefault(o.slot, {"remember": False, "last": day})
                    meta["last"] = day
                    meta["remember"] = meta["remember"] or o.remember_request
        changed = any(self.engine.topics.get(s) is not None and self.engine.topics[s].current != v
                      for s, v in before.items()) or any(s not in before for s in self.engine.topics)
        self.episodes.append(Episode(date, day, text,
                                     emotion=max([o.emotion for o in observations] or [0.0]),
                                     remember=any(o.remember_request for o in observations),
                                     surprise=changed or any(o.explicit_change for o in observations),
                                     last_used=day, vec=embed([text])[0]))
        self._fit()

    def strength(self, e: Episode, now: float) -> float:
        tag = e.emotion + self.w_remember * e.remember + self.w_surprise * e.surprise
        return self.beta * tag - self.decay * math.log(1.0 + max(now - e.last_used, 0.0))

    def topic_strength(self, slot: str, now: float) -> float:
        t, meta = self.engine.topics[slot], self.topic_meta.get(slot, {"remember": False, "last": now})
        held = max((t.held(v, now) for v in dict.fromkeys(v for _, v in t.history)), default=0.0)
        return (self.topic_base + self.beta * self.w_remember * meta["remember"]
                + self.tenure * math.log(1.0 + held / 30.0)
                - self.decay * math.log(1.0 + max(now - meta["last"], 0.0)))

    def _line(self, slot, t) -> str:
        steps = []
        for n, (d, v) in enumerate(t.history):
            date = self._date(d)
            end = t.history[n + 1][0] if n + 1 < len(t.history) else float("inf")
            said = t.why_day.get(v)
            # a reason belongs to the stretch of time it was given in, not every time v held
            why = t.why.get(v) if said is not None and d - 1 <= said < end else None
            steps.append(f"{v} (from {date}{'; why: ' + why if why else ''})")
        if t.gist:
            steps.insert(0, "earlier also: " + ", ".join(sorted(t.gist)))
        return f"- {slot.replace('_', ' ')}: " + "  ->  ".join(steps) + "   [last = current]"

    def timeline(self) -> Dict[str, str]:
        return {slot: self._line(slot, t) for slot, t in self.engine.topics.items()}

    def timeline_lines(self) -> List[str]:
        return list(self.timeline().values())

    def _date(self, day):
        known = [d for d in self.dates if d <= day]
        return self.dates[max(known)] if known else f"day {day:.0f}"

    def size(self) -> int:
        return sum(len(e.text) for e in self.episodes) + sum(len(x) for x in self.timeline_lines())

    def _working_memory(self, now):
        recent = [e for e in self.episodes if now - e.day <= self.wm_days]
        return set(map(id, recent[-self.wm_max:]))

    def _fit(self):
        if self.budget is None:
            return
        now = self.engine.now
        while self.size() > self.budget:
            protected = self._working_memory(now)
            cands = [(self.strength(e, now), "msg", e) for e in self.episodes if id(e) not in protected]
            cands += [(self.topic_strength(s, now), "topic", s) for s in self.engine.topics]
            if not cands:
                break
            _, kind, item = min(cands, key=lambda c: c[0])
            if kind == "msg":
                self.episodes.remove(item)
            else:                                           # the whole topic is forgotten
                del self.engine.topics[item]
                self.topic_meta.pop(item, None)

    # ---------------------------------------------------------------- answering
    def answer(self, today, day, questions):
        """One request per question, each with its own retrieved messages (as in a real
        assistant, where questions arrive one at a time)."""
        return [self._answer_one(today, day, [q])[0] for q in questions]

    def _answer_one(self, today, day, questions):
        kept = [e for e in self.episodes if e.day <= day]
        chosen = _relevant(kept, questions, self.k)
        for e in chosen:
            e.last_used = day                               # being used strengthens it
        lines = self.timeline()
        if lines:                                           # the topics this question draws on
            slots = list(lines)
            score = (embed([lines[sl] for sl in slots]) @ embed(questions).T).max(axis=1)
            for i in np.argsort(-score)[:self.topics_used]:
                self.topic_meta.setdefault(slots[i], {"remember": False, "last": day})["last"] = day
        prompt = ENGINE_PROMPT.format(
            today=today, timeline="\n".join(lines.values()) or "(nothing)",
            messages="\n".join(f"{e.date}: {e.text}" for e in chosen) or "(nothing)",
            questions="\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions)))
        return _ask(self.llm, prompt, len(questions), self.context_log)


class _MessageMemory:
    def __init__(self, llm, budget_chars: Optional[int] = None):
        self.llm, self.budget = llm, budget_chars
        self.msgs: List[Episode] = []
        self.context_log: List[int] = []

    def add(self, date, day, text, observations=None):
        self.msgs.append(Episode(date, day, text, vec=embed([text])[0]))
        while self.budget is not None and sum(len(m.text) for m in self.msgs) > self.budget:
            self.msgs.pop(0)                                # the oldest no longer fit

    def _prompt(self, today, msgs, questions):
        return MESSAGES_PROMPT.format(
            today=today, messages="\n".join(f"{m.date}: {m.text}" for m in msgs) or "(nothing)",
            questions="\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions)))


class ChatbotMemory(_MessageMemory):
    name = "chatbot"

    def answer(self, today, day, questions):
        return _ask(self.llm, self._prompt(today, self.msgs, questions), len(questions), self.context_log)


class RagMemory(_MessageMemory):
    name = "RAG + AI"

    def __init__(self, llm, budget_chars=None, k: int = 8):
        super().__init__(llm, budget_chars)
        self.k = k

    def answer(self, today, day, questions):
        out = []
        for q in questions:                             # one request per question, own retrieval
            chosen = _relevant(self.msgs, [q], self.k)
            out += _ask(self.llm, self._prompt(today, chosen, [q]), 1, self.context_log)
        return out


NOTES_UPDATE_PROMPT = """You are a personal AI assistant with a long-term memory made of short NOTES about the
person (like the saved memories of chat assistants). Here are your current notes, then new messages
from them. Update the notes: add new facts worth remembering, update facts that changed (you may keep
what it changed from, and why, if useful), and remove what is no longer true or useful.
{limit}Return JSON {{"notes": ["...", "..."]}}.
Current notes:
{notes}
New messages (dated):
{messages}"""

NOTES_PROMPT = """You are a personal AI assistant. Today is {today}. Your long-term memory about the person is these notes:
{notes}

""" + ANSWER_RULES + """
Questions:
{questions}"""


class NotesMemory:
    """Competitor that imitates the saved-notes memory of chat assistants: after every few messages
    the AI rewrites a short list of notes about the person, and answers ONLY from the notes.
    Under a memory limit, the notes must fit in the same number of characters as other systems."""
    name = "notes memory (ChatGPT-style)"

    def __init__(self, llm, budget_chars: Optional[int] = None, every: int = 5):
        self.llm, self.budget, self.every = llm, budget_chars, every
        self.notes: List[str] = []
        self.pending: List[Episode] = []
        self.context_log: List[int] = []
        self.msgs = []                                  # (kept for held_chars compatibility)

    def add(self, date, day, text, observations=None):
        self.pending.append(Episode(date, day, text))
        if len(self.pending) >= self.every:
            self._update()

    def _update(self):
        if not self.pending:
            return
        limit = (f"The notes must fit in {self.budget} characters in total.\n" if self.budget else "")
        prompt = NOTES_UPDATE_PROMPT.format(
            limit=limit, notes="\n".join(f"- {n}" for n in self.notes) or "(none yet)",
            messages="\n".join(f"{e.date}: {e.text}" for e in self.pending))
        res = self.llm.json(prompt) or {}
        got = res.get("notes") if isinstance(res, dict) else None
        if isinstance(got, list):
            self.notes = [str(n) for n in got if n]
        while self.budget is not None and sum(len(n) for n in self.notes) > self.budget and self.notes:
            self.notes.pop(0)                           # enforce the limit if the AI overshoots
        self.pending = []

    def size(self) -> int:
        return sum(len(n) for n in self.notes)

    def answer(self, today, day, questions):
        self._update()                                  # notes are brought up to date first
        prompt = NOTES_PROMPT.format(
            today=today, notes="\n".join(f"- {n}" for n in self.notes) or "(none)",
            questions="\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions)))
        return _ask(self.llm, prompt, len(questions), self.context_log)


def held_chars(memory) -> int:
    """How much text a memory holds right now (its storage)."""
    if isinstance(memory, (EngineMemory, NotesMemory)):
        return memory.size()
    return sum(len(m.text) for m in memory.msgs)
