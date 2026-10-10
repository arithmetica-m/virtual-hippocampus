"""Real-conversation test after the redesign (docs/redesign_plan.md).

Compares, on the same messages and questions, with the same AI model:
  engine (slots only)  -- the old design, for reference
  engine + AI          -- the redesign: engine-managed messages + belief timeline -> AI answers
  RAG + AI             -- latest messages that fit, most relevant ones -> AI answers
  chatbot              -- re-reads the latest messages that fit

    python scripts/real_test2.py                # unlimited memory
    python scripts/real_test2.py --budget 10    # every system keeps ~10 average messages of text
    python scripts/real_test2.py --example      # the fictional example in data/real_example/
    python scripts/real_test2.py --long --budget-chars 1683   # real + 300 fillers, same size limit
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.stdout.reconfigure(encoding="utf-8")

import json  # noqa: E402

from ame.assistant import ChatbotMemory, EngineMemory, NotesMemory, RagMemory, held_chars  # noqa: E402
from ame.memory import SeenObservation  # noqa: E402
from ame.llm_reader import CachedLLM, GeminiClient, OpenReader  # noqa: E402
from ame.systems.adaptive import version  # noqa: E402
from real_test import RECOVERY, ROOT, TENURE, correct, load  # noqa: E402


def gold_read(conv, day_of):
    """The perfect-reader test: hand-written extractions for the real messages
    (data/real/gold_items.json); filler messages become plain events with no beliefs."""
    gold = json.load(open(os.path.join(ROOT, "real", "gold_items.json"), encoding="utf-8"))
    out, n_ev, k = [], 0, 0
    for d, text in conv:
        obs = []
        for it in gold.get(text, [{"kind": "event", "value": text, "emotion": 0.2}]):
            k += 1
            if it["kind"] == "event":
                n_ev += 1
                obs.append(SeenObservation(k, day_of(d), f"episode:{n_ev}", it["value"], "episode", text,
                                           it.get("emotion", 0.3), False, None))
            else:
                obs.append(SeenObservation(k, day_of(d), it["topic"], it["value"], it.get("category", "fact"),
                                           text, it.get("emotion", 0.2), it.get("remember_request", False),
                                           None, explicit_change=it.get("change", False),
                                           reason=it.get("reason")))
        out.append(obs)
    return out


def main():
    folder = os.path.join(ROOT, "real_example" if "--example" in sys.argv else
                          os.path.join("real", "long") if "--long" in sys.argv else "real")
    conv, questions = load(folder)
    start = dt.date.fromisoformat(min(d for d, _ in conv))

    def day_of(date):
        return float((dt.date.fromisoformat(date) - start).days)

    n_budget = int(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else None
    avg = sum(len(t) for _, t in conv) / len(conv)
    chars = int(n_budget * avg) if n_budget else None
    if "--budget-chars" in sys.argv:                     # a fixed size, e.g. for the long history
        chars = int(sys.argv[sys.argv.index("--budget-chars") + 1])
        n_budget = max(1, round(chars / avg))
    reader = OpenReader(CachedLLM(GeminiClient()))
    # the AI that ANSWERS can be fixed separately (GEMINI_ANSWER_MODEL), so that comparing
    # readers changes only the reader
    answer_model = os.environ.get("GEMINI_ANSWER_MODEL")
    llm = CachedLLM(GeminiClient(model=answer_model)) if answer_model else reader.llm
    print(f"Reading {len(conv)} messages with Gemini ({reader.llm.client.model}); answering with {llm.client.model}...")
    if "--reader" in sys.argv and sys.argv[sys.argv.index("--reader") + 1] == "gold":
        read = gold_read(conv, day_of)
        print("Reader: PERFECT (hand-labelled by what an ideal reader should extract)")
    else:
        read = reader.read_batch([t for _, t in conv], [day_of(d) for d, _ in conv])
    if chars:
        print(f"Memory limit: {chars} characters each (~{n_budget} average messages)")

    old = version(5, learn=True, adaptive=True, tenure=TENURE, recovery=RECOVERY)
    old.reset()
    old.set_budget(n_budget)
    parsed = reader.parse_questions([(d, q) for d, q, _ in questions])
    systems = [EngineMemory(version(5, learn=True, adaptive=True, tenure=TENURE, recovery=RECOVERY),
                            llm, chars),
               RagMemory(llm, chars), ChatbotMemory(llm, chars)]
    if "--with-notes" in sys.argv:                     # the ChatGPT-style saved-notes competitor
        systems.append(NotesMemory(llm, chars))
    names = ["engine (slots only)"] + [s.name for s in systems]
    if chars:
        names[3] = "chatbot (latest that fit)"

    by_date = {}
    for i, (d, q, _) in enumerate(questions):
        by_date.setdefault(d, []).append(i)
    answers = {i: [None] * len(names) for i in range(len(questions))}
    events = sorted([(d, 0, i) for i, (d, _) in enumerate(conv)] + [(d, 1, d) for d in by_date])
    for date, kind, key in events:
        day = day_of(date)
        if kind == 0:
            text = conv[key][1]
            old.advance(day)
            for o in read[key]:
                old.observe(o)
                while n_budget and old.size() > n_budget:
                    old._evict_one()
            for s in systems:
                s.add(date, day, text, read[key])
            continue
        idx = by_date[key]
        old.advance(day)
        for i in idx:
            q = reader.to_query(parsed[i], day, engine=old, date_to_day=day_of)
            answers[i][0] = None if q is None else old.answer(q)
        for j, s in enumerate(systems):
            got = s.answer(date, day, [questions[i][1] for i in idx])
            for i, a in zip(idx, got):
                answers[i][j + 1] = a
    print(f"(Gemini requests used: {llm.client.calls})\n")

    w = max(map(len, names))
    score = [0] * len(names)
    for i, (d, q, expected) in enumerate(questions):
        print(f"[{d}] {q}\n   you said the answer is: {expected}")
        for j, n in enumerate(names):
            ok = correct(answers[i][j], expected)
            score[j] += ok
            print(f"   {'✓' if ok else '✗'} {n:<{w}} {answers[i][j]}")
    print("\nBelief timeline the engine built:")
    for line in systems[0].timeline_lines():
        print("  ", line)
    print("\nCorrect: " + "  ".join(f"{n} {s}/{len(questions)}" for n, s in zip(names, score)))
    print("(Automatic marking is approximate -- check the ✓/✗ above yourself.)")
    print("Memory held at the end (characters):  " +
          "  ".join(f"{s.name} {held_chars(s)}" for s in systems))
    print("Text the AI had to read per answer (average characters):  " +
          "  ".join(f"{s.name} {sum(s.context_log) // max(len(s.context_log), 1)}" for s in systems))


if __name__ == "__main__":
    main()
