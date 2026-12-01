"""
Drug effects on learning and on recall, tested in a RESTED circuit (frozen circuit; rules in the
spec change log, written before the counted run). Fixes two problems found in brain_when.py:
  1. Recall started 150 ms after learning, so cell state carried over. Here the drug is removed
     and the circuit rests for 15 s (10 x its slowest time constant) first. The rested circuit is
     saved, and every cue starts from that same saved moment, so cues cannot affect each other.
  2. A list-2 memory was scored against a code recorded on the drug. Here every copy of a circuit
     is scored against the same drug-free codes ("common" codes, recorded after list 1 and undone).

Copies of one circuit share wiring, memories, cues and random input. Only the drug, and whether
list 2 is learned, differ. Safeguards borrowed from human studies: an identical placebo copy for
each treated copy, a rest after the drug, monitored activity (flagged, never used to drop a
level), and a recovery check. Model levels are not human doses.

    python scripts/brain_rested.py --check    training seeds: protocol checks and timing
    python scripts/brain_rested.py --run      counted run (seeds 121-132)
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

from ame.brain.drugs import LEVELS  # noqa: E402

SEEDS = list(range(121, 133))
CHECK_SEEDS = (21, 22)
DRUGS = ("scopolamine", "ketamine")
OVERLAP = 0.5
REST_MS = 15000.0      # 10 x tau_ahp (1.5 s), the slowest process in the model
LEAK = 0.02            # recovery check: leftover effect on completeness, including 2 SE, at most this
MARGIN = 0.05          # list 1 counts as spared only if its drop, including 2 SE, is at most this
QUIET = 0.5            # flag: CA3 activity below half of the placebo copy's
NEED = 3               # a pattern must hold at 3 of the 5 levels
PLACEBO_ON, PLACEBO_OFF = ("placebo", 0.0, True), ("placebo", 0.0, False)
CODE = ["ame/brain", "scripts/brain_rested.py", "data/drugs.json", "results/frozen_setting.json"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def run(task):
    """One copy. task = (seed, drug while list 2 is learned, level, learning on for list 2)."""
    seed, drug, level, learn2 = task
    t_start = time.time()
    import brian2 as b2
    from ame.brain.cells import Receptors
    from ame.brain.circuit import Hippocampus, Layout, corr, make_patterns, similar_to
    from ame.brain.drugs import receptors
    from ame.brain.measure import learn, recall
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    A = make_patterns(10, L.n_ec, 20, rng)
    B = [similar_to(p, L.n_ec, OVERLAP, rng) for p in A]
    cues = [rng.choice(p, 10, replace=False) for p in A + B]
    off = Receptors()

    def weights():
        return {k: np.array(h.S[k].w_plastic) for k in h.learning}

    def noise(step):                                # same random input in every copy, per step
        b2.seed(1_000_000 + 1000 * seed + step)

    # list 1: drug-free, always learned
    codes = [learn(h, p)[0] for p in A]
    h.net.store("list1")

    # common list-2 codes: each item shown drug-free without learning, then undone
    h.can_learn = False
    for k, p in enumerate(B):
        h.net.restore("list1")
        h.apply(off)
        noise(100 + k)
        codes.append(learn(h, p)[0])
    code_id = hashlib.sha256(np.concatenate(codes).astype("<f8").tobytes()).hexdigest()[:16]

    # list 2, with or without the drug
    h.net.restore("list1")
    noise(0)
    h.apply(receptors({drug: level}) if level > 0 else off)
    h.can_learn = learn2
    before, acts, own_codes = weights(), [], []
    for p in B:
        c, a = learn(h, p)
        own_codes.append(c)
        acts.append(a["ca3"]["hz"])
    after = weights()
    up = sum(float(np.clip(after[k] - before[k], 0, None).sum()) for k in after)
    down = sum(float(np.clip(before[k] - after[k], 0, None).sum()) for k in after)
    ahp_end = float(np.abs(np.array(h.cells.z_ahp_)).mean())

    # remove the drug, rest, and save the rested circuit
    h.apply(off)
    noise(1)
    h.rest(REST_MS)
    ahp_rested = float(np.abs(np.array(h.cells.z_ahp_)).mean())
    h.net.store("rested")

    def test(state):
        """Every cue starts from the same rested moment, with its own random input."""
        out, hz = [], []
        for k, cue in enumerate(cues):
            h.net.restore("rested")
            h.apply(state)
            noise(200 + k)
            o, a = recall(h, cue)
            out.append(np.array(o))
            hz.append(a["ca3"]["hz"])
        own = [corr(o, codes[k]) for k, o in enumerate(out)]
        best = [float(int(np.argmax([corr(o, c) for c in codes])) == k and o.std() > 0) for k, o in enumerate(out)]
        enc = [corr(out[10 + k], own_codes[k]) for k in range(10)]
        return dict(own1=float(np.mean(own[:10])), own2=float(np.mean(own[10:])),
                    right1=float(np.mean(best[:10])), right2=float(np.mean(best[10:])),
                    enc2=float(np.mean(enc)), hz=float(np.mean(hz))), out

    tests, first = {}, None
    tests["none"], first = test(off)
    if drug == "placebo":                           # drug only at recall, on the placebo copies
        for d in DRUGS:
            for x in LEVELS:
                tests[f"{d}@{x}"], _ = test(receptors({d: x}))
    r = dict(up=up, down=down, learn_hz=float(np.mean(acts)), ahp_end=ahp_end, ahp_rested=ahp_rested,
             code_id=code_id, tests=tests)
    if seed in CHECK_SEEDS:
        _, again = test(off)
        h.net.restore("rested")
        now = weights()
        r["repeat_ok"] = all((a == b).all() for a, b in zip(first, again))
        r["weights_ok"] = all((now[k] == after[k]).all() for k in now)
    r["minutes"] = (time.time() - t_start) / 60
    return r


def job(task):
    return task, run(task)


def conditions():
    return [PLACEBO_ON, PLACEBO_OFF] + [(d, x, on) for d in DRUGS for x in LEVELS for on in (True, False)]


def simulate(tasks, path, commit):
    """Run the tasks not saved yet, saving each as it finishes. Never mixes two code versions."""
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue                        # blank, or cut off by a crash: that job reruns
                if d["commit"] != commit:
                    sys.exit(f"{path} has results from commit {d['commit']}, but the code is now {commit}. "
                             "Return to that version; don't mix them.")
                done[tuple(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} already done, {len(todo)} to run", flush=True)
    if todo:
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")                         # never join onto a cut-off last line
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo, chunksize=1), 1):
                out.write(json.dumps(dict(task=task, commit=commit, r=r)) + "\n")
                out.flush()
                done[task] = r
                if n % 12 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)} done", flush=True)
    return {t: done[t] for t in tasks}


# --- analysis ------------------------------------------------------------------------------

def stat(d):
    d = np.asarray(d, float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def sign(v):
    """-1 below -2 SE, +1 above +2 SE, 0 otherwise (the project's rule everywhere)."""
    return -1 if v[0] < -2 * v[1] else (1 if v[0] > 2 * v[1] else 0)


def verdict(signs, low, high):
    if sum(s < 0 for s in signs) >= NEED:
        return low
    return high if sum(s > 0 for s in signs) >= NEED else "no clear effect"


def analyse(R):
    """R: {(drug, level, learning on): [result per seed, in the same seed order]}."""
    def v(c, f, test="none"):
        return np.array([r["tests"][test][f] for r in R[c]])

    def hz(c):
        return float(np.mean([r["learn_hz"] for r in R[c]]))

    P, P0 = PLACEBO_ON, PLACEBO_OFF
    g0 = v(P, "own2") - v(P0, "own2")
    out = dict(gain0=stat(g0), learned=sign(stat(g0)) > 0,
               same_codes=all(len({R[c][i]["code_id"] for c in R}) == 1 for i in range(len(R[P]))))
    out["valid"] = out["learned"] and out["same_codes"]
    for d in DRUGS:
        rows = []
        for i, x in enumerate(LEVELS):
            on, of, t = (d, x, True), (d, x, False), f"{d}@{x}"
            leak = [stat(v(of, f) - v(P0, f)) for f in ("own1", "own2")]
            clean = all(abs(m) + 2 * se <= LEAK for m, se in leak)
            gain = stat((v(on, "own2") - v(of, "own2")) - g0)
            list1 = stat(v(on, "own1") - v(P, "own1"))
            rows.append(dict(
                level=x, leak=leak, clean=clean, gain=gain, list1=list1,
                spared=list1[0] - 2 * list1[1] >= -MARGIN,
                own2=stat(v(on, "own2") - v(P, "own2")), enc2=stat(v(on, "enc2") - v(P, "enc2")),
                up=float(np.mean([r["up"] for r in R[on]]) / np.mean([r["up"] for r in R[P]])),
                learn_hz=hz(on) / hz(P),
                rec1=stat(v(P, "own1", t) - v(P, "own1")), rec2=stat(v(P, "own2", t) - v(P, "own2")),
                rec_right1=stat(v(P, "right1", t) - v(P, "right1")),
                rec_off2=stat(v(P0, "own2", t) - v(P0, "own2")),
                rec_hz=float(v(P, "hz", t).mean() / v(P, "hz").mean())))
        ok = [r for r in rows if r["clean"]]
        less = [sign(r["gain"]) for r in ok]
        testable = out["valid"] and len(ok) >= NEED
        out[d] = dict(
            rows=rows, n_clean=len(ok),
            q1=verdict(less, "less is learned", "more is learned") if testable else "not testable",
            q2=("not testable" if not testable else "pattern holds" if
                sum(s < 0 and r["spared"] for s, r in zip(less, ok)) >= NEED else "pattern does not hold"),
            q3=(verdict([sign(r["rec1"]) for r in rows], "recall of older memories is impaired",
                        "recall of older memories is improved") if out["valid"] else "not testable"))
    return out


def fmt(x):
    return f"{x[0]:+.3f} ± {x[1]:.3f}" + {-1: " ↓", 0: "", 1: " ↑"}[sign(x)]


def report(R, seeds, commit):
    a = analyse(R)
    ahp = [r["ahp_rested"] / r["ahp_end"] for c in R for r in R[c] if r["ahp_end"] > 1e-15]
    t = ["# Drug effects on learning and recall, tested in a rested circuit", "",
         f"Seeds {seeds}; levels {list(LEVELS)}; code commit {commit}; rest {REST_MS / 1000:.0f} s. Rules: "
         "spec change log (written before this run). Completeness differences are paired by circuit, mean ± "
         "standard error; ↓ / ↑ = beyond 2 standard errors. \"No clear effect\" does not mean \"no effect\". "
         "Model levels are not human doses.", "",
         f"- **Did placebo learn list 2?** Gain from learning {fmt(a['gain0'])}: {'yes' if a['learned'] else 'NO'}.",
         f"- **Same scoring codes in every copy of a circuit:** {'yes' if a['same_codes'] else 'NO'}.",
         f"- **Experiment valid (both of the above):** {'yes' if a['valid'] else 'NO: every verdict is not testable'}.",
         "- Slow after-spike adaptation left after the rest (largest share of its value before the rest, where "
         f"there was any): {f'{max(ahp):.3%}' if ahp else 'none to measure'}.", ""]
    for d in DRUGS:
        o = a[d]
        t += [f"## {d}", "",
              f"1. Drug during learning, then removed and rested: **{o['q1']}** ({o['n_clean']}/5 levels pass recovery)",
              f"2. List 2 learned less and list 1 spared (drop, including 2 SE, at most {MARGIN}): **{o['q2']}**",
              f"3. Drug only during recall, rested placebo circuit: **{o['q3']}**", "",
              "**Drug during learning only** (tested drug-free after the rest)", "",
              f"| level | recovery: list 1 / list 2, learning off (limit {LEAK}, including 2 SE) | change in gain, list 2 | "
              "list 1 | list 1 spared? | connection strengthening vs placebo | CA3 while learning vs placebo |",
              "|---|---|---|---|---|---|---|"]
        t += [f"| {r['level']} | {fmt(r['leak'][0])} / {fmt(r['leak'][1])} {'pass' if r['clean'] else 'FAIL'} | "
              f"{fmt(r['gain'])} | {fmt(r['list1'])} | {'yes' if r['spared'] else 'not shown'} | {r['up']:.2f}× | "
              f"{r['learn_hz']:.2f}×{' QUIET' if r['learn_hz'] < QUIET else ''} |" for r in o["rows"]]
        t += ["", "**Drug during recall only** (same rested placebo circuit and connections; only recall differs)", "",
              "| level | list 1 completeness | list 1 right memory | list 2 completeness | list 2, learning off | "
              "CA3 in recall vs placebo |", "|---|---|---|---|---|---|"]
        t += [f"| {r['level']} | {fmt(r['rec1'])} | {fmt(r['rec_right1'])} | {fmt(r['rec2'])} | {fmt(r['rec_off2'])} | "
              f"{r['rec_hz']:.2f}×{' QUIET' if r['rec_hz'] < QUIET else ''} |" for r in o["rows"]]
        t += ["", "Reported, not scored: list 2 after the drug during learning, as completeness against the "
              "common codes, then against the codes each copy formed while learning (which can change with "
              "the drug):", ""]
        t += [f"- {r['level']}: {fmt(r['own2'])}; {fmt(r['enc2'])}" for r in o["rows"]]
        t.append("")
    return "\n".join(t)


# --- commands ------------------------------------------------------------------------------

def check():
    """Protocol checks and timing on training seeds. Not a result, and not used to set limits."""
    T = [(s, *c) for s in CHECK_SEEDS for c in (PLACEBO_ON, PLACEBO_OFF, *[(d, 0.9, on) for d in DRUGS
                                                                            for on in (True, False)])]
    t0 = time.time()
    path = os.path.join(RESULTS, "rested_check.jsonl")
    version = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:12]
    R = simulate(T, path, version)
    print(f"wall time for {len(T)} jobs: {(time.time() - t0) / 60:.1f} min (0.0 = read from the saved file); job minutes: "
          f"placebo {max(R[t]['minutes'] for t in T if t[1] == 'placebo'):.1f}, "
          f"drug {max(R[t]['minutes'] for t in T if t[1] != 'placebo'):.1f}")
    ok = True

    def claim(text, true):
        nonlocal ok
        ok &= bool(true)
        print(("  ok    " if true else "  WRONG ") + text)

    claim("every copy: repeating all cues gives identical responses", all(R[t]["repeat_ok"] for t in T))
    claim("every copy: testing changed no connection", all(R[t]["weights_ok"] for t in T))
    claim("learning off changed no connection", all(R[t]["up"] == 0 and R[t]["down"] == 0 for t in T if not t[3]))
    claim("learning on changed connections (placebo)", all(R[(s, *PLACEBO_ON)]["up"] > 0 for s in CHECK_SEEDS))
    claim("all copies of a circuit share the same scoring codes",
          all(len({R[t]["code_id"] for t in T if t[0] == s}) == 1 for s in CHECK_SEEDS))
    claim("the rest leaves under 0.1% of the slow adaptation",
          all(R[t]["ahp_rested"] <= 1e-3 * R[t]["ahp_end"] + 1e-15 for t in T))
    claim("placebo copies include every recall-only test (10 plus drug-free)",
          all(len(R[t]["tests"]) == 11 for t in T if t[1] == "placebo"))
    print("For information only (2 circuits, level 0.9):")
    for s in CHECK_SEEDS:
        n = lambda c, f: R[(s, *c)]["tests"]["none"][f]  # noqa: E731
        print(f"  seed {s}: placebo gain from learning {n(PLACEBO_ON, 'own2') - n(PLACEBO_OFF, 'own2'):+.3f}")
        for d in DRUGS:
            c0 = (d, 0.9, False)
            print(f"    {d}: leftover effect list 1 {n(c0, 'own1') - n(PLACEBO_OFF, 'own1'):+.4f}, "
                  f"list 2 {n(c0, 'own2') - n(PLACEBO_OFF, 'own2'):+.4f}; slow adaptation "
                  f"{R[(s, *c0)]['ahp_end']:.2e} -> {R[(s, *c0)]['ahp_rested']:.2e} (end of list 2 -> rested)")
    print("ALL CHECKS PASS" if ok else "A CHECK FAILED")
    sys.exit(0 if ok else 1)


def main_run():
    if git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the code and settings first, so the result can be traced to one version.")
    commit = git("log", "-1", "--format=%h", "--", *CODE)    # last change to the code, not to the notes
    C = conditions()
    R = simulate([(s, *c) for c in C for s in SEEDS], os.path.join(RESULTS, "rested_progress.jsonl"), commit)
    by = {c: [R[(s, *c)] for s in SEEDS] for c in C}
    with open(os.path.join(RESULTS, "rested_raw.json"), "w") as f:
        json.dump(dict(seeds=SEEDS, levels=LEVELS, commit=commit,
                       results=[dict(condition=c, rows=v) for c, v in by.items()]), f, indent=1)
    text = report(by, SEEDS, commit)
    with open(os.path.join(RESULTS, "rested.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text.encode("ascii", "replace").decode())


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--run"]:
        main_run()
    else:
        sys.exit(__doc__)
