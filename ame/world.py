"""
Step 1 -- the simulated life and its answer key.

A memory system can only be judged against a truth it does not see. This module
generates a year in the life of a simulated person as a stream of things they
*say* (observations), while secretly recording what is actually *true* each day.
Questions (queries) are then asked at various days, each with a known correct
answer. Every memory system is graded on exactly the same lives and questions.

Realistic complications built in:
  * people change their minds             (goals and preferences change)
  * people repeat what matters to them    (important topics are mentioned more)
  * people say things they don't mean     (misleading statements, "noise")
  * people sometimes take it back         (explicit retractions)
  * some moments matter far more than others (emotional salience)
  * sometimes people say "remember this"  (explicit requests)

Nothing here uses an AI model: everything is structured, reproducible from a
seed, and fast enough to generate thousands of lives.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

CATEGORIES = ("goal", "preference", "fact", "relationship", "episode")


# --------------------------------------------------------------------- the person
@dataclass(frozen=True)
class SlotSpec:
    """One thing about the person that can be true or false on a given day."""
    name: str
    category: str
    values: Tuple[str, ...]
    importance: float     # 0-1: how much it matters, and how often it is asked about
    change_rate: float    # expected genuine changes per year
    mention_rate: float   # expected mentions per week
    template: str         # how the person says it


SLOT_CATALOG: Tuple[SlotSpec, ...] = (
    SlotSpec("study_goal", "goal",
             ("medicine", "computer science", "law", "architecture", "physics", "economics"),
             0.9, 1.5, 1.2, "I want to study {value}."),
    SlotSpec("career_goal", "goal",
             ("doctor", "software engineer", "lawyer", "architect", "researcher", "teacher"),
             0.8, 1.0, 0.6, "I think I want to become a {value}."),
    SlotSpec("fitness_goal", "goal",
             ("run a 10k", "learn to swim", "get stronger", "make the school team"),
             0.5, 1.5, 0.5, "My fitness goal right now is to {value}."),
    SlotSpec("favorite_sport", "preference",
             ("football", "basketball", "tennis", "swimming", "volleyball"),
             0.4, 0.7, 0.8, "My favourite sport is {value}."),
    SlotSpec("favorite_music", "preference",
             ("pop", "rock", "classical", "jazz", "hip-hop"),
             0.3, 0.8, 0.5, "I've mostly been listening to {value}."),
    SlotSpec("favorite_food", "preference",
             ("pasta", "sushi", "souvlaki", "pizza", "curry"),
             0.2, 0.8, 0.4, "My favourite food is {value}."),
    SlotSpec("hobby", "preference",
             ("piano", "painting", "chess", "photography", "coding"),
             0.6, 0.8, 0.8, "These days I spend my free time on {value}."),
    SlotSpec("feeling_about_physics", "preference",
             ("love it", "like it", "it's okay", "dislike it"),
             0.5, 0.6, 0.5, "Physics? Honestly, I {value}."),
    SlotSpec("home_city", "fact",
             ("Paphos", "Limassol", "Nicosia", "Larnaca"),
             0.7, 0.1, 0.2, "I live in {value}."),
    SlotSpec("school", "fact",
             ("the English School", "the Grammar School", "the Lyceum", "the International School"),
             0.6, 0.1, 0.3, "I go to {value}."),
    SlotSpec("pet", "fact",
             ("a dog called Max", "a cat called Luna", "a rabbit called Coco", "no pets"),
             0.4, 0.2, 0.3, "At home we have {value}."),
    SlotSpec("best_friend", "relationship",
             ("Eleni", "Andreas", "Sofia", "Nikos", "Katerina"),
             0.8, 0.5, 0.6, "My best friend is {value}."),
    SlotSpec("grandmother", "relationship",
             ("doing well", "unwell", "recovering", "much better"),
             0.9, 1.0, 0.4, "My grandmother is {value}."),
)
SLOTS: Dict[str, SlotSpec] = {s.name: s for s in SLOT_CATALOG}

# one-off events: (description, salience range). Most days are forgettable.
TRIVIAL_EPISODES = ("had {food} for lunch", "watched a film", "took the bus home late",
                    "went shopping for stationery", "stayed up studying", "cleaned my room")
MEANINGFUL_EPISODES = ("won the regional chess final", "had a big argument with {friend}",
                       "went to {place} with my grandmother", "got my exam results back",
                       "performed at the school concert", "visited a university open day")
PLACES = ("the beach", "the mountains", "the old harbour", "the museum")
FRIENDS = ("Eleni", "Andreas", "Sofia", "Nikos")
FOODS = ("pasta", "sushi", "souvlaki", "pizza")


# --------------------------------------------------------------------- data types
@dataclass
class Observation:
    """What the memory system is told. It never sees the hidden fields."""
    id: int
    day: float
    slot: str                   # "study_goal", or "episode:17"
    value: Optional[str]
    category: str
    text: str
    emotion: float              # observable emotional intensity cue (noisy), 0-1
    remember_request: bool = False
    retracts: Optional[int] = None    # id of an earlier observation being taken back
    # ---- hidden ground truth, for the grader only ----
    kind: str = "state"         # state | change | noise | retraction | episode
    true_salience: float = 0.0


@dataclass
class Query:
    """A question with a known correct answer."""
    day: float
    qtype: str                  # current | past | episode | unknown
    slot: str
    answer: Optional[str]       # None means the right answer is "I don't know"
    weight: float               # how much getting it right matters
    at_day: Optional[float] = None    # for "past" questions: value as of this day
    accept: Tuple[str, ...] = ()      # "context" questions: every acceptable answer


@dataclass
class Life:
    seed: int
    days: int
    observations: List[Observation]
    queries: List[Query]
    timelines: Dict[str, List[Tuple[float, str]]]   # slot -> [(from_day, value)]
    episodes: Dict[str, Tuple[float, str, float]]   # "episode:k" -> (day, what, salience)
    context_queries: List[Query] = field(default_factory=list)
    gist_queries: List[Query] = field(default_factory=list)

    def truth(self, slot: str, day: float) -> Optional[str]:
        """What was actually true about `slot` on `day` (None if it didn't exist yet)."""
        if slot.startswith("episode:"):
            ep = self.episodes.get(slot)
            return ep[1] if ep and ep[0] <= day else None
        value = None
        for start, v in self.timelines.get(slot, []):
            if start <= day:
                value = v
        return value

    def summary(self) -> dict:
        kinds = {}
        for o in self.observations:
            kinds[o.kind] = kinds.get(o.kind, 0) + 1
        qtypes = {}
        for q in self.queries:
            qtypes[q.qtype] = qtypes.get(q.qtype, 0) + 1
        return {"seed": self.seed, "days": self.days, "observations": len(self.observations),
                "by_kind": kinds, "queries": len(self.queries), "by_query_type": qtypes,
                "true_changes": sum(len(t) - 1 for t in self.timelines.values()),
                "episodes": len(self.episodes)}


@dataclass
class LifeConfig:
    days: int = 365
    noise_rate: float = 0.04          # misleading statements per slot per week
    retract_prob: float = 0.5         # chance a misleading statement is later taken back
    episodes_per_week: float = 3.0
    meaningful_share: float = 0.2     # share of episodes that really matter
    remember_request_prob: float = 0.15   # of meaningful episodes
    emotion_noise: float = 0.15       # how imperfectly emotion reveals true salience
    n_queries: int = 250
    query_mix: Tuple[float, float, float, float] = (0.45, 0.2, 0.3, 0.05)  # cur/past/ep/unknown
    change_burst: float = 3.0         # people talk more about something that just changed
    min_change_gap: float = 21.0      # days between genuine changes of the same thing
    n_context_queries: int = 40       # "what else happened around <important moment>?"
    n_gist_queries: int = 40          # conclusions: "what has she considered?", "how settled?"
    episode_query_bias: float = 1.0   # 1 = asks mostly about meaningful moments (default);
                                      # 0 = asks about everyday moments just as often
    dramatic: bool = False            # a "dramatic" person: trivial moments SOUND emotional,
                                      # meaningful ones are said calmly (but often flagged
                                      # with "please remember this")
    context_window: float = 2.0       # days either side that count as "around"


# --------------------------------------------------------------------- generator
def generate_life(seed: int, config: Optional[LifeConfig] = None) -> Life:
    cfg = config or LifeConfig()
    rng = np.random.default_rng(seed)
    obs: List[Observation] = []
    timelines: Dict[str, List[Tuple[float, str]]] = {}

    def emit(**kw):
        obs.append(Observation(id=-1, **kw))
        return obs[-1]

    # ---- slots: true timeline, mentions, changes, misleading statements
    for spec in SLOT_CATALOG:
        first = float(rng.uniform(0, 60))           # when the topic first comes up
        value = str(rng.choice(spec.values))
        timeline = [(0.0, value)]
        # genuine changes: a Poisson process after the topic first appears
        t = first
        while True:
            # at least `min_change_gap` days between genuine changes of mind
            t += cfg.min_change_gap + (rng.exponential(365.0 / spec.change_rate)
                                       if spec.change_rate > 0 else np.inf)
            if t >= cfg.days:
                break
            new = str(rng.choice([v for v in spec.values if v != timeline[-1][1]]))
            timeline.append((float(t), new))
        timelines[spec.name] = timeline
        change_days = [d for d, _ in timeline[1:]]

        # mentions: base rate, boosted for two weeks after each change
        t = first
        emitted_first = False
        while t < cfg.days:
            v = _value_at(timeline, t)
            is_change = any(abs(t - d) < 1e-9 for d in change_days)
            emit(day=t, slot=spec.name, value=v, category=spec.category,
                 text=spec.template.format(value=v),
                 emotion=_noisy(rng, 0.2 + 0.4 * is_change, cfg.emotion_noise),
                 kind="change" if is_change else "state",
                 true_salience=spec.importance)
            emitted_first = True
            rate = spec.mention_rate / 7.0
            if any(0 <= t - d < 14 for d in change_days):
                rate *= cfg.change_burst
            nxt = t + rng.exponential(1.0 / rate)
            # a change is always announced the day it happens
            upcoming = [d for d in change_days if t < d <= nxt]
            t = upcoming[0] if upcoming else nxt
        assert emitted_first

        # misleading statements ("I hate physics" after one bad lesson)
        t = first
        while True:
            t += rng.exponential(7.0 / cfg.noise_rate)
            if t >= cfg.days:
                break
            truth = _value_at(timeline, t)
            wrong = str(rng.choice([v for v in spec.values if v != truth]))
            noisy = emit(day=float(t), slot=spec.name, value=wrong, category=spec.category,
                         text=spec.template.format(value=wrong),
                         emotion=_noisy(rng, 0.6, cfg.emotion_noise),
                         kind="noise", true_salience=0.0)
            if rng.random() < cfg.retract_prob:
                rd = float(t + rng.uniform(0.5, 10))
                if rd < cfg.days:
                    emit(day=rd, slot=spec.name, value=None, category=spec.category,
                         text=f"Actually, forget what I said about my {spec.name.replace('_', ' ')}"
                              f" -- I didn't really mean it.",
                         emotion=_noisy(rng, 0.3, cfg.emotion_noise),
                         kind="retraction", retracts=id(noisy))   # resolved below

    # ---- episodes: one-off events
    episodes: Dict[str, Tuple[float, str, float]] = {}
    n_ep = rng.poisson(cfg.episodes_per_week * cfg.days / 7)
    for k in range(n_ep):
        day = float(rng.uniform(0, cfg.days))
        meaningful = rng.random() < cfg.meaningful_share
        if meaningful:
            what = str(rng.choice(MEANINGFUL_EPISODES))
            sal = float(rng.uniform(0.7, 1.0))
        else:
            what = str(rng.choice(TRIVIAL_EPISODES))
            sal = float(rng.uniform(0.0, 0.25))
        what = what.format(food=rng.choice(FOODS), friend=rng.choice(FRIENDS),
                           place=rng.choice(PLACES))
        key = f"episode:{k}"
        episodes[key] = (day, what, sal)
        remember = bool(meaningful and rng.random() < cfg.remember_request_prob)
        felt = (1.0 - 0.6 * sal) if cfg.dramatic else sal     # how emotional it SOUNDS
        emit(day=day, slot=key, value=what, category="episode",
             text=("Please remember this: " if remember else "Today I ") + what + ".",
             emotion=_noisy(rng, felt, cfg.emotion_noise), remember_request=remember,
             kind="episode", true_salience=sal)

    # ---- order by time, assign ids, resolve retraction links
    obs.sort(key=lambda o: o.day)
    py_to_id = {}
    for i, o in enumerate(obs):
        o.id = i
        py_to_id[id(o)] = i
    for o in obs:
        if o.kind == "retraction":
            o.retracts = py_to_id[o.retracts]

    queries = _make_queries(rng, cfg, obs, timelines, episodes)
    # separate random stream: adding context questions leaves everything above identical
    context = _make_context_queries(np.random.default_rng([seed, 7]), cfg, episodes)
    gist = _make_gist_queries(np.random.default_rng([seed, 11]), cfg, obs, timelines)
    return Life(seed=seed, days=cfg.days, observations=obs, queries=queries,
                timelines=timelines, episodes=episodes, context_queries=context,
                gist_queries=gist)


def generate_lives(n: int, seed: int = 0, config: Optional[LifeConfig] = None) -> List[Life]:
    return [generate_life(seed + i, config) for i in range(n)]


# --------------------------------------------------------------------- questions
def _make_queries(rng, cfg, obs, timelines, episodes) -> List[Query]:
    first_mention = {}
    for o in obs:
        if o.kind in ("state", "change"):
            first_mention.setdefault(o.slot, o.day)
    changed = [s for s, t in timelines.items() if len(t) > 1]
    queries: List[Query] = []
    kinds = ("current", "past", "episode", "unknown")
    for _ in range(cfg.n_queries):
        day = float(rng.uniform(30, cfg.days))
        qtype = kinds[rng.choice(4, p=cfg.query_mix)]
        if qtype == "current":
            known = [s for s, d in first_mention.items()
                     if d <= day and not s.startswith("episode:")]
            if not known:
                continue
            w = np.array([SLOTS[s].importance for s in known])
            slot = known[rng.choice(len(known), p=w / w.sum())]
            queries.append(Query(day, "current", slot, _value_at(timelines[slot], day),
                                 SLOTS[slot].importance))
        elif qtype == "past":
            cands = [s for s in changed if first_mention.get(s, np.inf) < day
                     and any(first_mention[s] < d < day for d, _ in timelines[s][1:])]
            if not cands:
                continue
            slot = str(rng.choice(cands))
            at = float(rng.uniform(first_mention[slot], day))
            queries.append(Query(day, "past", slot, _value_at(timelines[slot], at),
                                 0.5 * SLOTS[slot].importance, at_day=at))
        elif qtype == "episode":
            past = [(k, v) for k, v in episodes.items() if v[0] < day]
            if not past:
                continue
            # people refer back to meaningful moments far more than to lunch
            # (episode_query_bias < 1: this person also asks about everyday moments)
            b = cfg.episode_query_bias
            w = np.array([0.05 + b * v[2] + (1 - b) * 0.5 for _, v in past])
            k, (d, what, sal) = past[rng.choice(len(past), p=w / w.sum())]
            queries.append(Query(day, "episode", k, what, 0.2 + 0.8 * (b * sal + (1 - b) * 0.5)))
        else:
            # never-mentioned topic or not-yet-happened episode: correct answer is "unknown"
            future = [k for k, v in episodes.items() if v[0] > day]
            unmentioned = [s for s in SLOTS if first_mention.get(s, np.inf) > day]
            pool = future + unmentioned
            if not pool:
                continue
            queries.append(Query(day, "unknown", str(rng.choice(pool)), None, 0.5))
    queries.sort(key=lambda q: q.day)
    return queries


def _make_context_queries(rng, cfg, episodes) -> List[Query]:
    """"What else happened around <important moment>?" Any ordinary moment within
    `context_window` days of the important one is an acceptable answer. Scored
    separately (context_recall) and never part of `overall`, because these questions
    were added specifically to test the emotional-anchor idea."""
    anchors = []
    for key, (day, what, sal) in episodes.items():
        if sal < 0.7:
            continue
        near = tuple(v[1] for k, v in episodes.items()
                     if k != key and v[2] < 0.5 and abs(v[0] - day) <= cfg.context_window)
        if near:
            anchors.append((key, day, near))
    out = []
    for _ in range(cfg.n_context_queries if anchors else 0):
        key, day, near = anchors[rng.integers(len(anchors))]
        asked = float(rng.uniform(day + cfg.context_window, max(day + cfg.context_window + 1, cfg.days)))
        if asked >= cfg.days:
            continue
        out.append(Query(asked, "context", key, near[0], 0.5, accept=near))
    out.sort(key=lambda q: q.day)
    return out


def volatility_label(n_changes: int) -> str:
    """How settled a topic is, from the number of genuine changes so far."""
    return "stable" if n_changes == 0 else "changed once" if n_changes == 1 else "changes often"


def _make_gist_queries(rng, cfg, obs, timelines) -> List[Query]:
    """Conclusions drawn from history (memory transformation: details fade, gist stays).
      considered  -- every value the person has genuinely held for a topic so far
      volatility  -- how settled the topic is: stable / changed once / changes often
    Scored separately and never part of `overall`."""
    first = {}
    for o in obs:
        if o.kind in ("state", "change"):
            first.setdefault(o.slot, o.day)
    changed = [s for s, t in timelines.items() if len(t) > 1]
    out = []
    for _ in range(cfg.n_gist_queries):
        day = float(rng.uniform(60, cfg.days))
        pool = [s for s in (changed if rng.random() < 0.7 else list(timelines))
                if first.get(s, np.inf) < day]
        if not pool:
            continue
        slot = str(rng.choice(pool))
        held = [v for d, v in timelines[slot] if d <= day]
        w = SLOTS[slot].importance
        if rng.random() < 0.5:
            out.append(Query(day, "considered", slot, None, w, accept=tuple(sorted(set(held)))))
        else:
            out.append(Query(day, "volatility", slot, volatility_label(len(held) - 1), w))
    out.sort(key=lambda q: q.day)
    return out


# --------------------------------------------------------------------- helpers
def _value_at(timeline, day):
    value = timeline[0][1]
    for start, v in timeline:
        if start <= day:
            value = v
    return value


def _noisy(rng, x, sd):
    return float(np.clip(x + rng.normal(0, sd), 0.0, 1.0))
