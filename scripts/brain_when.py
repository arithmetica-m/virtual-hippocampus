"""
When does a drug act: during learning, during recall, or both? (Frozen circuit, spec change log.)

Same two-list design as D1/D3 (scripts/brain_drugs.py): list 1 is learned drug-free, then list 2,
whose memories each share 50% of their input with a list-1 memory, then both lists are tested.
The drug is on at one of four times:
    none      never (placebo)
    learn     only while list 2 is learned
    recall    only during the recall tests
    both      from list 2 until the end: exactly the D1/D3 protocol, so it re-tests D1 and D3
Every condition is run twice: list 2 learned normally, or with learning switched off during list 2
(the list is still shown). The gain from learning is completeness with learning on minus off.

    python scripts/brain_when.py --check    training seeds only: protocol checks and timing
    python scripts/brain_when.py --run      counted run (seeds 101-112); rules are in the spec first
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ame.brain.drugs import LEVELS  # noqa: E402

SEEDS = list(range(101, 113))
DRUGS = ("scopolamine", "ketamine")
WHEN = ("learn", "recall", "both")
OVERLAP = 0.5
NEED = 3                          # a pattern must hold at 3 of the 5 levels
RESULTS = os.path.join(ROOT, "results")


def run(task):
    """One circuit. task = (seed, drug, level, when, learning on for list 2)."""
    seed, drug, level, when, learn2 = task
    t_start = time.time()
    from ame.brain.cells import Receptors
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, similar_to
    from ame.brain.drugs import receptors
    from ame.brain.measure import learn, recall, score
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)               # same draws, in the same order, as D1/D3
    A = make_patterns(10, L.n_ec, 20, rng)
    B = [similar_to(p, L.n_ec, OVERLAP, rng) for p in A]
    cues = [rng.choice(p, 10, replace=False) for p in A + B]
    on, off = receptors({drug: level} if when != "none" else {}), Receptors()

    codes = [learn(h, p)[0] for p in A]             # list 1: drug-free, always learned
    h.apply(on if when in ("learn", "both") else off)
    before = {k: np.array(h.S[k].w_plastic) for k in h.learning}
    h.can_learn = learn2
    act_l = []
    for p in B:
        c, a = learn(h, p)
        codes.append(c)
        act_l.append(a)
    # direct check on learning, independent of recall: how much did the connections change?
    up = sum(float(np.clip(np.array(h.S[k].w_plastic) - before[k], 0, None).sum()) for k in h.learning)
    down = sum(float(np.clip(before[k] - np.array(h.S[k].w_plastic), 0, None).sum()) for k in h.learning)

    h.apply(on if when in ("recall", "both") else off)
    s, act_r = [], []
    for k, cue in enumerate(cues):
        out, a = recall(h, cue)
        s.append(score(out, codes, k))
        act_r.append(a)
    r = dict(up=up, down=down, minutes=(time.time() - t_start) / 60,
             learn_ca3_hz=float(np.mean([a["ca3"]["hz"] for a in act_l])),
             recall_ca3_hz=float(np.mean([a["ca3"]["hz"] for a in act_r])))
    for n, part in ((1, s[:10]), (2, s[10:])):
        for f in ("hit", "right", "own", "margin"):
            r[f"{f}{n}"] = float(np.mean([x[f] for x in part]))
    return r


def job(task):
    if task[0] == "original":                       # the D1/D3 code itself (used only by --check)
        sys.argv = sys.argv[:1]                     # brain_drugs reads seeds from the command line
        import brain_drugs
        return task, {k: float(v) for k, v in brain_drugs.lists_run((task[1], dict(task[2]))).items()}
    return task, run(task)


def as_task(x):
    return tuple(as_task(v) for v in x) if isinstance(x, list) else x


def simulate(tasks, path):
    """Run the tasks not saved in `path` yet, saving each as it finishes. Returns {task: result}."""
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue                        # blank, or cut off by a crash: that job reruns
                done[as_task(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} already done, {len(todo)} to run", flush=True)
    if todo:
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")                         # never join onto a cut-off last line
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo), 1):
                out.write(json.dumps(dict(task=task, r=r)) + "\n")
                out.flush()
                done[task] = r
                if n % 12 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)} done", flush=True)
    return {t: done[t] for t in tasks}


def conditions():
    c = [("placebo", 0.0, "none", on) for on in (True, False)]
    return c + [(d, x, w, on) for d in DRUGS for x in LEVELS for w in WHEN for on in (True, False)]


# --- analysis ------------------------------------------------------------------------------

def stat(d):
    d = np.asarray(d, float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def sign(m, se):
    """-1 below -2 SE, +1 above +2 SE, 0 otherwise (the project's rule everywhere)."""
    return -1 if m < -2 * se else (1 if m > 2 * se else 0)


def rep_verdict(list2, list1):
    """D1/D3's own rule on the signs at each level (-1 worse, 0 unclear, +1 better)."""
    both = sum(a < 0 and b >= 0 for a, b in zip(list2, list1))
    return "pass" if both >= NEED else ("partial" if sum(a < 0 for a in list2) >= NEED else "fail")


def step_verdict(signs):
    """Did the drug at this step change the gain from learning?"""
    if sum(s < 0 for s in signs) >= NEED:
        return "reduces the gain from learning"
    if sum(s > 0 for s in signs) >= NEED:
        return "increases the gain from learning"
    return "no clear effect"


def analyse(R):
    """R: {(drug, level, when, learning on): [result per seed, in the same seed order]}."""
    def arr(c, f):
        return np.array([r[f] for r in R[c]])

    def gain(d, x, w):
        return arr((d, x, w, True), "own2") - arr((d, x, w, False), "own2")

    P = ("placebo", 0.0, "none", True)
    g0 = gain("placebo", 0.0, "none")
    out = {"gain0": stat(g0), "list1_no_list2": stat(arr(P[:3] + (False,), "own1") - arr(P, "own1"))}
    for d in DRUGS:
        o = out[d] = {"rep": {}, "step": {}, "own2": {}, "floor2": {}, "own1": {}, "up": {}, "recall_hz": {}}
        for f in ("hit2", "hit1"):
            o["rep"][f] = [stat(arr((d, x, "both", True), f) - arr(P, f)) for x in LEVELS]
        o["rep_verdict"] = rep_verdict(*[[sign(*v) for v in o["rep"][f]] for f in ("hit2", "hit1")])
        for w in WHEN:
            c = [(d, x, w, True) for x in LEVELS]
            o["step"][w] = [stat(gain(d, x, w) - g0) for x in LEVELS]
            o["own2"][w] = [stat(arr(k, "own2") - arr(P, "own2")) for k in c]
            o["floor2"][w] = [stat(arr(k[:3] + (False,), "own2") - arr(P[:3] + (False,), "own2")) for k in c]
            o["own1"][w] = [stat(arr(k, "own1") - arr(P, "own1")) for k in c]
            o["up"][w] = [float(arr(k, "up").mean() / arr(P, "up").mean()) for k in c]
            o["recall_hz"][w] = [float(arr(k, "recall_ca3_hz").mean()) for k in c]
        o["step_verdict"] = {w: step_verdict([sign(*v) for v in o["step"][w]]) for w in WHEN}
    return out


def fmt(v):
    return f"{v[0]:+.2f} ± {v[1]:.2f}" + {-1: " ↓", 0: "", 1: " ↑"}[sign(*v)]


def report(R, seeds, commit):
    a = analyse(R)
    t = ["# When does the drug act: learning, recall or both?", "",
         f"Seeds {seeds}; levels {list(LEVELS)}; code commit {commit}. Rules: spec change log "
         "(written before this run). Differences are paired by circuit, mean ± standard error; "
         "↓ / ↑ = beyond 2 standard errors. \"Not clear\" does not mean \"no effect\".", "",
         f"Placebo gain from learning list 2 (completeness, learning on minus off): {fmt(a['gain0'])}. "
         f"List 1 completeness when list 2 is not learned (no interference) minus normal: "
         f"{fmt(a['list1_no_list2'])}.", ""]
    for d in DRUGS:
        o = a[d]
        t += [f"## {d}", "",
              f"**Re-test of {'D1' if d == 'scopolamine' else 'D3'} on new circuits: "
              f"{o['rep_verdict'].upper()}** (drug in both phases, right-memory score, the same rule as before).",
              "", "| level | list 2 | list 1 |", "|---|---|---|"]
        t += [f"| {x} | {fmt(o['rep']['hit2'][i])} | {fmt(o['rep']['hit1'][i])} |" for i, x in enumerate(LEVELS)]
        t += ["", "**Which step?** Change in the gain from learning list 2, compared with placebo:", "",
              "| level | drug in learning only | drug in recall only | both (not used for the answer) |",
              "|---|---|---|---|"]
        t += ["| " + " | ".join([str(x)] + [fmt(o["step"][w][i]) for w in WHEN]) + " |" for i, x in enumerate(LEVELS)]
        t += ["", f"- Drug in **learning** only: **{o['step_verdict']['learn']}**",
              f"- Drug in **recall** only: **{o['step_verdict']['recall']}**", "",
              "Reported, not scored (completeness differences from placebo; strengthening is relative to placebo):", "",
              "| level | when | list 2, learning on | list 2, learning off | list 1, learning on | "
              "connection strengthening | CA3 Hz in recall |", "|---|---|---|---|---|---|---|"]
        t += [f"| {x} | {w} | {fmt(o['own2'][w][i])} | {fmt(o['floor2'][w][i])} | {fmt(o['own1'][w][i])} | "
              f"{o['up'][w][i]:.2f}× | {o['recall_hz'][w][i]:.2f} |" for i, x in enumerate(LEVELS) for w in WHEN]
        t.append("")
    return "\n".join(t)


# --- commands ------------------------------------------------------------------------------

def check():
    """Protocol checks and timing on a training seed. Not a result."""
    s = 21
    T = [(s, "placebo", 0.0, "none", True), (s, "placebo", 0.0, "none", False)]
    for d in DRUGS:
        T += [(s, d, 0.5, w, True) for w in WHEN]
    T += [(s, "scopolamine", 0.5, "learn", False)]
    O = [("original", s, ())] + [("original", s, ((d, 0.5),)) for d in DRUGS]
    t0 = time.time()
    R = simulate(T + O, os.path.join(RESULTS, "when_check.jsonl"))
    print(f"wall time for 12 jobs: {(time.time() - t0) / 60:.1f} min (0.0 = read from the saved file)")
    ok = True

    def claim(text, true):
        nonlocal ok
        ok &= bool(true)
        print(("  ok    " if true else "  WRONG ") + text)

    for o in O:
        new = R[T[0]] if not o[2] else R[(s, o[2][0][0], 0.5, "both", True)]
        claim(f"same scores as the D1/D3 code: {dict(o[2]) or 'placebo'}",
              all(abs(R[o][a] - new[b]) < 1e-12 for a, b in
                  (("list1", "hit1"), ("list2", "hit2"), ("own1", "own1"), ("own2", "own2"))))
    for d in DRUGS:
        l, r, b = (R[(s, d, 0.5, w, True)] for w in WHEN)
        claim(f"{d}: learning is identical in 'learn' and 'both'", l["up"] == b["up"] and l["down"] == b["down"])
        claim(f"{d}: recall-only learns exactly like placebo", r["up"] == R[T[0]]["up"] and r["down"] == R[T[0]]["down"])
        claim(f"{d}: the drug changes learning when it is on", l["up"] != R[T[0]]["up"])
    for t in T:
        if not t[4]:
            claim(f"learning off changes no connection: {t[1:4]}", R[t]["up"] == 0 and R[t]["down"] == 0)
    print("ALL CHECKS PASS" if ok else "A CHECK FAILED")
    sys.exit(0 if ok else 1)


def main_run():
    files = ["ame/brain", "scripts/brain_when.py", "data/drugs.json", "results/frozen_setting.json"]
    if subprocess.run(["git", "status", "--porcelain", "--"] + files, cwd=ROOT, capture_output=True,
                      text=True, check=True).stdout.strip():
        sys.exit("Commit the code and settings first, so the result can be traced to one version.")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    C = conditions()
    R = simulate([(s,) + c for c in C for s in SEEDS], os.path.join(RESULTS, "when_progress.jsonl"))
    by = {c: [R[(s,) + c] for s in SEEDS] for c in C}
    with open(os.path.join(RESULTS, "when_raw.json"), "w") as f:
        json.dump(dict(seeds=SEEDS, levels=LEVELS, commit=commit,
                       results=[dict(condition=c, rows=v) for c, v in by.items()]), f, indent=1)
    text = report(by, SEEDS, commit)
    with open(os.path.join(RESULTS, "when.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text.encode("ascii", "replace").decode())


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--run"]:
        main_run()
    else:
        sys.exit(__doc__)
