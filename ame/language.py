"""
Step 6a -- the person speaks in natural, varied language.

Until now the memory was handed tidy labels ("study_goal = computer science"). Real
people don't talk like that. This module renders every observation as a sentence
with varied phrasing, synonyms, emotional wording and vague references:

    "i reckon comp sci is the one for me"                      (study goal, a synonym)
    "Scratch what I said about uni plans -- bad day."          (a retraction, vaguely worded)
    "Don't forget this one: I performed at the school concert!!"   (a request + emotion)

How strongly something is felt is expressed through words ("honestly", "!!",
"can't stop thinking about") that only loosely track the underlying emotion, so
reading emotion from text is itself noisy -- as in real conversation.

PHRASEBOOKS. To test understanding rather than memorisation, every list of phrasings
is split in two: training lives use one half, test lives the other half -- including
synonyms the reader never saw in training ("CS" appears only in test lives). Everyday
messiness is added on top: typos, lowercase, filler words ("tbh", "lol").

The phrasing uses its own random stream, so the underlying lives, answers and all
earlier results are unchanged. Still synthetic: varied, but not real human speech.
"""
from __future__ import annotations

from typing import Dict, List

import numpy as np

from .world import Life, Observation

# how people refer to each topic (used in statements and in vague retractions)
TOPIC_WORDS: Dict[str, List[str]] = {
    "study_goal": ["what I want to study", "my degree plans", "uni plans", "what I'll study"],
    "career_goal": ["my career plans", "what I want to be", "the job thing"],
    "fitness_goal": ["my fitness goal", "the training plan", "my sport goal"],
    "favorite_sport": ["my favourite sport", "sports", "which sport I like"],
    "favorite_music": ["music", "what I listen to", "my music taste"],
    "favorite_food": ["food", "my favourite food", "what I like to eat"],
    "hobby": ["my hobby", "what I do in my free time", "my free time"],
    "feeling_about_physics": ["physics", "how I feel about physics", "the physics thing"],
    "home_city": ["where I live", "my city", "home"],
    "school": ["my school", "which school I go to", "school"],
    "pet": ["our pet", "the pet situation", "pets"],
    "best_friend": ["my best friend", "who my best friend is", "friends"],
    "grandmother": ["my grandmother", "grandma", "my gran"],
}

# several ways to say each value
VALUE_WORDS: Dict[str, List[str]] = {
    "computer science": ["computer science", "CS", "comp sci"],
    "medicine": ["medicine", "med school", "medical school"],
    "economics": ["economics", "econ"],
    "software engineer": ["software engineer", "programmer", "software developer"],
    "run a 10k": ["run a 10k", "do a 10k race"],
    "get stronger": ["get stronger", "build strength"],
    "make the school team": ["make the school team", "get onto the school team"],
    "hip-hop": ["hip-hop", "rap"],
    "love it": ["love it", "absolutely love it"],
    "dislike it": ["dislike it", "can't stand it"],
    "it's okay": ["think it's okay", "find it alright"],
    "like it": ["like it", "quite enjoy it"],
    "a dog called Max": ["a dog called Max", "Max, our dog"],
    "a cat called Luna": ["a cat called Luna", "Luna, our cat"],
    "a rabbit called Coco": ["a rabbit called Coco", "Coco, our rabbit"],
    "no pets": ["no pets", "no animals at all"],
}

TEMPLATES: Dict[str, List[str]] = {
    "study_goal": ["I want to study {v}.", "i reckon {v} is the one for me", "Thinking of applying for {v}.",
                   "{v} -- that's what I want to do at uni.", "My plan is to study {v}."],
    "career_goal": ["I think I want to become a {v}.", "Honestly I could see myself as a {v}.",
                    "Future job? Probably {v}.", "I'd love to work as a {v} one day."],
    "fitness_goal": ["My fitness goal right now is to {v}.", "Trying to {v} this year.",
                     "Goal for training: {v}."],
    "favorite_sport": ["My favourite sport is {v}.", "{v} is the best sport, no contest.",
                       "Been really into {v} lately."],
    "favorite_music": ["I've mostly been listening to {v}.", "My playlist is all {v} right now.",
                       "Can't stop playing {v}."],
    "favorite_food": ["My favourite food is {v}.", "Honestly nothing beats {v}.", "I could eat {v} every day."],
    "hobby": ["These days I spend my free time on {v}.", "Been doing a lot of {v} recently.",
              "My new thing is {v}."],
    "feeling_about_physics": ["Physics? Honestly, I {v}.", "About physics -- I {v}.", "Physics class: I {v}."],
    "home_city": ["I live in {v}.", "Home is {v}.", "Back in {v} now."],
    "school": ["I go to {v}.", "At {v} we have exams soon.", "My school is {v}."],
    "pet": ["At home we have {v}.", "We've got {v}.", "Our house has {v}."],
    "best_friend": ["My best friend is {v}.", "{v} is my closest friend.", "Hanging out with {v} again, my best mate."],
    "grandmother": ["My grandmother is {v}.", "Grandma is {v}.", "Update on my gran: she's {v}."],
}
RETRACT = ["Actually, forget what I said about {t}.", "Ignore my comment about {t}, I didn't mean it.",
           "Scratch what I said about {t} -- bad day.", "I was just annoyed when I talked about {t}, ignore that.",
           "Not true what I said earlier about {t}."]
EPISODE = ["Today I {w}.", "So today I {w}.", "Guess what, I {w}", "Quick update: I {w}.", "{W} today."]
REMEMBER = ["Please remember this: ", "Don't forget this one: ", "This matters to me: ",
            "Keep this in mind: "]
STRONG = ["!!", " -- I can't stop thinking about it.", ", honestly it was huge.", "! Still buzzing."]
MILD = [", which was nice.", ".", " I guess."]


FILLERS = ["tbh ", "lol ", "ok so ", "honestly ", "idk, ", "anyway "]


def _half(options, book):
    """Training lives see the even-numbered phrasings, test lives the odd-numbered ones."""
    options = list(options)
    if len(options) < 2:
        return options
    return options[0::2] if book == "train" else options[1::2]


def _synonyms(value, book):
    """The plain name is always possible; extra synonyms are split between the books."""
    words = VALUE_WORDS.get(value, [value])
    return [words[0]] + _half(words[1:], book) if len(words) > 1 else words


def _messy(s, rng):
    """Everyday messiness: filler words, lowercase, the odd typo."""
    if rng.random() < 0.15:
        s = str(rng.choice(FILLERS)) + s[0].lower() + s[1:]
    if rng.random() < 0.2:
        s = s.lower()
    if rng.random() < 0.1 and len(s) > 8:
        i = int(rng.integers(1, len(s) - 2))
        s = s[:i] + s[i + 1] + s[i] + s[i + 2:]           # swap two letters
    return s


def render(o: Observation, rng, book: str = "train") -> str:
    """One observation as a natural sentence, using the given phrasebook."""
    return _messy(_render(o, rng, book), rng)


def _render(o: Observation, rng, book: str) -> str:
    if o.kind == "retraction":
        return str(rng.choice(_half(RETRACT, book))).format(t=rng.choice(_half(TOPIC_WORDS[o.slot], book)))
    if o.category == "episode":
        what = o.value
        s = str(rng.choice(_half(EPISODE, book))).format(w=what, W=what[0].upper() + what[1:])
        s = s.rstrip(".")
        if o.emotion > 0.65 and rng.random() < 0.8:
            s += str(rng.choice(_half(STRONG, book)))
        elif rng.random() < 0.5:
            s += str(rng.choice(_half(MILD, book)))
        else:
            s += "."
        if o.remember_request:
            s = str(rng.choice(_half(REMEMBER, book))) + s[0].lower() + s[1:]
        return s
    word = str(rng.choice(_synonyms(o.value, book)))
    s = str(rng.choice(_half(TEMPLATES[o.slot], book))).format(v=word)
    if o.emotion > 0.5 and rng.random() < 0.6:          # outbursts and big news sound emphatic
        s = s.rstrip(".") + str(rng.choice(_half(["!!", "! Seriously.", " -- I mean it."], book)))
    return s


def book_for(life: Life) -> str:
    """Training lives (seeds below 1000) speak with the training phrasebook."""
    return "train" if life.seed < 1000 else "test"


def speak(life: Life, book: str = None) -> List[str]:
    """Every observation of a life as a sentence (reproducible, independent stream)."""
    rng = np.random.default_rng([life.seed, 13])
    book = book or book_for(life)
    return [render(o, rng, book) for o in life.observations]
