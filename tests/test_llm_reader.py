"""The open-world reader, tested with a fake LLM (no key, no network)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.llm_reader import OpenReader, SchemaRegistry  # noqa: E402
from ame.systems.adaptive import version  # noqa: E402


def fact(topic, value, emotion=0.2, category="goal", remember=False):
    return {"kind": "fact", "topic": topic, "value": value, "category": category,
            "emotion": emotion, "remember_request": remember}


# What a language model would plausibly return for each message / question.
MESSAGES = {
    "I want to study medicine.": [fact("study_goal", "medicine")],
    "Med school is the plan.": [fact("study_goal", "Medicine")],
    "Honestly, computer science instead.": [fact("what_i_want_to_study", "computer science", 0.6)],
    "CS for sure now.": [fact("study_goal", "computer science")],
    "Arctic Monkeys are my favourite band.": [fact("favorite_band", "Arctic Monkeys", category="preference")],
    "The band I like most is Arctic Monkeys.": [fact("favourite_band", "arctic monkeys", category="preference")],
    "Please remember: my sister Daphne starts school!": [
        fact("sister_name", "Daphne", 0.8, "relationship", True),
        {"kind": "event", "topic": "event", "value": "sister Daphne starts school", "category": "event",
         "emotion": 0.8, "remember_request": True}],
    "I won the chess final!!": [{"kind": "event", "topic": "event", "value": "won the chess final",
                                 "category": "event", "emotion": 0.95, "remember_request": False}],
    "I hate physics.": [fact("feeling_about_physics", "hate it", 0.9, "preference")],
    "Ignore what I said about physics.": [{"kind": "retraction", "topic": "physics", "value": None,
                                           "category": "preference", "emotion": 0.3,
                                           "remember_request": False}],
}
QUESTIONS = {
    "What do I want to study?": {"kind": "current", "topic": "study_goal"},
    "What did I want to study at the start?": {"kind": "past", "topic": "study_goal", "about_date": "2026-01-02"},
    "What have I considered studying?": {"kind": "considered", "topic": "what_i_study"},
    "Favourite band?": {"kind": "current", "topic": "favorite_band"},
    "Sister's name?": {"kind": "current", "topic": "sister_name"},
    "What happened at chess?": {"kind": "event", "event_hint": "chess final"},
    "What's my dog called?": {"kind": "current", "topic": "dog_name"},
}


SAME = {frozenset(("what i want to study", "study goal"))}      # what an LLM judge would say


class FakeLLM:
    def json(self, prompt):
        if prompt.startswith("Do these two names"):
            a = prompt.split("A: ")[1].splitlines()[0].strip()
            b = prompt.split("B: ")[1].strip()
            return {"same": frozenset((a, b)) in SAME}
        text = prompt.rsplit("Message: ", 1)[-1].rsplit("Question: ", 1)[-1].strip()
        if text in MESSAGES:
            return {"items": MESSAGES[text]}
        return QUESTIONS.get(text, {})


class TestOpenReader(unittest.TestCase):
    def setUp(self):
        self.r = OpenReader(FakeLLM())
        self.m = version(5)
        self.m.reset()
        script = [(1, "I want to study medicine."), (2, "Med school is the plan."),
                  (3, "Arctic Monkeys are my favourite band."),
                  (4, "Please remember: my sister Daphne starts school!"),
                  (40, "Honestly, computer science instead."), (41, "CS for sure now."),
                  (42, "Honestly, computer science instead."),
                  (50, "The band I like most is Arctic Monkeys."), (60, "I won the chess final!!")]
        for day, text in script:
            self.m.advance(day)
            for o in self.r.read(text, day):
                self.m.observe(o)
        self.m.advance(70)

    def ask(self, text):
        q = self.r.question(text, 70, "2026-03-11", engine=self.m,
                            date_to_day=lambda d: 1.0)
        return None if q is None else self.m.answer(q)

    def test_topics_are_created_and_merged_by_meaning(self):
        topics = set(self.r.schemas.topics)
        self.assertIn("study_goal", topics)
        self.assertIn("sister_name", topics)              # a topic nobody pre-defined
        self.assertNotIn("what_i_want_to_study", topics)  # assimilated into study_goal
        self.assertNotIn("favourite_band", topics)        # assimilated into favorite_band

    def test_same_value_different_spelling_is_not_a_change(self):
        self.assertEqual(self.r.schemas.topics["favorite_band"]["values"].keys(), {"Arctic Monkeys"})
        self.assertEqual(self.m.topics["favorite_band"].n_changes, 0)

    def test_answers_open_world_questions(self):
        self.assertEqual(self.ask("What do I want to study?"), "computer science")
        self.assertEqual(self.ask("What did I want to study at the start?"), "medicine")
        self.assertEqual(set(self.ask("What have I considered studying?")),
                         {"medicine", "computer science"})
        self.assertEqual(self.ask("Favourite band?"), "Arctic Monkeys")
        self.assertEqual(self.ask("Sister's name?"), "Daphne")
        self.assertEqual(self.ask("What happened at chess?"), "won the chess final")
        self.assertIsNone(self.ask("What's my dog called?"))

    def test_retraction_reaches_the_right_topic(self):
        r = OpenReader(FakeLLM(), SchemaRegistry())
        m = version(5)
        m.reset()
        for day, text in ((1, "I hate physics."), (2, "Ignore what I said about physics.")):
            for o in r.read(text, day):
                m.observe(o)
        self.assertNotIn("physics", r.schemas.topics)     # 'physics' merged into feeling_about_physics


if __name__ == "__main__":
    unittest.main()
