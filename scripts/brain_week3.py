"""
Week 3 tests: forgetting (C3), sleep helps (C4), cortex takes over (C5). No drugs.
Scoring rules were written in the spec change log (2026-11-13) before any result was seen.

One circuit, one group:
    learn memories A (10)                          -> test A
    gap: "sleep"      deep sleep, replay, learning on
         "awake"      same time quietly awake, learning on, no replay
         "no_ripple"  sleep with CA3's bursts suppressed (ripple-disruption control)
                                                   -> test A
    learn memories B (10 more: interference)       -> test A
    learn memories C (10 more)                     -> test A

Version 2 (spec change log 2026-11-24, after the version-1 dry run showed no forgetting at all):
memory B_k and C_k each share OVERLAP of their EC cells with A_k, as in the classic A-B / A-C
paired-associate design where the same cue is re-paired with new items (Barnes & Underwood 1959;
retroactive interference). A recall counts as right only if A_k is the best match among ALL
memories learned so far, so recalling B_k or C_k instead (an intrusion) is an error.

Every test cues each A memory with half of its EC cells, once with the hippocampus connected
to the cortex and once disconnected, and reads the cortex (and CA3).

    python scripts/brain_week3.py [seed seed ...]      (default: training seeds 24-29)
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

GROUPS = ("sleep", "awake", "no_ripple")
STAGES = ("after learning", "after the gap", "after 10 more", "after 20 more")
SLEEP_MS = 10000.0
OVERLAP = 0.5            # share of EC cells B_k and C_k keep from A_k (version 2)


def pick_cortex():
    """Which cortex setting to use (rule pre-registered in the spec change log 2026-11-24).
    Use round 2 if it was run, else round 1. If a stage-2 setting reaches the C5 target
    (cortex-alone +0.20 after sleep), take the best-scoring one. Otherwise C5 has failed and the
    cortex is kept only as the read-out for C4/D6 (recall with the hippocampus connected): take
    the setting with the largest connected-cortex gain after sleep among those where CA3 recall
    did not drop; ties go to the lower cortex-alone rate before sleep."""
    # Amended 2026-11-24 after round 2 was seen (logged in the spec): both rounds' stage-2 rows
    # are pooled (same seeds 24-29), and a candidate must have a working connected cortex
    # (recall >= 0.5 after sleep, chance 0.1) before gain is compared. The first version took
    # round 2 alone and would have picked a near-chance cortex (0.13 -> 0.32).
    rows = []
    for name in ("brain_calibration_cortex.json", "brain_calibration_cortex_r2.json"):
        path = os.path.join(ROOT, "results", name)
        if os.path.exists(path):
            with open(path) as f:
                rows += [dict(r, src=name) for r in json.load(f)]
    if not rows:
        return None, "none"
    hit = [r for r in rows if r["alone_after"] - r["alone_before"] >= 0.20]
    if hit:
        best = max(hit, key=lambda r: r["score"])
        return best["kw"], best["src"] + ": C5 target reached"
    ok = [r for r in rows if r["ca3_after"] >= r["ca3_before"] and r["with_after"] >= 0.5] or rows
    best = max(ok, key=lambda r: (r["with_after"] - r["with_before"], -r["alone_before"]))
    return best["kw"], (best["src"] + f": C5 target not reached; connected cortex "
                        f"{best['with_before']:.2f} -> {best['with_after']:.2f}")


def setting():
    frozen = os.path.join(ROOT, "results", "frozen_setting.json")
    if os.path.exists(frozen):                      # after the freeze: hippocampus only
        print("setting: results/frozen_setting.json (no cortex)", flush=True)
        with open(frozen) as f:
            return json.load(f)["kw"]
    with open(os.path.join(ROOT, "results", "brain_calibration_sleep.json")) as f:
        kw = json.load(f)[0]["kw"]
    ctx, why = pick_cortex()
    if ctx:
        kw.update(ctx)
    print("cortex setting:", why, flush=True)
    return kw


def run(args):
    kw, seed, group, sleep_ms = args
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    A = make_patterns(10, L.n_ec, 20, rng)
    B = [similar_to(p, L.n_ec, OVERLAP, rng) for p in A]
    C = [similar_to(p, L.n_ec, OVERLAP, rng) for p in A]
    cues = [rng.choice(p, 10, replace=False) for p in A]
    codes = [h.learn(p) for p in A]
    ca3 = [c["ca3"] for c in codes]            # grows as B and C are learned (competitors)
    none = np.zeros(1)                         # no cortex (frozen circuit): cortex numbers stay 0
    ctx = [c.get("ctx", none) for c in codes]

    def test():
        out = {}
        for name, off in (("with", True), ("alone", False)):
            h.disconnect_hippocampus(name == "alone")
            hit_x = hit_h = 0
            own_x, own_h = [], []
            for k, cue in enumerate(cues):
                h.recall(cue)
                cx = [corr(h.last.get("ctx", none), c) for c in ctx]
                ch = [corr(h.last["ca3"], c) for c in ca3]
                hit_x += int(np.argmax(cx) == k); own_x.append(cx[k])
                hit_h += int(np.argmax(ch) == k); own_h.append(ch[k])
            out[name] = dict(ctx_hit=hit_x / 10, ctx_own=float(np.mean(own_x)),
                             ca3_hit=hit_h / 10, ca3_own=float(np.mean(own_h)))
        h.disconnect_hippocampus(False)
        return out

    res = [test()]
    if group == "awake":
        h.awake_gap(sleep_ms, plastic=True)
    else:
        h.sleep(sleep_ms, plastic=True, spont_hz=0.0 if group == "no_ripple" else None)
    res.append(test())
    for block in (B, C):
        for p in block:
            c = h.learn(p)
            ca3.append(c["ca3"])
            ctx.append(c.get("ctx", none))
        res.append(test())
    return res


def main():
    seeds = [int(a) for a in sys.argv[1:]] or [24, 25, 26, 27, 28, 29]
    kw = setting()
    jobs = [(kw, s, g, SLEEP_MS) for g in GROUPS for s in seeds]
    with Pool(min(12, len(jobs))) as pool:
        res = pool.map(run, jobs)
    n = len(seeds)
    by = {g: res[k * n:(k + 1) * n] for k, g in enumerate(GROUPS)}
    with open(os.path.join(ROOT, "results", "brain_week3_raw.json"), "w") as f:
        json.dump(dict(seeds=seeds, kw=kw, results=by), f, indent=1)

    def col(g, stage, cond, key):
        return np.array([r[stage][cond][key] for r in by[g]])

    lines = ["# Virtual brain, week 3: forgetting, sleep and the cortex (no drugs)", "",
             f"Circuits (seeds): {seeds}. Sleep or awake gap: {SLEEP_MS / 1000:.0f} s. "
             "Produced by scripts/brain_week3.py.", "",
             "Numbers are the share of the 10 first memories whose half-cue brought back the "
             "right pattern (best match among all memories learned so far; version 2: later "
             f"memories share {OVERLAP:.0%} of their input with a first memory).", ""]
    for cond, title in (("with", "Cortex read-out, hippocampus connected"),
                        ("alone", "Cortex read-out, hippocampus disconnected"),):
        lines += [f"## {title}", "", "| group | " + " | ".join(STAGES) + " |", "|---|" + "---|" * len(STAGES)]
        for g in GROUPS:
            lines.append(f"| {g} | " + " | ".join(f"{col(g, s, cond, 'ctx_hit').mean():.2f}" for s in range(4)) + " |")
        lines.append("")
    lines += ["## Hippocampus (CA3) read-out", "", "| group | " + " | ".join(STAGES) + " |", "|---|" + "---|" * len(STAGES)]
    for g in GROUPS:
        lines.append(f"| {g} | " + " | ".join(f"{col(g, s, 'with', 'ca3_hit').mean():.2f}" for s in range(4)) + " |")
    lines.append("")

    # C3: forgetting by interference, awake group (no sleep), CA3 read-out as in C1
    f0, f1, f2 = (col("awake", s, "with", "ca3_hit").mean() for s in (1, 2, 3))
    c3 = (f0 - f2 >= 0.15) and (f1 - f0 <= 0.05) and (f2 - f1 <= 0.05)
    # C4: after 10 more memories, cortex read-out with hippocampus connected, sleep vs awake
    d4 = col("sleep", 2, "with", "ctx_hit") - col("awake", 2, "with", "ctx_hit")
    c4 = d4.mean() >= 0.10 and (d4 > 0).sum() >= min(5, n)
    # C5: cortex alone, after the gap
    s_after, s_before = col("sleep", 1, "alone", "ctx_hit").mean(), col("sleep", 0, "alone", "ctx_hit").mean()
    a_after = col("awake", 1, "alone", "ctx_hit").mean()
    c5 = (s_after - s_before >= 0.20) and (s_after - a_after >= 0.20)
    lines += ["## Tests", "", "| test | result | numbers |", "|---|---|---|",
              f"| C3 memories fade as more are learned | {'pass' if c3 else 'FAIL'} | CA3 best-match rate after 0 / 10 / 20 more memories: {f0:.2f} / {f1:.2f} / {f2:.2f} |",
              ]
    if kw.get("n_ctx", 0) == 0:
        lines += ["| C4, C5 | not run | no cortex in the frozen circuit; both recorded as FAILED in the "
                  "2026-11-24 dry runs (spec change log) |", ""]
    else:
        lines += [
              f"| C4 sleep protects against later interference | {'pass' if c4 else 'FAIL'} | sleep minus awake: {d4.mean():+.2f}, higher in {(d4 > 0).sum()} of {n} circuits |",
              f"| C5 cortex holds the memory without the hippocampus | {'pass' if c5 else 'FAIL'} | cortex alone: before sleep {s_before:.2f}, after sleep {s_after:.2f}, after awake gap {a_after:.2f} |",
              ""]
    nr = col("no_ripple", 1, "alone", "ctx_hit").mean()
    lines += [f"Control (sleep with bursts suppressed): cortex alone after the gap {nr:.2f} "
              f"(awake group {a_after:.2f}, sleep group {s_after:.2f}).", ""]
    out = "\n".join(lines)
    with open(os.path.join(ROOT, "results", "brain_week3.md"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out.encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
