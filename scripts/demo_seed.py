"""Build a DEMO of the memory panel app: a fictional person, family and memories, and 60 days of
simulated use. A simulated patient (ame/person/model.py) gives the answers, so the family view
has a history to show. Everything here is invented; no real person's data is used.

    python scripts/demo_seed.py           # writes data/app_demo/
    set MEMORY_APP_DATA=data/app_demo  &&  python app/server.py      (Windows cmd)
"""
import base64
import datetime as dt
import os
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "app"))

import numpy as np  # noqa: E402

from ame.person.model import Params, SimPatient  # noqa: E402
from engine import MemoryApp, _level  # noqa: E402

DAYS = 60
COLOURS = ["#E3EFEC", "#FBF0DD", "#F1EAF4", "#EAF3DE", "#E6F1FB", "#FAECE7"]

LIFE = [  # title, people, year, story, importance, emotion
    ("Your wedding day", "Nikos", 1974, "You danced all night in the village square.", 5, 5),
    ("Anna is born", "Anna", 1977, "A summer baby with dark curls.", 5, 5),
    ("Yiannis is born", "Yiannis", 1980, "He cried all the way home from the hospital.", 5, 4),
    ("The bakery on Ermou Street", "Nikos", 1983, "You opened it together. Bread at five every morning.", 4, 3),
    ("Your first trip to Athens", "Your sister Eleftheria", 1969, "You saw the Acropolis at sunset.", 3, 4),
    ("Grandmother's lemon tree", "", 1958, "You climbed it every summer at the village house.", 3, 3),
    ("Anna's graduation", "Anna, Nikos", 1999, "She studied to be a teacher.", 4, 4),
    ("Yiannis's wedding", "Yiannis, Sofia", 2008, "A big wedding by the sea.", 4, 4),
    ("Your granddaughter Eleni", "Eleni", 2012, "Your first grandchild. She loves your koulourakia.", 5, 5),
    ("The trip to London", "Anna", 2015, "Red buses and so much rain.", 2, 2),
    ("Nikos retires", "Nikos", 2016, "A party at the bakery with all the regulars.", 3, 3),
    ("Moving to Olive Grove House", "Anna, Yiannis", 2025, "Your room looks over the garden.", 4, 3),
]
EVENTS = [  # title, people, day of the 60, story, importance, emotion
    ("Anna visited with flowers", "Anna", 5, "Yellow roses for your window.", 3, 3),
    ("Your name day", "the whole family", 12, "Cake in the garden room.", 4, 4),
    ("Music afternoon at the house", "", 20, "Everyone sang old songs.", 2, 3),
    ("Eleni's school play", "Eleni", 27, "She played a tree and waved at you.", 4, 4),
    ("Yiannis brought photos", "Yiannis", 33, "Old pictures from the bakery.", 3, 3),
    ("A walk to the harbour", "Anna", 41, "You saw the fishing boats.", 3, 3),
    ("Your sister phoned", "Eleftheria", 48, "She is coming to visit in spring.", 4, 4),
    ("New neighbour, Kyria Rena", "Rena", 55, "She plays backgammon with you.", 2, 2),
]


def picture(word: str, colour: str) -> str:
    """A calm placeholder picture (a real family would add real photos)."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500"><rect width="800" height="500" '
           f'fill="{colour}"/><text x="400" y="270" font-family="Georgia, serif" font-size="64" '
           f'text-anchor="middle" fill="#3D3A33">{word}</text></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def main():
    out = os.path.join(ROOT, "data", "app_demo")
    shutil.rmtree(out, ignore_errors=True)
    app = MemoryApp(out)
    start = dt.date.today() - dt.timedelta(days=DAYS)
    app.db["person"] = {"name": "Despina", "place": "Olive Grove House", "start": start.isoformat()}

    for k, (title, people, year, story, imp, emo) in enumerate(LIFE):
        app.add_memory({"title": title, "people": people, "kind": "life", "year": year, "story": story,
                        "importance": imp, "emotion": emo,
                        "photo": picture(title.split()[-1].strip("'s").title(), COLOURS[k % 6])}, on=start)

    # the simulated patient sees the same memories in the same order as the model's columns
    formed = [float((dt.date(y, 6, 1) - start).days) for _, _, y, _, _, _ in LIFE] + [float(d) for _, _, d, _, _, _ in EVENTS]
    emotion = [_level(e) for *_, e in LIFE] + [_level(e) for *_, e in EVENTS]
    patient = SimPatient(np.array(formed), np.array(emotion), s0=0.32, r=0.0012, prm=Params(),
                         rng=np.random.default_rng(7))
    for day in range(DAYS):
        on = start + dt.timedelta(days=day)
        for k, (title, people, d, story, imp, emo) in enumerate(EVENTS):
            if d == day:
                app.add_memory({"title": title, "people": people, "kind": "event", "date": on.isoformat(),
                                "story": story, "importance": imp, "emotion": emo,
                                "photo": picture(title.split()[0], COLOURS[(k + 3) % 6])}, on=on)
        if day % 14 == 3:
            app.add_visit((on + dt.timedelta(days=2)).isoformat(), "Anna")
        for card in app.today(on)["cards"]:
            col = app.db["memories"][card["id"]]["col"]
            app.answer(card["id"], patient.show(col), on=on)
        patient.end_day()
    app.add_visit((dt.date.today() + dt.timedelta(days=2)).isoformat(), "Anna")
    app.save()
    m, lo, hi = app.est.stage()
    print(f"Demo written to {out}: {len(app.db['memories'])} memories, {len(app.db['answers'])} answers.")
    print(f"Simulated patient's true stage now {patient.s:.2f}; the model estimates {m:.2f} ({lo:.2f}-{hi:.2f}).")


if __name__ == "__main__":
    main()
