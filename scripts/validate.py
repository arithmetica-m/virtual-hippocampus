"""Validation suite: does the engine reproduce established findings about human memory?

Plan, calibration/validation split and pass rule: docs/validation_plan.md (written first).
Each test runs the classic lab procedure on the engine (400 items per condition).

    python scripts/validate.py              # brain mode and AI mode -> results/validation.md
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

from ame.memory import SeenObservation, SeenQuery  # noqa: E402
from ame.systems.brain import BrainMemory  # noqa: E402

N = 400
AM = 0.375          # 9:00
PM = 0.875          # 21:00
MIN5 = 5 / 1440


def make(brain, damage=0.0, onset=0.0, **kw):
    m = BrainMemory(brain=brain, schedule=lambda d: damage if d >= onset else 0.0, **kw)
    m.reset()
    return m


def items(tag):
    return [(f"episode:{tag}{i}", f"{tag}-answer-{i}") for i in range(N)]


def recall(m, its, day, feedback=False):
    return float(np.mean([m.test(s, day, v if feedback else None) == v for s, v in its]))


def se(p):
    return float(np.sqrt(max(p * (1 - p), 1e-4) / N))


def diff_ok(a, b):
    """a > b by more than twice the standard error of the difference."""
    return (a - b) > 2 * np.sqrt(se(a) ** 2 + se(b) ** 2)


# ----------------------------------------------------------------------------- calibration
def c1_forgetting(brain, kw):
    out = {}
    for label, delay in (("5 min", MIN5), ("1 day", 1), ("2 days", 2), ("7 days", 7), ("30 days", 30)):
        m, its = make(brain, **kw), items("c1")
        for s, v in its:
            m.study(s, v, AM)
        out[label] = recall(m, its, AM + delay)
    v = list(out.values())
    days = [MIN5, 1, 2, 7, 30]
    slopes = [(v[i] - v[i + 1]) / (days[i + 1] - days[i]) for i in range(len(v) - 1)]
    ok = all(v[i] > v[i + 1] for i in range(len(v) - 1)) and all(
        slopes[i] > slopes[i + 1] for i in range(len(slopes) - 1))
    return out, ok, "falls with delay, fast then slower (power-like)"


def c2_spacing(brain, kw):
    out = {}
    for label, times in (("massed (3 in a row)", (AM, AM + 0.001, AM + 0.002)),
                         ("spaced (3 days)", (AM, AM + 1, AM + 2))):
        m, its = make(brain, **kw), items("c2")
        for t in times:
            for s, v in its:
                m.study(s, v, t)
        out[label] = recall(m, its, times[-1] + 7)
    a, b = out["spaced (3 days)"], out["massed (3 in a row)"]
    return out, diff_ok(a, b), "spaced > massed, 7 days after the last session"


def c3_testing(brain, kw):
    out = {}
    for final_label, final in (("5 min", MIN5), ("7 days", 7)):
        for mode in ("restudy", "test"):
            m, its = make(brain, **kw), items("c3")
            for s, v in its:
                m.study(s, v, AM)
            for t in (AM + 0.005, AM + 0.01, AM + 0.015):
                for s, v in its:
                    if mode == "restudy":
                        m.study(s, v, t)
                    else:
                        m.test(s, t)                   # no feedback, as in Roediger & Karpicke
            out[f"{mode}, {final_label}"] = recall(m, its, AM + 0.015 + final)
    ok = (diff_ok(out["test, 7 days"], out["restudy, 7 days"])
          and out["restudy, 5 min"] >= out["test, 5 min"] - 2 * se(out["test, 5 min"]))
    return out, ok, "7 days: test > restudy; 5 min: restudy >= test"


# ----------------------------------------------------------------------------- validation
def v1_sleep(brain, kw):
    out = {}
    for label, (learn, test) in (("sleep (learn 21:00, test 9:00)", (PM, 1 + AM)),
                                 ("wake (learn 9:00, test 21:00)", (AM, PM))):
        m, its = make(brain, **kw), items("v1")
        for s, v in its:
            m.study(s, v, learn)
        out[label] = recall(m, its, test)
    a, b = out["sleep (learn 21:00, test 9:00)"], out["wake (learn 9:00, test 21:00)"]
    return out, diff_ok(a, b), "sleep > wake over the same 12 hours"


def v2_ribot(brain, kw):
    out, ratios = {}, []
    for age in (10, 30, 60, 120, 170):
        res = []
        for damage in (0.0, 0.75):
            m, its = make(brain, damage, onset=180, **kw), items("v2")
            for s, v in its:
                m.study(s, v, 180 - age + AM)
            for d in range(int(180 - age) + 1, 181):
                m.advance(d)
            res.append(recall(m, its, 181 + AM))
        ratio = res[1] / res[0] if res[0] > 0 else float("nan")
        out[f"learned {age} days before damage (damaged / healthy)"] = ratio
        ratios.append(ratio)
    ok = all(ratios[i] <= ratios[i + 1] for i in range(len(ratios) - 1)) and ratios[-1] > ratios[0]
    return out, ok, "older memories survive damage better (relative to healthy)"


def v3_spaced_retrieval(brain, kw):
    out = {}
    plans = {"no practice": (),
             "massed retrieval (4 in a row)": (0.001, 0.002, 0.003, 0.004),
             "expanding retrieval (15 min, 45 min, 2.4 h, 7 h)": (0.01, 0.03, 0.1, 0.3)}
    for label, gaps in plans.items():
        m, its = make(brain, damage=0.6, **kw), items("v3")
        for s, v in its:
            m.study(s, v, AM)
        for g in gaps:
            for s, v in its:
                m.test(s, AM + g, v)                  # with feedback, as in spaced-retrieval training
        out[label] = recall(m, its, AM + 7)
    e = out["expanding retrieval (15 min, 45 min, 2.4 h, 7 h)"]
    ok = diff_ok(e, out["no practice"]) and diff_ok(e, out["massed retrieval (4 in a row)"])
    return out, ok, "with damage 0.6: expanding > none and > massed, after 7 days"


def v4_errorless(brain, kw):
    """Baddeley & Wilson (1994): 3 learning trials. Errorful: the learner answers first (a
    guess if they have nothing), then is told. Errorless: only ever told the right answer."""
    out = {}
    trials = (AM, AM + 0.02, AM + 0.04)
    for who, damage in (("healthy", 0.0), ("memory-impaired", 0.75)):
        for mode in ("errorless", "errorful"):
            m = make(brain, damage, **kw)
            k = 0
            for t in trials:
                m.advance(t)
                for i in range(N):
                    slot = f"word{i}"
                    if mode == "errorful":
                        a = m.answer(SeenQuery(t, "current", slot))
                        if a is None:
                            m.observe(SeenObservation(k, t, slot, f"guess{i}", "fact", "", 0.2, False, None))
                            k += 1
                    m.observe(SeenObservation(k, t + 0.0001, slot, f"right{i}", "fact", "", 0.2, False,
                                              None, explicit_change=(mode == "errorful")))
                    k += 1
            m.advance(1 + AM)
            ans = [m.answer(SeenQuery(1 + AM, "current", f"word{i}")) for i in range(N)]
            out[f"{who}, {mode}: correct"] = float(np.mean([a == f"right{i}" for i, a in enumerate(ans)]))
            out[f"{who}, {mode}: repeats the error"] = float(np.mean([a == f"guess{i}" for i, a in enumerate(ans)]))
    gap_imp = out["memory-impaired, errorless: correct"] - out["memory-impaired, errorful: correct"]
    gap_h = out["healthy, errorless: correct"] - out["healthy, errorful: correct"]
    ok = gap_imp > gap_h + 2 * np.sqrt(4 * se(0.5) ** 2) and gap_imp > 0
    out["errorless advantage: impaired minus healthy"] = gap_imp - gap_h
    return out, ok, "errorless helps the memory-impaired more than the healthy"


def v5_emotion(brain, kw):
    out = {}
    for final_label, final in (("5 min", MIN5), ("7 days", 7)):
        for emo_label, emo in (("emotional", 0.9), ("neutral", 0.1)):
            m, its = make(brain, **kw), items("v5")
            for s, v in its:
                m.study(s, v, AM, emotion=emo)
            out[f"{emo_label}, {final_label}"] = recall(m, its, AM + final)
    early = out["emotional, 5 min"] - out["neutral, 5 min"]
    late = out["emotional, 7 days"] - out["neutral, 7 days"]
    return out, late > early + 2 * np.sqrt(4 * se(0.5) ** 2), "emotional advantage grows with delay"


def v6_sweet_spot(brain, kw):
    """Cepeda et al. (2008): two sessions, gap g, test 10 days after the second session."""
    out = {}
    gaps = (0.001, 0.5, 1, 2, 3, 5, 8)
    for g in gaps:
        m, its = make(brain, **kw), items("v6")
        for s, v in its:
            m.study(s, v, AM)
        for s, v in its:
            m.study(s, v, AM + g)
        out[f"gap {g:g} d"] = recall(m, its, AM + g + 10)
    vals = list(out.values())
    best = int(np.argmax(vals))
    ok = 0 < best < len(gaps) - 1 and 1 <= gaps[best] <= 3 and         diff_ok(vals[best], vals[0]) and diff_ok(vals[best], vals[-1])
    return out, ok, "an optimal gap exists, near 10-30% of the 10-day delay"


def v7_quiet_rest(brain, kw):
    """Dewar et al. (2012; amnesia: Dewar, Della Sala, Cowan): 10 minutes of quiet rest after
    learning vs learning other material, tested 7 days later."""
    out = {}
    for who, damage in (("healthy", 0.0), ("memory-impaired", 0.6)):
        for mode in ("quiet rest", "busy (learns other items)"):
            m, its = make(brain, damage, **kw), items("v7")
            for s, v in its:
                m.study(s, v, AM)
            if mode.startswith("busy"):
                for j, (s, v) in enumerate(items("filler")):
                    m.study(s, v, AM + 0.001 + j * 0.007 / N)
            out[f"{who}, {mode}"] = recall(m, its, AM + 7)
    gh = out["healthy, quiet rest"] - out["healthy, busy (learns other items)"]
    gi = out["memory-impaired, quiet rest"] - out["memory-impaired, busy (learns other items)"]
    ok = diff_ok(out["memory-impaired, quiet rest"], out["memory-impaired, busy (learns other items)"]) and gi > gh
    return out, ok, "rest > busy, more so when memory is impaired"


def v8_equal_vs_expanding(brain, kw):
    """Karpicke & Roediger (2007): three practice tests, no feedback; expanding (1, 6, 15 min)
    vs equally spaced (5, 10, 15 min); final test 10 minutes and 2 days later."""
    out = {}
    m1 = 1 / 1440
    plans = {"expanding": (1 * m1, 6 * m1, 15 * m1), "equal": (5 * m1, 10 * m1, 15 * m1)}
    for final_label, final in (("10 min", 10 * m1), ("2 days", 2)):
        for label, gaps in plans.items():
            m, its = make(brain, **kw), items("v8")
            for s, v in its:
                m.study(s, v, AM)
            for g in gaps:
                for s, v in its:
                    m.test(s, AM + g)
            out[f"{label}, {final_label}"] = recall(m, its, AM + 15 * m1 + final)
    ok = diff_ok(out["equal, 2 days"], out["expanding, 2 days"]) and \
        out["expanding, 10 min"] >= out["equal, 10 min"] - 2 * se(out["equal, 10 min"])
    return out, ok, "2 days: equal > expanding (10 min: expanding >= equal)"


def v9_priming(brain, kw):
    """Graf, Squire & Mandler (1984): impaired at cued recall, normal at word completion."""
    out = {}
    for who, damage in (("healthy", 0.0), ("memory-impaired", 0.75)):
        m, its = make(brain, damage, **kw), items("v9")
        for s, v in its:
            m.study(s, v, AM)
        t = AM + 15 / 1440
        m.advance(t)
        if hasattr(m, "complete"):
            out[f"{who}, word completion"] = float(np.mean(
                [m.complete(s, [v, "other-" + v]) == v for s, v in its]))
        out[f"{who}, cued recall"] = recall(m, its, t)
    if "healthy, word completion" not in out:
        return out, False, "no implicit system"
    ok = (out["healthy, cued recall"] - out["memory-impaired, cued recall"] > 0.2 and
          abs(out["healthy, word completion"] - out["memory-impaired, word completion"])
          < 2 * se(0.5))
    return out, ok, "recall impaired, word completion normal"


TESTS = [("C1 forgetting curve", "calibration", c1_forgetting),
         ("C2 spacing effect", "calibration", c2_spacing),
         ("C3 testing effect", "calibration", c3_testing),
         ("V1 sleep after learning", "validation", v1_sleep),
         ("V2 Ribot gradient", "validation", v2_ribot),
         ("V3 spaced retrieval with damage", "validation", v3_spaced_retrieval),
         ("V4 errorless learning", "validation", v4_errorless),
         ("V5 emotion grows with delay", "validation", v5_emotion),
         ("V6 spacing sweet spot", "validation (new)", v6_sweet_spot),
         ("V7 quiet rest after learning", "calibration (fixed)", v7_quiet_rest),
         ("V8 equal vs expanding practice", "validation (new, round 4)", v8_equal_vs_expanding),
         ("V9 priming survives amnesia", "weak check (round 4)", v9_priming)]
KIND_NOW = {"C3 testing effect": "calibration", "V1 sleep after learning": "calibration (fixed)",
            "V3 spaced retrieval with damage": "calibration (seen failing)",
            "V4 errorless learning": "calibration (fixed)", "V5 emotion grows with delay": "calibration (fixed)",
            "V6 spacing sweet spot": "calibration (seen before round 4)"}


def run_suite(brain, label, **kw):
    lines = [f"## {label}\n", "| test | set | passes? | expected | measured |", "|---|---|---|---|---|"]
    passed = {}
    for name, kind, fn in TESTS:
        res, ok, expect = fn(brain, kw)
        passed[name] = ok
        shown = "; ".join(f"{k}: {v:.2f}" for k, v in res.items())
        kind = KIND_NOW.get(name, kind)
        lines.append(f"| {name} | {kind} | {'✅' if ok else '❌'} | {expect} | {shown} |")
        print(label, name, ok, flush=True)
    return lines, passed


def main():
    out = ["# Validation suite -- does the engine behave like human memory?\n",
           "Plan and pass rule fixed beforehand: docs/validation_plan.md.\n"]
    for brain, label, kw in ((False, "AI mode (the engine from steps 1-8)", {}),
                             (True, "Brain mode", {})):
        lines, _ = run_suite(brain, label, **kw)
        out += lines + [""]
    path = os.path.join(os.path.dirname(__file__), "..", "results", "validation.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
