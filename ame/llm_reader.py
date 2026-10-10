"""
Step 6d -- an open-world reader: a language model reads real messages, and the memory
creates its own topics.

    message --> LLM (Gemini, free tier) --> items: fact / event / take-back,
                                             topic, value, emotion, "remember this"
            --> SchemaRegistry: fit the topic into what is already known, or create a new one
            --> SeenObservation --> the memory engine (unchanged)

Creating topics, the way memory fits new information into existing knowledge:
  * assimilation -- a topic that MEANS the same as a known one ("favourite band" ~
    "band I like most") is merged into it; information consistent with an existing
    schema is consolidated rapidly        (Tse, Langston, Kakeyama ... Morris 2007, Science)
  * accommodation / pattern separation -- something genuinely different gets its own new
    topic, so distinct memories don't blur (Yassa & Stark 2011, Trends in Neurosciences)
  The same is done for values: "CS" and "computer science" are one value, not a change of mind.

  Deciding "same topic?" -- measured on example pairs, wording similarity alone cannot
  separate them ("uni plans" ~ "study goal" scores 0.40, while the DIFFERENT topics
  "career goal" vs "study goal" score 0.58). So: clear cases are decided by similarity
  (>= 0.62 merge, < 0.45 new), and unclear ones are referred to the language model, which
  understands meaning -- knowledge, not surface form, decides (as schemas do).

Privacy: messages are sent to Google's Gemini API. On the free tier Google may use them to
improve its products. Responses are cached locally (data/llm_cache.json) so a message is
sent at most once. The API key is read from the environment (GEMINI_API_KEY) -- it is never
written to a file and is sent in a request header, not the URL.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from typing import Dict, List, Optional

import numpy as np

from .memory import SeenObservation, SeenQuery
from .reader import embed

PROMPT_VERSION = "v3"   # v2: strict take-backs, one topic per thing; v3: stated preferences only
KINDS = ("current", "past", "considered", "volatility", "previous", "reason")
CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "llm_cache.json")

MESSAGE_PROMPT = """You extract memories from a message a person wrote to their personal AI assistant.
Return JSON: {{"items": [ ... ]}} with zero or more items. Each item:
  "kind": "fact" (something true about the person now: a goal, preference, fact, relationship),
          "event" (something that happened, a one-off moment),
          or "retraction" (ONLY when they say something they said was never true or not
          meant, e.g. "ignore what I said, I was just annoyed". Changing their mind or
          correcting themselves -- "take that back, X is my favourite now", "not sure Y is
          the best fit anymore" -- is NOT a retraction: it is a fact with "change": true)
  "topic": short snake_case name of WHAT the fact is about (e.g. "study_goal", "favorite_band",
           "sister_name"). Reuse one of the known topics below if it means the same thing.
           For events use "event". For retractions, the topic being taken back.
           Use ONE topic per distinct thing (e.g. "first_choice_university", "5k_target",
           "main_project") -- never a catch-all topic like "goal", "plans" or "study_goal" for
           several different things. If one message states several facts (e.g. an intermediate
           target AND a long-term goal), give each its own item and its own topic -- two goals
           that hold at the same time are NOT a change of mind.
           A preference, goal or opinion is recorded ONLY when they state it ("my favourite is",
           "I want to", "my target is"). Doing or having something ("had chicken for dinner",
           "went for a run") is an event, never a preference or goal.
  "value": the fact's value in a few words (e.g. "computer science"), or a short description
           of the event (e.g. "won the regional chess final"); null for retractions
  "category": "goal" | "preference" | "fact" | "relationship" | "event"
  "emotion": 0.0-1.0, how emotionally intense the message sounds
  "remember_request": true only if they explicitly ask you to remember / not forget it
  "change": true only if they explicitly say this REPLACES what was true before ("instead of
            medicine", "not X anymore", "I changed my mind", "I've switched to"), else false
  "reason": why they chose / changed it, in a few words, if the message says; else null
Known topics: {topics}
Message: {text}"""

BATCH_PROMPT = """You extract memories from messages a person wrote to their personal AI assistant,
in the order they were written. Return JSON: {{"messages": [ {{"items": [ ... ]}}, ... ]}} with
exactly one entry per message, in the same order. Each item:
  "kind": "fact" (something true about the person now: a goal, preference, fact, relationship),
          "event" (something that happened, a one-off moment),
          or "retraction" (ONLY when they say something they said was never true or not
          meant, e.g. "ignore what I said, I was just annoyed". Changing their mind or
          correcting themselves -- "take that back, X is my favourite now", "not sure Y is
          the best fit anymore" -- is NOT a retraction: it is a fact with "change": true)
  "topic": short snake_case name of WHAT the fact is about (e.g. "study_goal", "favorite_band",
           "sister_name"). Use the SAME topic name whenever the same thing comes up again,
           and reuse a known topic below if it means the same thing.
           For events use "event". For retractions, the topic being taken back.
           Use ONE topic per distinct thing (e.g. "first_choice_university", "5k_target",
           "main_project") -- never a catch-all topic like "goal", "plans" or "study_goal" for
           several different things. If one message states several facts (e.g. an intermediate
           target AND a long-term goal), give each its own item and its own topic -- two goals
           that hold at the same time are NOT a change of mind.
           A preference, goal or opinion is recorded ONLY when they state it ("my favourite is",
           "I want to", "my target is"). Doing or having something ("had chicken for dinner",
           "went for a run") is an event, never a preference or goal.
  "value": the fact's value in a few words, using the same wording each time for the same
           value (e.g. always "computer science", not sometimes "CS"); or a short description
           of the event; null for retractions
  "category": "goal" | "preference" | "fact" | "relationship" | "event"
  "emotion": 0.0-1.0, how emotionally intense the message sounds
  "remember_request": true only if they explicitly ask you to remember / not forget it
  "change": true only if they explicitly say this REPLACES what was true before ("instead of
            medicine", "not X anymore", "I changed my mind", "I've switched to"), else false
  "reason": why they chose / changed it, in a few words, if the message says; else null
Known topics: {topics}
Messages:
{messages}"""

QUESTION_BATCH_PROMPT = """A person asks their personal AI assistant questions about themselves.
Return JSON {{"questions": [ {{"kind": ..., "topic": ..., "about_date": ..., "event_hint": ...}}, ... ]}}
with exactly one entry per question, in the same order:
  "kind": "current" (what is true now), "past" (what was true at some earlier time),
          "considered" (what options they have considered), "volatility" (how settled /
          how often they change their mind), "previous" (what it was BEFORE the current
          one, no specific date given), "reason" (WHY they changed it / chose it),
          or "event" (what happened at some moment)
  "topic": the snake_case topic asked about -- use one of the known topics if it means the
           same thing, else a new name
  "about_date": "YYYY-MM-DD" if they ask about a specific earlier time, else null. Use the
                date the question was asked to resolve it; if they name a month or a longer
                period ("in March", "last summer"), give the MIDDLE of that period
  "event_hint": for "event" questions, a few words describing the moment, else null
Known topics: {topics}
Questions (date asked: question):
{questions}"""

QUESTION_PROMPT = """A person asks their personal AI assistant a question about themselves.
Return JSON: {{"kind": ..., "topic": ..., "about_date": ..., "event_hint": ...}}
  "kind": "current" (what is true now), "past" (what was true at some earlier time),
          "considered" (what options they have considered), "volatility" (how settled /
          how often they change their mind), "previous" (what it was BEFORE the current
          one, no specific date given), "reason" (WHY they changed it / chose it),
          or "event" (what happened at some moment)
  "topic": the snake_case topic asked about (reuse a known topic if it means the same), or null
  "about_date": "YYYY-MM-DD" if they ask about a specific earlier time, else null
  "event_hint": for "event" questions, a few words describing the moment, else null
Known topics: {topics}
Today: {today}
Question: {text}"""


# --------------------------------------------------------------------- LLM clients
class GeminiClient:
    """Minimal Gemini REST client (standard library only).

    GEMINI_API_KEY  your key from aistudio.google.com (free tier)
    GEMINI_MODEL    model name (default below; change it if Google renames models)
    """

    URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    LIST_URL = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"

    def __init__(self, model: Optional[str] = None, min_interval: float = 4.5):
        self.key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not self.key:
            raise RuntimeError("No Gemini key found. Create one at https://aistudio.google.com and "
                               "set it as the environment variable GEMINI_API_KEY.")
        self.model = model or os.environ.get("GEMINI_MODEL") or self.pick_model()
        self.min_interval = min_interval          # free tier: stay under the per-minute limit
        self._last = 0.0
        self.calls = 0

    def list_models(self):
        """Models this key can use for text generation (asks Google, so names stay current)."""
        req = urllib.request.Request(self.LIST_URL, headers={"x-goog-api-key": self.key})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read())
        return [m["name"].split("/", 1)[1] for m in data.get("models", [])
                if "generateContent" in m.get("supportedGenerationMethods", [])]

    def _candidates(self):
        names = [n for n in self.list_models()
                 if not any(x in n for x in ("tts", "image", "robotics", "computer-use", "lyria",
                                              "transcribe", "research", "antigravity", "omni",
                                              "banana", "customtools", "gemma"))]
        def rank(n):
            return ("flash" in n, "preview" not in n and "exp" not in n,
                    "lite" not in n, "latest" in n or n[-1].isdigit(), n)
        return sorted(names, key=rank, reverse=True)

    def _next_model(self):
        """When a model keeps answering 'busy', switch -- to a 'lite' model first: they are
        lighter and usually much less overloaded on the free tier."""
        self._tried = getattr(self, "_tried", set()) | {self.model}
        untried = [n for n in self._candidates() if n not in self._tried]
        lite = [n for n in untried if "lite" in n]
        return (lite or untried or [None])[0]

    def pick_model(self) -> str:
        """Prefer a stable 'flash' model (fast, free-tier friendly), newest first."""
        names = self._candidates()
        if not names:
            raise RuntimeError("Your Gemini key can't see any text models -- check it at aistudio.google.com")
        return names[0]

    def json(self, prompt: str) -> dict:
        body = json.dumps({
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
        }).encode()
        for attempt in range(8):
            wait = self.min_interval - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            req = urllib.request.Request(self.URL.format(model=self.model), data=body, method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "x-goog-api-key": self.key})
            self._last = time.time()
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = json.loads(r.read())
                self.calls += 1
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(text)
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    info = _quota_info(e)
                    if info["per_day"]:
                        nxt = self._next_model()
                        if nxt:
                            print(f"  (the free daily allowance for '{self.model}' is used up; "
                                  f"switching to '{nxt}')")
                            self.model = nxt
                            continue
                        raise RuntimeError("The free daily Gemini allowance is used up for every "
                                           "suitable model. Try again tomorrow.") from e
                    wait = info["retry"] or min(60, 10 * 2 ** attempt)
                    print(f"  (free-tier limit reached -- Google asks to wait {wait:.0f}s; waiting)")
                    time.sleep(wait + 1)
                    continue
                if e.code >= 500:                           # Google busy: back off, then switch
                    busy = getattr(self, "_busy", 0) + 1
                    self._busy = busy
                    if busy % 3 == 0:
                        nxt = self._next_model()
                        if nxt:
                            print(f"  ('{self.model}' keeps answering 'busy'; switching to '{nxt}')")
                            self.model = nxt
                            continue
                    wait = min(60, 5 * 2 ** attempt)
                    print(f"  (Google's servers are busy (error {e.code}) -- waiting {wait}s and retrying)")
                    time.sleep(wait)
                    continue
                if e.code == 404:
                    old, self.model = self.model, self.pick_model()      # renamed: find a current one
                    if self.model != old:
                        print(f"  (model '{old}' isn't available; using '{self.model}' instead)")
                        continue
                    raise RuntimeError(f"Gemini model '{old}' not found. Run "
                                       "`python scripts/gemini_models.py` to see the available names, "
                                       "then set GEMINI_MODEL to one of them.") from e
                raise RuntimeError(f"Gemini error {e.code}: {e.read()[:300]!r}") from e
            except (TimeoutError, urllib.error.URLError):      # slow or dropped connection
                print(f"  (Gemini is slow to answer -- retrying, attempt {attempt + 2})")
                continue
        raise RuntimeError("Gemini kept refusing (servers busy or rate limit). Try again later, "
                           "or set GEMINI_MODEL to a model that answers "
                           "(python scripts/gemini_probe.py shows which do).")


def _quota_info(err) -> dict:
    """Read Google's 429 explanation: how long to wait, and whether a DAILY quota ran out."""
    out = {"retry": None, "per_day": False}
    try:
        body = json.loads(err.read())
        for d in body.get("error", {}).get("details", []):
            if "retryDelay" in d:
                out["retry"] = float(str(d["retryDelay"]).rstrip("s"))
            for v in d.get("violations", []):
                if "PerDay" in str(v.get("quotaId", "")):
                    out["per_day"] = True
    except Exception:
        pass
    return out


class CachedLLM:
    """Wraps a client so each distinct prompt is sent once; answers are kept locally."""

    def __init__(self, client, path: str = CACHE_PATH):
        self.client, self.path = client, path
        self.cache = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}

    def json(self, prompt: str) -> dict:
        key = hashlib.sha256((PROMPT_VERSION + getattr(self.client, "model", "") + prompt).encode()).hexdigest()
        if key not in self.cache:
            self.cache[key] = self.client.json(prompt)
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.cache, f)
        return self.cache[key]


# --------------------------------------------------------------------- schemas
SAME_TOPIC_PROMPT = """Do these two names refer to the same topic about a person?
Return JSON {{"same": true}} or {{"same": false}}.
A: {a}
B: {b}"""


class SchemaRegistry:
    """The memory's growing set of topics and values, organised by meaning."""

    def __init__(self, topic_threshold: float = 0.62, unsure_below: float = 0.45,
                 value_threshold: float = 0.85, judge=None):
        self.topic_threshold, self.value_threshold = topic_threshold, value_threshold
        self.unsure_below = unsure_below
        self.judge = judge                          # an LLM for unclear cases (optional)
        self.topics: Dict[str, dict] = {}          # name -> {"vec", "category", "values": {v: vec}}
        self.log: List[str] = []                   # what was merged or created, for explanation

    @staticmethod
    def _norm(name: str) -> str:
        return "_".join(str(name).lower().replace("-", " ").split())

    def topic(self, name: str, category: str = "fact", create: bool = True) -> str:
        """Assimilate into an existing topic with the same meaning, or create a new one.
        create=False (for questions): find a matching topic but never invent one -- asking
        about something must not make the memory believe it exists."""
        name = self._norm(name)
        if name in self.topics:
            return name
        vec = embed([name.replace("_", " ")])[0]
        if self.topics:
            best = max(self.topics, key=lambda t: float(self.topics[t]["vec"] @ vec))
            sim = float(self.topics[best]["vec"] @ vec)
            if sim >= self.topic_threshold:
                self.log.append(f"assimilated topic '{name}' into '{best}' (similarity {sim:.2f})")
                return best
            if sim >= self.unsure_below and self.judge is not None:
                verdict = self.judge.json(SAME_TOPIC_PROMPT.format(a=name.replace("_", " "),
                                                                    b=best.replace("_", " ")))
                if (verdict or {}).get("same"):
                    self.log.append(f"assimilated topic '{name}' into '{best}' "
                                    f"(similarity {sim:.2f}, confirmed by the language model)")
                    return best
        if not create:
            return name
        self.topics[name] = {"vec": vec, "category": category, "values": {}}
        self.log.append(f"created new topic '{name}'")
        return name

    def value(self, topic: str, value: str) -> str:
        """The canonical spelling of a value already seen for this topic, if it means the same."""
        value = str(value).strip()
        vals = self.topics[topic]["values"]
        for v in vals:
            if v.lower() == value.lower():
                return v
        vec = embed([value])[0]
        if vals:
            best = max(vals, key=lambda v: float(vals[v] @ vec))
            if float(vals[best] @ vec) >= self.value_threshold:
                return best
        vals[value] = vec
        return value

    def describe(self) -> str:
        if not self.topics:
            return "(none yet)"
        return "; ".join(f"{t} (e.g. {', '.join(list(d['values'])[:3]) or '-'})"
                         for t, d in self.topics.items())


# --------------------------------------------------------------------- the reader
class OpenReader:
    """Reads free-form messages and questions with an LLM; topics grow on their own."""

    def __init__(self, llm, registry: Optional[SchemaRegistry] = None):
        self.llm = llm
        self.schemas = registry or SchemaRegistry(judge=llm)
        self.event_match = 0.45          # how close a stored event must be to count as "the one asked about"
        self.last_said: Dict[str, int] = {}
        self.n_events = 0
        self.next_id = 0

    def read(self, text: str, day: float) -> List[SeenObservation]:
        out = self.llm.json(MESSAGE_PROMPT.format(topics=self.schemas.describe(), text=text))
        return self._to_observations((out or {}).get("items", []), text, day)

    def _to_observations(self, items, text, day) -> List[SeenObservation]:
        seen = []
        for item in items:
            if not isinstance(item, dict):
                continue
            kind = item.get("kind")
            emotion = float(np.clip(item.get("emotion") or 0.0, 0.0, 1.0))
            remember = bool(item.get("remember_request"))
            i = self.next_id
            self.next_id += 1
            if kind == "event" and item.get("value"):
                self.n_events += 1
                seen.append(SeenObservation(i, day, f"episode:{self.n_events}", str(item["value"]),
                                            "episode", text, emotion, remember, None))
            elif kind == "retraction" and item.get("topic"):
                topic = self.schemas.topic(item["topic"])
                seen.append(SeenObservation(i, day, topic, None, self.schemas.topics[topic]["category"],
                                            text, emotion, False, self.last_said.get(topic)))
            elif kind == "fact" and item.get("topic") and item.get("value"):
                category = item.get("category") or "fact"
                topic = self.schemas.topic(item["topic"], category)
                value = self.schemas.value(topic, item["value"])
                self.last_said[topic] = i
                reason = item.get("reason")
                seen.append(SeenObservation(i, day, topic, value, self.schemas.topics[topic]["category"],
                                            text, emotion, remember, None,
                                            explicit_change=bool(item.get("change")),
                                            reason=str(reason) if reason else None))
        return seen

    def read_batch(self, texts: List[str], days: List[float], size: int = 5):
        """Read many messages with few requests (free-tier friendly). Returns one list of
        observations per message, in order."""
        out = []
        for start in range(0, len(texts), size):
            chunk = texts[start:start + size]
            listing = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(chunk))
            res = self.llm.json(BATCH_PROMPT.format(topics=self.schemas.describe(), messages=listing))
            entries = (res or {}).get("messages", [])
            for j, text in enumerate(chunk):
                items = entries[j].get("items", []) if j < len(entries) and isinstance(entries[j], dict) else []
                out.append(self._to_observations(items, text, days[start + j]))
        return out

    def parse_questions(self, asked: List[tuple], size: int = 6) -> List[dict]:
        """Parse questions a few per request (one big request times out). `asked` = [(date, question), ...]."""
        out = []
        for start in range(0, len(asked), size):
            chunk = asked[start:start + size]
            listing = "\n".join(f"{i + 1}. ({d}) {q}" for i, (d, q) in enumerate(chunk))
            res = self.llm.json(QUESTION_BATCH_PROMPT.format(topics=self.schemas.describe(),
                                                             questions=listing))
            parsed = (res or {}).get("questions", [])
            out += [parsed[i] if i < len(parsed) and isinstance(parsed[i], dict) else {}
                    for i in range(len(chunk))]
        return out

    def to_query(self, q: dict, day: float, engine=None, date_to_day=None) -> Optional[SeenQuery]:
        """Turn one parsed question into a query for the memory."""
        kind = q.get("kind") or "current"
        if kind == "event":
            if engine is None:
                return None
            events = list(engine.episodes.values()) + engine.buffer
            if not events:
                return None
            hv = embed([q.get("event_hint") or ""])[0]
            best = max(events, key=lambda tr: float(embed([tr.value])[0] @ hv))
            if float(embed([best.value])[0] @ hv) < self.event_match:
                # nothing stored is actually about this moment: say "I don't know" rather than
                # offer the nearest unrelated memory (a confabulation)
                return SeenQuery(day, "episode", "episode:none")
            return SeenQuery(day, "episode", best.slot)
        if not q.get("topic"):
            return None
        topic = self.schemas.topic(q["topic"], create=False)
        at = None
        if kind == "past" and q.get("about_date") and date_to_day is not None:
            at = date_to_day(q["about_date"])
        if kind == "past" and at is None:
            kind = "current"
        return SeenQuery(day, kind if kind in KINDS else "current",
                         topic, at)

    def question(self, text: str, day: float, today: str, engine=None,
                 date_to_day=None) -> Optional[SeenQuery]:
        q = self.llm.json(QUESTION_PROMPT.format(topics=self.schemas.describe(), text=text, today=today))
        kind = (q or {}).get("kind") or "current"
        if kind == "event":
            hint = q.get("event_hint") or text
            if engine is None:
                return None
            events = list(engine.episodes.values()) + engine.buffer
            if not events:
                return None
            hv = embed([hint])[0]
            best = max(events, key=lambda tr: float(embed([tr.value])[0] @ hv))
            return SeenQuery(day, "episode", best.slot)
        if not q.get("topic"):
            return None
        topic = self.schemas.topic(q["topic"], create=False)
        at = None
        if kind == "past" and q.get("about_date") and date_to_day is not None:
            at = date_to_day(q["about_date"])
        if kind == "past" and at is None:
            kind = "current"
        return SeenQuery(day, kind if kind in KINDS else "current",
                         topic, at)
