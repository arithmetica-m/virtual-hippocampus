"""Test the memory on YOUR real conversations.

Two plain-text files you write yourself (they stay on your computer, in data/real/):

  data/real/conversation.txt   one message per line:   2026-09-01: I really want to study CS.
  data/real/questions.txt      one question per line:  2026-10-01 | What do I want to study now? | computer science
                               (date asked | question | the answer you know is right;
                                write  ?  as the answer if it should be "I don't know")

The messages are read by Gemini (free tier -- Google may use them to improve its products;
each message is sent once and the answer cached locally). Then the brain-inspired engine,
a plain log, chatbot-style similarity search (RAG), and a chatbot that simply re-reads its
whole chat history (Gemini given every message so far, no memory system) all answer your
questions -- each question is answered on the date it is asked, so memory is tested over time.
With --budget N, the chatbot only gets the last N messages (its history no longer fits).

    python scripts/real_test.py                 # uses data/real/*.txt
    python scripts/real_test.py --example       # runs the fictional example in data/real_example/
    python scripts/real_test.py --budget 20     # limit every memory to 20 items (where the
                                                # brain-inspired design should show its advantage)
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.llm_reader import CachedLLM, GeminiClient, OpenReader  # noqa: E402
from ame.reader import embed  # noqa: E402
from ame.systems.adaptive import version  # noqa: E402
from ame.systems.baselines import Log  # noqa: E402
from ame.systems.rag import RAG  # noqa: E402

TENURE, RECOVERY = 2.0, 0.3
ROOT = os.path.join(os.path.dirname(__file__), "..", "data")

CHATBOT_PROMPT = """You are a personal AI assistant. Below are the messages this person has sent you so far
(oldest first), then questions they ask you today. Answer each question using only the messages.
Return JSON {{"answers": [ ... ]}} with exactly one entry per question, in order: a short answer of
a few words (for "what have I considered" questions, list the items separated by commas), or null
if the messages don't tell you.
Messages:
{messages}
Today: {today}
Questions:
{questions}"""


def chatbot_answers(llm, conv, questions, budget=None):
    """The 'chatbot with its chat history' competitor: for each date questions are asked,
    Gemini re-reads every message up to that date (or only the last `budget` messages) and
    answers directly. One request per distinct question date."""
    answers = {}
    by_date = {}
    for i, (d, q, _) in enumerate(questions):
        by_date.setdefault(d, []).append((i, q))
    for date, items in sorted(by_date.items()):
        history = [(d, t) for d, t in conv if d <= date]
        if budget:
            history = history[-budget:]
        msgs = "\n".join(f"{d}: {t}" for d, t in history)
        qs = "\n".join(f"{k + 1}. {q}" for k, (_, q) in enumerate(items))
        res = llm.json(CHATBOT_PROMPT.format(messages=msgs, today=date, questions=qs))
        got = (res or {}).get("answers", [])
        for k, (i, _) in enumerate(items):
            a = got[k] if k < len(got) else None
            if isinstance(a, str) and a.strip().lower() in ("", "null", "none", "unknown",
                                                            "i don't know", "i do not know"):
                a = None
            answers[i] = a
    return answers


def load(folder):
    conv, qs = [], []
    with open(os.path.join(folder, "conversation.txt"), encoding="utf-8") as f:
        for line in f:
            if ":" in line and line[:4].isdigit() and not line.startswith("#"):
                date, text = line.split(":", 1)
                if text.strip():                     # dated lines left empty are skipped
                    conv.append((date.strip(), text.strip()))
    qfile = sys.argv[sys.argv.index("--questions") + 1] if "--questions" in sys.argv else "questions.txt"
    with open(os.path.join(folder, qfile), encoding="utf-8") as f:
        for line in f:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 3 and parts[0][:4].isdigit():
                qs.append(tuple(parts))
    return conv, qs


def correct(answer, expected) -> bool:
    if expected == "?":
        return answer is None
    if answer is None:
        return False
    if isinstance(answer, (tuple, list)) or "," in expected:
        # a list of things: every expected item must be there (and nothing invented)
        got = [str(x).strip().lower() for x in
               (answer if isinstance(answer, (tuple, list)) else str(answer).split(","))]
        want = [w.strip().lower() for w in expected.split(",")]
        return (all(any(w in g or g in w for g in got) for w in want)
                and all(any(w in g or g in w for w in want) for g in got))
    a = str(answer)
    if expected.lower() in ("stable", "changed once", "changes often"):
        # "Have I changed my mind?" -- a plain yes / no is a fair answer too
        first = a.strip().lower().split()[0].strip(".,!") if a.strip() else ""
        if first in ("yes", "no"):
            return (first == "yes") == (expected.lower() != "stable")
    if expected.lower() in a.lower() or a.lower() in expected.lower():
        return True
    return float(embed([a])[0] @ embed([expected])[0]) >= 0.75     # same meaning, other words


def main():
    folder = os.path.join(ROOT, "real_example" if "--example" in sys.argv else "real")
    conv, questions = load(folder)
    start = dt.date.fromisoformat(min(d for d, _ in conv))

    def day_of(date):
        return float((dt.date.fromisoformat(date) - start).days)

    reader = OpenReader(CachedLLM(GeminiClient()))
    # step 6e: long-held beliefs resist forgetting and can come back (see results/step6e.md)
    systems = [version(5, learn=True, adaptive=True, tenure=TENURE, recovery=RECOVERY), Log(), RAG()]
    budget = int(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else None
    for s in systems:
        s.reset()
        s.set_budget(budget)
    if budget:
        print(f"Memory limit: {budget} items per system")
    # few requests on the free tier: messages in batches of 10, all questions in one request
    print(f"Reading {len(conv)} messages with Gemini ({reader.llm.client.model}) in batches...")
    read = reader.read_batch([t for _, t in conv], [day_of(d) for d, _ in conv])
    print(f"Reading {len(questions)} questions...")
    parsed = reader.parse_questions([(d, q) for d, q, _ in questions])
    events = sorted([(day_of(d), 0, i) for i, (d, _) in enumerate(conv)] +
                    [(day_of(d), 1, i) for i, (d, _, _) in enumerate(questions)])
    results = []
    for day, kind, i in events:
        for s in systems:
            s.advance(day)
        if kind == 0:
            for o in read[i]:
                for s in systems:
                    s.observe(o)
                    while budget and s.size() > budget and hasattr(s, "_evict_one"):
                        s._evict_one()
            continue
        date, text, expected = questions[i]
        q = reader.to_query(parsed[i], day, engine=systems[0], date_to_day=day_of)
        answers = [None if q is None else s.answer(q) for s in systems]
        results.append((date, text, expected, answers, i))
    print("The chatbot re-reads its history for each question date...")
    chat = chatbot_answers(reader.llm, conv, questions, budget)
    for r in results:
        r[3].append(chat.get(r[4]))           # matched by question, not by position
    print(f"(Gemini requests used: {reader.llm.client.calls})")

    names = ["engine", "log", "rag", "chatbot" if not budget else f"chatbot (last {budget} msgs)"]
    print("\nTopics the memory created on its own:")
    for line in reader.schemas.log:
        print("  ", line)
    print()
    score = [0] * len(names)
    for date, text, expected, answers, _ in results:
        print(f"[{date}] {text}\n   you said the answer is: {expected}")
        for i, (n, a) in enumerate(zip(names, answers)):
            ok = correct(a, expected)
            score[i] += ok
            print(f"   {'✓' if ok else '✗'} {n:<{max(map(len, names))}} {a}")
    eng = systems[0]
    print("\nWhat the engine holds about changes of mind at the end (nothing long-held is erased):")
    for slot, t in eng.topics.items():
        if len({v for _, v in t.history} | t.gist) > 1:
            path = " -> ".join(v for _, v in t.history)
            held = ", ".join(f"{v} {t.held(v, eng.now):.0f} days"
                             for v in dict.fromkeys(v for _, v in t.history))
            print(f"   {slot}: {path}   (held: {held})")
            for v, why in t.why.items():
                print(f"      why {v}: {why}")
    print("\nCorrect: " +"  ".join(f"{n} {s}/{len(results)}" for n, s in zip(names, score)))
    print("(Automatic marking is approximate -- check the ✓/✗ above yourself.)")


if __name__ == "__main__":
    main()
