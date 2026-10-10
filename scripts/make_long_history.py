"""Long-history test (docs/redesign_plan.md, run 3): the 27 real messages mixed with 300 everyday
filler messages over the same months, from templates with a fixed seed.

The fillers never state a goal, choice, preference or reason, so the answer key is unchanged:
  60% neutral daily life
  25% on the same subjects but with no new facts ("did some SAT practice", "went for an easy run")
  15% mildly emotional trivia
Output (private, because it contains the real messages): data/real/long/

    python scripts/make_long_history.py
"""
import datetime as dt
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from real_test import ROOT, load  # noqa: E402

NEUTRAL = ["Had {food} for {meal}.", "Took the bus to school and it was late again.",
           "Watched an episode of a show tonight.", "Finally cleaned my room.",
           "Helped my mum with the grocery shopping.", "It rained most of the afternoon.",
           "Played some video games with my brother.", "Spent a while scrolling on my phone.",
           "Walked to the shop to buy some snacks.", "Did the laundry and tidied my desk.",
           "Had a pretty normal day, nothing much happened.", "Went to bed early tonight.",
           "Charged all my devices and organised my files.", "Watched a movie with my family.",
           "Had {food} for {meal} with my family.", "It was really hot today.",
           "Got a haircut this afternoon.", "Spent some time reading before bed."]
ADJACENT = ["Did some SAT practice questions.", "Went for an easy run around the neighbourhood.",
            "Looked at a few university websites.", "Worked on a project for a bit.",
            "Did some maths homework.", "Read an article about AI today.",
            "Track was cancelled because of the weather.", "Did some stretching after school.",
            "Wrote a few notes for an essay.", "Went to track and did the usual warm-up.",
            "Watched a video about coding.", "Did some reading for school."]
EMOTIONAL = ["Got really annoyed at my brother over nothing.", "Laughed so hard at a video today.",
             "Felt a bit down this afternoon for no real reason.",
             "Got a really nice message from a friend.", "Was nervous before a class presentation.",
             "Felt proud after finishing a long homework assignment."]
FOODS = ["rice", "a sandwich", "salad", "soup", "chicken", "eggs", "cereal", "pizza"]
MEALS = ["lunch", "dinner", "breakfast"]


def main(n=300, seed=2026):
    rng = random.Random(seed)
    conv, _ = load(os.path.join(ROOT, "real"))
    start, end = dt.date.fromisoformat(conv[0][0]), dt.date.fromisoformat(conv[-1][0])
    days = (end - start).days
    fillers = []
    for _ in range(n):
        d = start + dt.timedelta(days=rng.randint(0, days))
        r = rng.random()
        pool = NEUTRAL if r < 0.6 else ADJACENT if r < 0.85 else EMOTIONAL
        text = rng.choice(pool).format(food=rng.choice(FOODS), meal=rng.choice(MEALS))
        fillers.append((d.isoformat(), rng.random(), text))
    real = [(d, -1.0, t) for d, t in conv]                  # on shared days, real messages first
    merged = sorted(real + fillers, key=lambda x: (x[0], x[1]))
    out = os.path.join(ROOT, "real", "long")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "conversation.txt"), "w", encoding="utf-8") as f:
        f.write(f"# Long history: {len(conv)} real messages + {n} template fillers (seed {seed}). Private.\n")
        f.writelines(f"{d}: {t}\n" for d, _, t in merged)
    shutil.copy(os.path.join(ROOT, "real", "questions.txt"), os.path.join(out, "questions.txt"))
    print(f"wrote {len(merged)} messages to {out}")


if __name__ == "__main__":
    main()
