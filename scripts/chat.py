"""Step 6c -- talk to the memory engine.

Type sentences as if you were the person ("I want to study CS", "please remember this:
I won the chess final!"). Ask questions ("what do I want to study?", "what have I
considered studying?", "what happened with chess?"). Commands:

    /memory   show everything stored, labelled with the brain mechanism behind it
    /sleep    a night passes (consolidation)
    /day N    jump forward N days
    /quit

    python scripts/chat.py

The reader is trained on the simulated lives the first time (a few minutes) and cached.
Its vocabulary is limited to the simulation's topics -- a Claude-powered reader can be
plugged in later for open-ended language.
"""
import os
import pickle
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from ame.language import TOPIC_WORDS  # noqa: E402
from ame.memory import SeenObservation, SeenQuery  # noqa: E402
from ame.reader import Reader, embed  # noqa: E402
from ame.systems.adaptive import version  # noqa: E402
from ame.world import SLOTS, generate_lives  # noqa: E402

CACHE = os.path.join(os.path.dirname(__file__), "..", "data", "reader_meaning.pkl")


def load_reader():
    if os.path.exists(CACHE):
        with open(CACHE, "rb") as f:
            return pickle.load(f)
    print("Training the reader on 30 simulated lives (first time only, a few minutes)...")
    r = Reader(embed=True).fit(generate_lives(30, seed=0))
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "wb") as f:
        pickle.dump(r, f)
    return r


class Listener:
    """Reads one sentence at a time with the trained reader."""

    def __init__(self, reader):
        self.r = reader
        self.last_said = {}
        self.n_events = 0
        self.topic_vecs = {s: embed(ws) for s, ws in TOPIC_WORDS.items()}

    def read(self, text, i, day):
        r = self.r
        X, E = r._features([text])
        Xi = E if E is not None else X
        kind = r.kind_model.predict(Xi)[0]
        emotion = float(np.clip(r.emotion_model.predict(X)[0], 0, 1))
        remember = bool(r.remember_model.predict(Xi)[0])
        if kind == "episode":
            self.n_events += 1
            return SeenObservation(i, day, f"episode:{self.n_events}", text, "episode", text,
                                   emotion, remember, None)
        slot = str(r.slot_model.predict(X)[0])
        if kind == "retraction":
            return SeenObservation(i, day, slot, None, SLOTS[slot].category, text, emotion,
                                   False, self.last_said.get(slot))
        vm = r.value_models.get(slot)
        value = vm if isinstance(vm, str) else str(vm.predict(r._value_features(X, E, slot, [0]))[0])
        self.last_said[slot] = i
        return SeenObservation(i, day, slot, value, SLOTS[slot].category, text, emotion,
                               remember, None)

    def question(self, text, day, engine):
        """Map a question to (kind, slot): which topic by meaning, which kind by wording."""
        low = text.lower()
        q = embed([text])[0]
        if any(w in low for w in ("happened", "remember when", "what did i do")):
            events = list(engine.episodes.values()) + engine.buffer
            if not events:
                return None
            best = max(events, key=lambda tr: float(embed([tr.value])[0] @ q))
            return SeenQuery(day, "episode", best.slot)
        slot = max(self.topic_vecs, key=lambda s: float((self.topic_vecs[s] @ q).max()))
        if "considered" in low or "options" in low:
            return SeenQuery(day, "considered", slot)
        if "settled" in low or "change my mind" in low or "how often" in low:
            return SeenQuery(day, "volatility", slot)
        return SeenQuery(day, "current", slot)


def show_memory(m):
    print("\n  SEMANTIC BELIEFS  (neocortex-like; change detection -- Gershman 2017, Behrens 2007)")
    for slot, t in m.topics.items():
        hist = " → ".join(f"{v} (day {d:.0f})" for d, v in t.history)
        gist = f"   gist: once considered {', '.join(sorted(t.gist))}" if t.gist else ""
        print(f"    {slot:<22} {t.current!r:<24} history: {hist}   changes: {t.n_changes}{gist}")
    if m.learn:
        print(f"  LEARNED ABOUT YOU  (step 5): noise rate {m._eps():.3f} (acetylcholine-like, Yu & Dayan 2005); "
              f"cue weights emotion {m.w[1]:+.2f}, remember-request {m.w[2]:+.2f} "
              f"after {m.n_retrievals} retrievals (Shohamy & Adcock 2010)")
    print("  EPISODIC MEMORIES  (hippocampus-like; strength from emotional tag -- McGaugh 2004)")
    for tr in sorted(list(m.episodes.values()) + m.buffer, key=lambda tr: tr.day):
        where = "consolidated" if tr.slot in m.episodes else "today's buffer"
        links = f"  linked to {len(tr.links)} nearby moment(s) (tag & capture)" if tr.links else ""
        print(f"    day {tr.day:5.1f}  tag {tr.tag:.2f}  [{where}]  {tr.value}{links}")
    print()


def main():
    reader = load_reader()
    listener = Listener(reader)
    m = version(5, learn=True, adaptive=True)   # keeps learning about you while you talk (step 5)
    m.reset()
    day, i = 0.0, 0
    print(__doc__.split("Type", 1)[0])
    print("Ready. Say something, ask something, or type /memory.\n")
    while True:
        try:
            text = input(f"[day {day:.1f}] you> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/memory":
            show_memory(m)
            continue
        if text == "/sleep":
            day = float(np.floor(day) + 1)
            m.advance(day)
            print("  (a night passes -- today's traces are consolidated)")
            continue
        if text.startswith("/day"):
            day += float(text.split()[1]) if len(text.split()) > 1 else 1
            m.advance(day)
            continue
        if text.endswith("?"):
            q = listener.question(text, day, m)
            ans = m.answer(q) if q else None
            label = {"current": "now", "considered": "considered", "volatility": "how settled",
                     "episode": "memory"}.get(q.kind if q else "", "")
            print(f"  engine ({label}, topic: {q.slot if q else '-'})> {ans if ans else 'I don’t know.'}")
            continue
        o = listener.read(text, i, day)
        i += 1
        m.advance(day)
        m.observe(o)
        what = ("event" if o.category == "episode" else "take-back" if o.value is None else
                f"{o.slot} = {o.value}")
        extra = " · remember-request" if o.remember_request else ""
        print(f"  (read as: {what} · emotion {o.emotion:.2f}{extra})")
        day += 0.1


if __name__ == "__main__":
    main()
