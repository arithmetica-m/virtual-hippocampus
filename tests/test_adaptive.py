"""Each brain-inspired mechanism must do what its research finding says."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import run_life  # noqa: E402
from ame.memory import SeenObservation, SeenQuery  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory, version  # noqa: E402
from ame.world import generate_lives  # noqa: E402


def say(i, day, slot, value, category="goal", emotion=0.2, remember=False, retracts=None):
    return SeenObservation(i, day, slot, value, category, "", emotion, remember, retracts)


def now(m, day, slot):
    m.advance(day)
    return m.answer(SeenQuery(day, "current", slot))


class TestChangeDetection(unittest.TestCase):
    def setUp(self):
        self.m = version(2)
        self.m.reset()
        for i in range(30):                                     # medicine, 30 times
            self.m.observe(say(i, i + 1, "goal", "medicine"))

    def test_one_blip_does_not_flip_the_belief(self):
        self.m.observe(say(30, 33, "goal", "law"))
        self.assertEqual(now(self.m, 34, "goal"), "medicine")

    def test_confirmed_change_wins_despite_30_old_repetitions(self):
        """The fix for ACT-R's proactive interference."""
        for i, d in enumerate((40, 41, 43)):
            self.m.observe(say(40 + i, d, "goal", "cs"))
        self.assertEqual(now(self.m, 45, "goal"), "cs")
        # ... and the old value is history, not deleted
        self.assertEqual(self.m.answer(SeenQuery(45, "past", "goal", at_day=20)), "medicine")
        # the change is dated to when the new evidence began, not when it was confirmed
        self.assertEqual(self.m.topics["goal"].history[-1][0], 40)

    def test_volatility_is_learned(self):
        """Someone who has changed their mind before is believed faster next time."""
        t = self.m.topics["goal"]
        rate_before = (t.n_changes + self.m.prior_rate * self.m.prior_days)
        for i, d in enumerate((40, 41, 43)):
            self.m.observe(say(40 + i, d, "goal", "cs"))
        self.assertEqual(t.n_changes, 1)
        self.assertGreater(t.n_changes + self.m.prior_rate * self.m.prior_days, rate_before)


class TestReconsolidation(unittest.TestCase):
    def test_retraction_restores_previous_belief(self):
        m = AdaptiveMemory(changepoint=True, reconsolidation=True, eps=0.05)
        m.reset()
        m.observe(say(0, 1, "sport", "tennis", category="preference"))
        m.observe(say(1, 2, "sport", "tennis", category="preference"))
        for i, d in enumerate((10, 10.5)):
            m.observe(say(2 + i, d, "sport", "volleyball", category="preference"))
        self.assertEqual(now(m, 11, "sport"), "volleyball")
        m.observe(say(9, 12, "sport", None, category="preference", retracts=2))
        self.assertEqual(now(m, 12, "sport"), "tennis")
        self.assertEqual(len(m.topics["sport"].history), 1)          # the false change is gone

    def test_retracting_the_only_statement_removes_the_belief(self):
        m = AdaptiveMemory(changepoint=True, reconsolidation=True)
        m.reset()
        m.observe(say(0, 1, "disliked_subject", "physics", category="preference", emotion=0.9))
        m.observe(say(1, 2, "disliked_subject", None, category="preference", retracts=0))
        self.assertIsNone(now(m, 3, "disliked_subject"))

    def test_without_reconsolidation_retraction_is_ignored(self):
        m = AdaptiveMemory(changepoint=True, reconsolidation=False, eps=0.05)
        m.reset()
        m.observe(say(0, 1, "sport", "tennis"))
        for i, d in enumerate((10, 10.5)):
            m.observe(say(1 + i, d, "sport", "volleyball"))
        m.observe(say(9, 12, "sport", None, retracts=1))
        self.assertEqual(now(m, 12, "sport"), "volleyball")


class TestEmotionalTagging(unittest.TestCase):
    def test_triage_keeps_emotional_and_requested_moments(self):
        m = version(3)
        m.reset()
        m.observe(say(0, 1.2, "episode:0", "had pasta", "episode", emotion=0.1))
        m.observe(say(1, 1.4, "episode:1", "school concert", "episode", emotion=0.9))
        m.observe(say(2, 1.6, "episode:2", "quiet chat", "episode", emotion=0.1, remember=True))
        m.advance(2.1)                                           # a night passes
        self.assertIsNone(m.answer(SeenQuery(3, "episode", "episode:0")))
        self.assertEqual(m.answer(SeenQuery(3, "episode", "episode:1")), "school concert")
        self.assertEqual(m.answer(SeenQuery(3, "episode", "episode:2")), "quiet chat")

    def test_budget_evicts_the_weak_not_the_old(self):
        m = AdaptiveMemory(tagging=True, triage=False)
        m.reset()
        m.set_budget(2)
        m.observe(say(0, 1, "episode:0", "concert", "episode", emotion=0.95))   # old but vivid
        m.observe(say(1, 50, "episode:1", "lunch", "episode", emotion=0.05))
        m.observe(say(2, 51, "episode:2", "bus", "episode", emotion=0.05))
        self.assertEqual(m.answer(SeenQuery(52, "episode", "episode:0")), "concert")
        self.assertEqual(m.size(), 2)

    def test_emotion_never_changes_beliefs(self):
        """An emotional outburst is kept as a feeling, not believed as a fact."""
        m = version(3)
        m.reset()
        for i in range(10):
            m.observe(say(i, i + 1, "goal", "medicine", emotion=0.2))
        m.observe(say(10, 12, "goal", "law", emotion=1.0))
        self.assertEqual(now(m, 13, "goal"), "medicine")


class TestEmotionalAnchors(unittest.TestCase):
    def test_emotional_moment_rescues_its_neighbours_both_directions(self):
        """Tagging and capture: ordinary moments just before AND after an emotional one
        survive the night; the same moments far away do not."""
        m = version(4)
        m.reset()
        m.observe(say(0, 5.0, "episode:0", "bus home", "episode", emotion=0.1))      # before
        m.observe(say(1, 5.5, "episode:1", "concert", "episode", emotion=0.95))      # anchor
        m.observe(say(2, 6.2, "episode:2", "pasta", "episode", emotion=0.1))         # after
        m.observe(say(3, 20.0, "episode:3", "film", "episode", emotion=0.1))         # far away
        m.advance(21.5)
        for key, value in (("episode:0", "bus home"), ("episode:2", "pasta")):
            self.assertEqual(m.answer(SeenQuery(22, "episode", key)), value)
        self.assertIsNone(m.answer(SeenQuery(22, "episode", "episode:3")))

    def test_recalling_the_anchor_brings_back_context(self):
        m = version(4)
        m.reset()
        m.observe(say(0, 5.0, "episode:0", "bus home", "episode", emotion=0.1))
        m.observe(say(1, 5.5, "episode:1", "concert", "episode", emotion=0.95))
        m.advance(7)
        self.assertEqual(m.answer(SeenQuery(30, "context", "episode:1")), "bus home")

    def test_v3_loses_the_context(self):
        """Without retroactive tagging, the ordinary neighbour is triaged away."""
        m = version(3)
        m.reset()
        m.observe(say(0, 5.0, "episode:0", "bus home", "episode", emotion=0.1))
        m.observe(say(1, 5.5, "episode:1", "concert", "episode", emotion=0.95))
        m.advance(7)
        self.assertIsNone(m.answer(SeenQuery(30, "context", "episode:1")))


class TestConclusions(unittest.TestCase):
    def _goal_changes(self, m):
        m.reset()
        i = 0
        for value, start in (("architecture", 1), ("medicine", 60), ("cs", 120)):
            for d in range(start, start + 20, 3):
                m.observe(say(i, d, "goal", value))
                i += 1
        m.observe(say(i, 150, "goal", "law"))          # one misleading blip
        m.advance(151)

    def test_volatility_counts_real_changes_not_blips(self):
        m = version(2)
        self._goal_changes(m)
        self.assertEqual(m.answer(SeenQuery(151, "volatility", "goal")), "changes often")
        self.assertEqual(m.topics["goal"].n_changes, 2)   # the blip is not a change

    def test_considered_lists_genuinely_held_values(self):
        m = version(2)
        self._goal_changes(m)
        self.assertEqual(m.answer(SeenQuery(151, "considered", "goal")),
                         ("architecture", "cs", "medicine"))

    def test_transformation_keeps_the_gist_when_details_are_forgotten(self):
        m = version(5, history_strength=-10)            # make old details the first to go
        self._goal_changes(m)
        m.set_budget(2)
        m._enforce_budget()
        t = m.topics["goal"]
        self.assertEqual(len(t.history), 1)               # details folded away ...
        self.assertEqual(m.answer(SeenQuery(151, "considered", "goal")),
                         ("architecture", "cs", "medicine"))   # ... the gist remains
        self.assertIsNone(m.answer(SeenQuery(151, "past", "goal", at_day=70)))


class TestLearning(unittest.TestCase):
    def test_learns_how_noisy_a_person_is(self):
        """Many blips that are later contradicted -> the estimated noise rate rises
        (acetylcholine ~ expected uncertainty, Yu & Dayan 2005)."""
        m = AdaptiveMemory(changepoint=True, learn_noise=True, eps=0.05)
        m.reset()
        i = 0
        for d in range(1, 200, 2):
            m.observe(say(i, d, "goal", "medicine")); i += 1
            if d % 6 == 1:
                m.observe(say(i, d + 0.5, "goal", "law")); i += 1      # a blip
        self.assertGreater(m._eps(), 0.1)
        self.assertEqual(now(m, 201, "goal"), "medicine")

    def test_learns_which_cues_predict_being_asked(self):
        """If only 'remember this' moments are ever asked about, the request cue gains weight
        relative to emotion (rational analysis; Anderson & Schooler 1991)."""
        m = AdaptiveMemory(tagging=True, learn_need=True)
        m.reset()
        w_before = m.w.copy()
        for k in range(60):
            remember = k % 3 == 0
            m.observe(say(k, k + 0.5, f"episode:{k}", f"e{k}", "episode",
                          emotion=0.9 if not remember else 0.2, remember=remember))
            m.advance(k + 1)
            if remember:
                m.answer(SeenQuery(k + 1, "episode", f"episode:{k}"))
        self.assertGreater(m.w[2] - w_before[2], m.w[1] - w_before[1])

    def test_retrieval_refreshes_a_memory(self):
        """Testing effect: a memory that is asked about survives over an equally tagged one."""
        m = AdaptiveMemory(tagging=True, learn_need=True, prior_strength=1e9)   # weights frozen
        m.reset()
        m.set_budget(2)
        m.observe(say(0, 1, "episode:0", "a", "episode", emotion=0.5))
        m.observe(say(1, 2, "episode:1", "b", "episode", emotion=0.5))
        m.advance(50)
        m.answer(SeenQuery(50, "episode", "episode:0"))          # asked about -> refreshed
        m.observe(say(2, 51, "episode:2", "c", "episode", emotion=0.5))
        self.assertEqual(m.answer(SeenQuery(52, "episode", "episode:0")), "a")
        self.assertIsNone(m.answer(SeenQuery(52, "episode", "episode:1")))


class TestLearningAboutThePerson(unittest.TestCase):
    def test_learns_that_a_dramatic_persons_emotion_means_little(self):
        """With familiarity traces and the nightly calibrated need model, the engine works
        out per person whether emotion predicts what they later ask about."""
        from ame.world import LifeConfig
        k = dict(eps=0.1, beta=10, triage_threshold=0, history_strength=5, retro_gain=0.25,
                 anchor_threshold=0.6, changepoint=True, reconsolidation=True, tagging=True,
                 triage=True, retro=True, learn=True, adaptive=True)
        w = {}
        for name, cfg in (("standard", LifeConfig()),
                          ("dramatic", LifeConfig(dramatic=True, remember_request_prob=0.5))):
            m = AdaptiveMemory(**k)
            run_life(m, generate_lives(1, seed=1000, config=cfg)[0], budget=60)
            w[name] = m.w_cal
        self.assertGreater(w["standard"][1], 1.5)          # emotion signals importance ...
        self.assertLess(w["dramatic"][1], 1.0)             # ... but not for this person
        self.assertGreater(w["dramatic"][2], 2.0)          # requests do


class TestOnLives(unittest.TestCase):
    def test_versions_respect_budget(self):
        for life in generate_lives(3, seed=77):
            for n in (1, 2, 3, 4, 5):
                run_life(version(n), life, budget=25)


class TestChangeOfMind(unittest.TestCase):
    """Step 6e: a clearly stated change counts at once; the old belief is kept, can come
    back, and the reason is remembered."""

    def build(self, **kw):
        m = version(5, **kw)
        m.reset()
        for i in range(10):                                     # medicine for ~2 months
            m.observe(say(i, 6 * i + 1, "study", "medicine"))
        return m

    def test_explicit_change_counts_after_one_statement(self):
        plain, told = self.build(), self.build()
        plain.observe(say(20, 70, "study", "computer science"))
        told.observe(SeenObservation(20, 70, "study", "computer science", "goal", "", 0.2, False,
                                     None, explicit_change=True, reason="loved the coding club"))
        self.assertEqual(now(plain, 71, "study"), "medicine")      # one offhand remark: wait
        self.assertEqual(now(told, 71, "study"), "computer science")
        self.assertEqual(told.answer(SeenQuery(71, "volatility", "study")), "changed once")
        # medicine is not erased: it is the previous belief, still considered, and why it changed
        self.assertEqual(told.answer(SeenQuery(71, "previous", "study")), "medicine")
        self.assertIn("medicine", told.answer(SeenQuery(71, "considered", "study")))
        self.assertEqual(told.answer(SeenQuery(71, "reason", "study")), "loved the coding club")
        # a later remark while already holding the value doesn't overwrite the reason for the change
        told.observe(SeenObservation(21, 75, "study", "computer science", "goal", "", 0.2, False,
                                     None, reason="started a Python course"))
        self.assertEqual(told.answer(SeenQuery(76, "reason", "study")), "loved the coding club")

    def test_long_held_belief_comes_back_more_easily(self):
        def back(recovery):
            m = self.build(recovery=recovery)
            m.observe(SeenObservation(20, 70, "study", "computer science", "goal", "", 0.2, False,
                                      None, explicit_change=True))
            for i, d in enumerate((80, 90, 100)):
                m.observe(say(21 + i, d, "study", "computer science"))
            m.observe(say(30, 160, "study", "medicine"))        # one hint that medicine is back
            return m.topics["study"].post["medicine"]
        self.assertGreater(back(0.5), back(0.0))

    def test_long_held_belief_outlasts_a_brief_one_under_a_budget(self):
        m = version(4, tenure=2.0)                  # v4: no gist, so forgetting frees space
        m.reset()
        m.observe(say(0, 0, "a", "x"))
        m.observe(SeenObservation(1, 200, "a", "y", "goal", "", 0.2, False, None, explicit_change=True))
        m.observe(say(2, 200, "b", "p"))
        m.observe(SeenObservation(3, 202, "b", "q", "goal", "", 0.2, False, None, explicit_change=True))
        m.advance(203)
        m.set_budget(3)
        m._enforce_budget()
        held = {s: [v for _, v in t.history] for s, t in m.topics.items()}
        self.assertEqual(held["a"], ["x", "y"])                 # 200 days of x: kept
        self.assertEqual(held["b"], ["q"])                      # 2 days of p: forgotten first


class TestDamage(unittest.TestCase):
    """Step 7: gradual consolidation; damage spares old memories and takes recent ones."""

    def test_undamaged_engine_answers_exactly_as_before(self):
        life = generate_lives(1, 1000)[0]
        a = [r["answer"] for r in run_life(version(4), life, budget=60)]
        b = [r["answer"] for r in run_life(version(4, consolidation=0.0115), life, budget=60)]
        self.assertEqual(a, b)

    def test_old_memories_survive_damage_recent_ones_do_not(self):
        m = version(4, consolidation=0.0115)
        m.reset()
        for d in range(1, 306):                               # an old batch and a recent batch
            m.advance(d)                                      # (emotion 0.9: above triage)
            if d in (1, 300):
                tag = "old" if d == 1 else "new"
                for k in range(40):
                    m.observe(say(k, d, f"episode:{tag}{k}", tag, "episode", emotion=0.9))
        m.damage = 1.0
        old = sum(m.answer(SeenQuery(306, "episode", f"episode:old{k}")) == "old" for k in range(40))
        new = sum(m.answer(SeenQuery(306, "episode", f"episode:new{k}")) == "new" for k in range(40))
        self.assertGreater(old, 30)
        self.assertLess(new, 10)

    def test_damaged_engine_falls_back_to_an_older_belief(self):
        m = version(4, consolidation=0.0115)
        m.reset()
        for i in range(20):
            m.advance(i * 10)
            m.observe(say(i, i * 10, "home", "athens"))           # 200 days in Athens
        m.advance(300)
        m.observe(SeenObservation(50, 300, "home", "boston", "fact", "", 0.2, False, None,
                                  explicit_change=True))
        m.advance(302)
        self.assertEqual(m.answer(SeenQuery(302, "current", "home")), "boston")
        m.damage = 1.0
        self.assertEqual(m.answer(SeenQuery(302, "current", "home")), "athens")


if __name__ == "__main__":
    unittest.main()
