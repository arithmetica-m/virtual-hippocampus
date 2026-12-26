"""
When does completing a memory turn into completing the wrong one?

CA3 rebuilds a memory from a fragment. The more aggressively it completes, the more often it must
finish a fragment as the wrong memory. This maps that boundary: how the outcome of a recall changes
with how similar the stored memories are, how much of the cue is given, how many memories have been
stored since, and how much CA3 inhibition is left.

Why a single completeness score is not enough: a circuit that returns nothing and a circuit that
confidently returns the wrong memory can score the same. Every recall here is instead sorted into
one of five outcomes, so the failure modes can be told apart.

Design (frozen before the counted run; rules in the spec change log):
  * 12 target memories per circuit: 6 pairs, one pair at each overlap in OVERLAPS. Overlap is
    varied inside one circuit rather than across circuits, so every overlap meets identical
    wiring, noise and interference.
  * Learn the 12, rest REST_MS, then recall each one at four cue fractions (CUES).
  * Then learn 12 more memories built the same way, rest again, and recall the original 12 again.
    The second pass is the interference test: does storing new memories bury the old ones?
  * Conditions: normal, CA3 inhibition at 0.3 (the one level of the inhibition run that leaves CA3
    activity inside its normal band) and at 0.7. Each is run with learning on and with learning
    off, because a 2026-12-26 re-analysis showed that an uncorrected separation measure reports
    cue-response changes as memory changes (results/learning_free_check.md).
  * Codes are the untrained circuit's response to each pattern, as in every other experiment here.

Outcome of one recall (own = match with its own code, other = best match among the 23 rivals):
    nothing   the response is flat, or matches no code at all (both below T_FLOOR)
    correct   own beats every rival by at least T_MARGIN
    wrong     some rival beats own by at least T_MARGIN
    blend     neither wins by that much
Both thresholds are 0.05, the effect size this project counts as damage elsewhere.

**Changed after the protocol check, before the counted run (logged in the spec).** The first
version called a recall correct when its own match passed an absolute bar set at half the healthy
value, 0.26. The check showed that bar is *below* what a circuit that never learned scores at the
fullest cue (0.356), because the codes are recorded from the untrained circuit, so an untrained
circuit matches its own code well by construction. An absolute bar therefore cannot mean "the
memory came back". The outcome is now decided by which code wins and by how much, which is
immune to that baseline, and every share is still reported against the learning-off arm.

Two scorings are recorded for every recall and reported side by side, because this project has
already found one scoring bug and a single measure should not be trusted: the correlation between
the response and the code (used everywhere else here), and the overlap of the sets of cells that
fired, which ignores rate and asks only which cells came on.

    python scripts/completion_map.py --check    training circuits: thresholds, protocol, timing
    python scripts/completion_map.py --run      counted run (circuits 221-232)
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

SEEDS = list(range(221, 233))
CHECK_SEEDS = (21, 22)
OVERLAPS = (0.1, 0.25, 0.4, 0.55, 0.7, 0.85)   # one pair per overlap: 12 target memories
CUES = (0.2, 0.4, 0.6, 0.8)                    # share of a memory's 20 input cells given back
REST_MS = 15000.0                              # 10 x tau_ahp, as everywhere else here
K_PATTERN = 20                                 # input cells per memory (the frozen setting's value)
T_MARGIN = 0.05                                # the effect size this project counts elsewhere
T_FLOOR = 0.05                                 # below this the response matches no code at all
CONDITIONS = tuple((site, lvl, on) for site, lvl in (("normal", 0.0), ("ca3", 0.3), ("ca3", 0.7))
                   for on in (True, False))
OUTCOMES = ("correct", "blend", "wrong", "nothing")
CODE = ["ame/brain", "scripts/completion_map.py", "results/frozen_setting.json"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def dial(site, level):
    return dict(dg=1.0, ca3=1.0 - level if site == "ca3" else 1.0)


def build(rng, n_ec):
    """6 pairs, one per overlap. Returns the patterns and each one's overlap and partner."""
    from ame.brain.circuit import make_patterns, similar_to
    pats, meta = [], []
    for ov in OVERLAPS:
        a = make_patterns(1, n_ec, K_PATTERN, rng)[0]
        b = similar_to(a, n_ec, ov, rng)
        i = len(pats)
        pats += [a, b]
        meta += [dict(overlap=ov, partner=i + 1), dict(overlap=ov, partner=i)]
    return pats, meta


def classify(own, other, flat):
    """Which code won, and by enough to call it. Applied in the parent after the run, never in a
    worker: on Windows a worker re-imports this module and would not see a run-time threshold."""
    if flat or max(own, other) < T_FLOOR:
        return "nothing"
    if own - other >= T_MARGIN:
        return "correct"
    if other - own >= T_MARGIN:
        return "wrong"
    return "blend"


def run(task):
    """One copy. task = (seed, site, level, learning on)."""
    seed, site, level, learn_on = task
    t0 = time.time()
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr
    from ame.brain.measure import Inhibition, learn, recall_quick
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    inh = Inhibition(h)
    rng = np.random.default_rng(seed)
    targets, meta = build(rng, L.n_ec)
    extra, _ = build(rng, L.n_ec)                  # the second list, built the same way
    allpats = targets + extra
    # cues are fixed per memory and cue fraction, so every condition is cued identically
    cues = {(k, f): rng.choice(p, int(round(f * K_PATTERN)), replace=False)
            for k, p in enumerate(targets) for f in CUES}
    order1, order2 = rng.permutation(len(targets)), rng.permutation(len(extra))

    def noise(step):
        b2.seed(3_000_000 + 1000 * seed + step)

    h.net.store("start")
    h.can_learn = False
    codes = []
    for k, p in enumerate(allpats):                # codes from the untrained circuit, then undone
        h.net.restore("start")
        noise(100 + k)
        codes.append(learn(h, p)[0])
    code_id = hashlib.sha256(np.concatenate(codes).astype("<f8").tobytes()).hexdigest()[:16]

    h.net.restore("start")
    noise(0)
    inh.set(**dial(site, level))
    h.can_learn = learn_on

    def learn_list(pats, order):
        for k in order:
            learn(h, pats[k])

    def probe(tag, step0):
        """Recall every target at every cue fraction, each from the same rested moment."""
        rows = []
        inh.set()                                  # rest and save at normal inhibition
        noise(step0)
        h.rest(REST_MS)
        h.net.store("rested")
        for k in range(len(targets)):
            for f in CUES:
                h.net.restore("rested")
                inh.set(**dial(site, level))       # the condition is present at recall too
                noise(step0 + 1 + k * len(CUES) + CUES.index(f))   # unique per (memory, cue)
                out, act = recall_quick(h, cues[(k, f)])
                out = np.array(out)
                cs = np.array([corr(out, c) for c in codes])
                a = out > 0
                js = np.array([float(np.sum(a & (c > 0)) / max(1, np.sum(a | (c > 0))))
                               for c in codes])
                own = float(cs[k])
                rank = np.argsort(cs)[::-1]
                who = int(next(i for i in rank if i != k))   # the best rival, by index
                rival = float(cs[who])
                rows.append(dict(pass_=tag, k=k, cue=f, overlap=meta[k]["overlap"],
                                 own=own, other=rival, other_k=who,
                                 other_is_partner=bool(who == meta[k]["partner"]),
                                 partner=float(cs[meta[k]["partner"]]),
                                 own_jac=float(js[k]),
                                 other_jac=float(np.delete(js, k).max()),
                                 flat=bool(out.std() == 0),
                                 ca3_hz=float(act["ca3"]["hz"])))
        inh.set(**dial(site, level))
        return rows

    learn_list(targets, order1)
    rows = probe("before", 1000)
    learn_list(extra, order2)
    rows += probe("after", 5000)

    return dict(rows=rows, code_id=code_id, minutes=(time.time() - t0) / 60.0)


def job(task):
    return task, run(task)


def simulate(tasks, path, commit):
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if d["commit"] != commit:
                    sys.exit(f"{path} holds results from commit {d['commit']}, code is now {commit}.")
                done[tuple(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} done, {len(todo)} to run", flush=True)
    if todo:
        t0 = time.time()
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo, chunksize=1), 1):
                out.write(json.dumps(dict(task=list(task), commit=commit, r=r)) + "\n")
                out.flush()
                done[task] = r
                if n % 6 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    return {t: done[t] for t in tasks}


def main():
    check = "--check" in sys.argv
    if not check and "--run" not in sys.argv:
        sys.exit(__doc__)
    if git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the model and this script before running; results are stamped with it.")
    commit = git("rev-parse", "--short", "HEAD")
    seeds = CHECK_SEEDS if check else SEEDS
    tasks = [(s, *c) for s in seeds for c in CONDITIONS]
    path = os.path.join(RESULTS, f"completion_progress{'_check' if check else ''}.jsonl")
    R = simulate(tasks, path, commit)

    rows = [dict(r, seed=t[0], site=t[1], level=t[2], learn=t[3])
            for t, d in R.items() for r in d["rows"]]
    if check:
        full = [r["own"] for r in rows
                if r["learn"] and r["site"] == "normal" and r["cue"] == max(CUES) and r["pass_"] == "before"]
        off = [r["own"] for r in rows
               if not r["learn"] and r["site"] == "normal" and r["cue"] == max(CUES) and r["pass_"] == "before"]
        print(f"\nhealthy own-match at the fullest cue: {np.mean(full):.3f} "
              f"(learning off: {np.mean(off):.3f})")
        print(f"suggested T_HIT = {0.5 * np.mean(full):.2f}  (half the healthy value)")
        print(f"slowest simulation {max(d['minutes'] for d in R.values()):.1f} min; "
              f"counted run estimated {np.mean([d['minutes'] for d in R.values()]) * len(SEEDS) * len(CONDITIONS) / 12 / 60:.1f} h")
        same = len({d["code_id"] for t, d in R.items() if t[0] == seeds[0]})
        print(f"all conditions of one circuit share their codes: {same == 1}")
        return
    for r in rows:
        r["outcome"] = classify(r["own"], r["other"], r["flat"])
        r["outcome_jac"] = classify(r["own_jac"], r["other_jac"], r["flat"])
    with open(os.path.join(RESULTS, "completion_map.json"), "w", encoding="utf-8") as f:
        json.dump(dict(commit=commit, seeds=seeds, t_floor=T_FLOOR, t_margin=T_MARGIN,
                       rows=rows), f)
    print(f"\n{len(rows)} recalls saved. Now run scripts/completion_report.py")


if __name__ == "__main__":
    main()
