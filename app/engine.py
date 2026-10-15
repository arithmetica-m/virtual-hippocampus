"""
The app's back end: connects the two screens (memory panel, family view) to the person-fitted
memory model (ame/person/).

Everything is stored on this computer, in data/app/ (kept out of git):
  db.json       memories, visits, answers, daily plans, the estimate history
  engine.pkl    the model's current state
  media/        photos and recorded voices
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.person.estimator import Estimator  # noqa: E402
from ame.person.planner import Planner  # noqa: E402

PER_DAY = 3


def _level(x) -> float:
    """1-5 rating from the family -> 0..1."""
    return (min(max(int(x), 1), 5) - 1) / 4.0


class MemoryApp:
    def __init__(self, root: str):
        self.root = root
        self.media = os.path.join(root, "media")
        os.makedirs(self.media, exist_ok=True)
        self.db_path = os.path.join(root, "db.json")
        self.engine_path = os.path.join(root, "engine.pkl")
        if os.path.exists(self.db_path):
            self.db = json.load(open(self.db_path, encoding="utf-8"))
        else:
            self.db = {"person": {"name": "", "place": "", "start": dt.date.today().isoformat()},
                       "memories": [], "visits": [], "answers": [], "plans": {}, "history": []}
        if os.path.exists(self.engine_path):
            with open(self.engine_path, "rb") as f:
                self.est, self.planner = pickle.load(f)
        else:
            self.est = Estimator(np.zeros(0), np.zeros(0), n=400)
            self.planner = Planner("model", np.zeros(0), PER_DAY)

    # ------------------------------------------------------------------ time
    def start(self) -> dt.date:
        return dt.date.fromisoformat(self.db["person"]["start"])

    def day_index(self, on: dt.date | None = None) -> int:
        return ((on or dt.date.today()) - self.start()).days

    def catch_up(self, on: dt.date | None = None):
        """Advance the model night by night to today, recording its estimate each day."""
        while self.est.day < self.day_index(on):
            self.est.end_day()
            if len(self.est.formed):
                m, lo, hi = self.est.stage()
                date = (self.start() + dt.timedelta(days=int(self.est.day))).isoformat()
                self.db["history"].append({"date": date, "estimate": m, "low": lo, "high": hi})

    def save(self):
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(self.db, f, ensure_ascii=False, indent=1)
        with open(self.engine_path, "wb") as f:
            pickle.dump((self.est, self.planner), f)

    # ------------------------------------------------------------------ family actions
    def set_person(self, name: str, place: str):
        self.db["person"].update(name=name.strip(), place=place.strip())
        self.save()

    def _store_file(self, data_url: str | None, stem: str) -> str | None:
        if not data_url or "," not in data_url:
            return None
        head, b64 = data_url.split(",", 1)
        ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/svg+xml": "svg",
               "audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/mpeg": "mp3"}
        kind = head.split(":")[1].split(";")[0] if ":" in head else ""
        name = f"{stem}.{ext.get(kind, 'bin')}"
        with open(os.path.join(self.media, name), "wb") as f:
            f.write(base64.b64decode(b64))
        return name

    def add_memory(self, m: dict, on: dt.date | None = None) -> int:
        """m: title, story, people, kind ('life' | 'event'), year or date, importance and emotion
        (1-5), and optionally photo / voice as data URLs."""
        self.catch_up(on)
        if m.get("kind") == "event":
            when = dt.date.fromisoformat(m["date"])
        else:
            when = dt.date(int(m["year"]), 6, 1)
        formed = float((when - self.start()).days)
        mid = len(self.db["memories"])
        col = self.est.add_memory(formed, _level(m.get("emotion", 3)))
        self.planner.add(_level(m.get("importance", 3)))
        self.db["memories"].append({
            "id": mid, "col": col, "title": m.get("title", "").strip(), "story": m.get("story", "").strip(),
            "people": m.get("people", "").strip(), "kind": m.get("kind", "life"),
            "when": when.isoformat(), "year": when.year, "formed": formed,
            "importance": int(m.get("importance", 3)), "emotion": int(m.get("emotion", 3)),
            "photo": self._store_file(m.get("photo"), f"photo-{mid}"),
            "voice": self._store_file(m.get("voice"), f"voice-{mid}"),
            "voice_by": m.get("voice_by", "").strip()})
        self.db["plans"].pop((on or dt.date.today()).isoformat(), None)   # re-plan with the new memory
        self.save()
        return mid

    def add_visit(self, date: str, who: str):
        self.db["visits"].append({"date": date, "who": who.strip()})
        self.save()

    # ------------------------------------------------------------------ the memory panel
    def orientation(self, on: dt.date | None = None) -> dict:
        now = dt.datetime.now()
        today = on or now.date()
        part = "morning" if now.hour < 12 else "afternoon" if now.hour < 18 else "evening"
        upcoming = sorted((v for v in self.db["visits"] if v["date"] >= today.isoformat()),
                          key=lambda v: v["date"])
        visit = None
        if upcoming:
            v = upcoming[0]
            d = dt.date.fromisoformat(v["date"])
            visit = {"who": v["who"], "when": "today" if d == today else
                     "tomorrow" if d == today + dt.timedelta(days=1) else d.strftime("%A")}
        return {"name": self.db["person"]["name"], "place": self.db["person"]["place"],
                "date": today.strftime("%A %d %B %Y").replace(" 0", " "), "part": part, "visit": visit}

    def today(self, on: dt.date | None = None) -> dict:
        """Today's memories for the panel (the same all day once chosen)."""
        self.catch_up(on)
        key = (on or dt.date.today()).isoformat()
        active = self.est.formed <= self.est.day
        if key not in self.db["plans"] and active.any():
            cols = self.planner.choose(float(self.est.day), active, self.est)
            by_col = {m["col"]: m["id"] for m in self.db["memories"]}
            self.db["plans"][key] = [by_col[c] for c in cols[:min(PER_DAY, int(active.sum()))]]
            self.save()
        answered = {a["memory"] for a in self.db["answers"] if a["date"] == key}
        cards = [self._card(self.db["memories"][i]) for i in self.db["plans"].get(key, [])
                 if i not in answered]
        return {"orientation": self.orientation(on), "cards": cards}

    def _card(self, m: dict) -> dict:
        when = (f"in {m['year']}" if m["kind"] == "life"
                else dt.date.fromisoformat(m["when"]).strftime("on %A %d %B").replace(" 0", " "))
        return {"id": m["id"], "title": m["title"], "story": m["story"], "people": m["people"],
                "when": when, "photo": m["photo"], "voice": m["voice"], "voice_by": m["voice_by"]}

    def answer(self, memory_id: int, familiar: bool, on: dt.date | None = None):
        """The person's answer to 'does this feel familiar?' -- the signal the model learns from."""
        self.catch_up(on)
        m = self.db["memories"][memory_id]
        self.est.update(m["col"], bool(familiar))
        self.planner.feedback(m["col"], float(self.est.day), bool(familiar))
        self.db["answers"].append({"date": (on or dt.date.today()).isoformat(), "memory": memory_id,
                                   "familiar": bool(familiar)})
        self.save()

    # ------------------------------------------------------------------ the family view
    def family(self, on: dt.date | None = None) -> dict:
        self.catch_up(on)
        mems = self.db["memories"]
        if not mems:
            return {"person": self.db["person"], "memories": [], "groups": {}, "history": [],
                    "week": None, "plan": [], "visits": self.db["visits"]}
        q = self.est.recall_probability()
        active = self.est.formed <= self.est.day
        rows = []
        for m in mems:
            if not active[m["col"]]:
                continue
            p = float(q[m["col"]])
            rows.append({"id": m["id"], "title": m["title"], "kind": m["kind"], "year": m["year"],
                         "photo": m["photo"], "chance": round(p, 2),
                         "group": "strong" if p >= 0.7 else "fading" if p >= 0.3 else "hard"})
        groups = {g: sorted([r for r in rows if r["group"] == g], key=lambda r: -r["chance"])
                  for g in ("strong", "fading", "hard")}
        recent = [r["chance"] for r in rows if r["kind"] == "event"]
        older = [r["chance"] for r in rows if r["kind"] == "life"]
        today = (on or dt.date.today())
        week = [a for a in self.db["answers"] if a["date"] > (today - dt.timedelta(days=7)).isoformat()]
        m_, lo, hi = self.est.stage()
        key = today.isoformat()
        plan = [{"title": mems[i]["title"], "chance": round(float(q[mems[i]["col"]]), 2)}
                for i in self.db["plans"].get(key, [])]
        return {"person": self.db["person"], "groups": groups,
                "recent_avg": round(float(np.mean(recent)), 2) if recent else None,
                "older_avg": round(float(np.mean(older)), 2) if older else None,
                "estimate": {"value": m_, "low": lo, "high": hi, "settled": (hi - lo) < 0.25},
                "history": self.db["history"][-120:],
                "week": {"shown": len(week), "familiar": sum(a["familiar"] for a in week)},
                "plan": plan, "visits": sorted(self.db["visits"], key=lambda v: v["date"])[-5:],
                "count": len(mems)}
