"""
Weakened inhibition (an early Alzheimer's change) during learning, recall or both, in a rested
circuit (frozen circuit; rules in the spec change log, written before the counted run).

In Alzheimer's, DG and CA3 become overactive, linked to failing inhibition (Yassa 2010; Bakker
2012; Palop & Mucke 2016). In a person it is weak all the time. Here inhibition onto DG or CA3 is
a reversible dial, so on identical copies of one circuit it can be weakened while memories are
stored, while they are recalled, or both. That separates storing from recalling, which a study in
people cannot do. Copies share wiring, memories, cues and random input; only the dial differs.

12 memories per circuit: 4 distinct and 4 similar pairs (50% shared input). Every cue starts from
the same rested, saved state (15 s rest at normal inhibition), so cues cannot affect each other.
Every copy is scored against the same codes: each memory's response in the untrained circuit,
recorded with learning off and normal inhibition, then undone.

    python scripts/brain_inhibition.py --check    training seeds: protocol checks and timing
    python scripts/brain_inhibition.py --run      counted run (seeds 141-152)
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

from ame.brain.drugs import LEVELS  # noqa: E402   loss of inhibition: 10% ... 90%

SEEDS = list(range(141, 153))
CHECK_SEEDS = (21, 22)
SITES = ("dg", "ca3")
N_DISTINCT, N_PAIRS, OVERLAP = 4, 4, 0.5
REST_MS = 15000.0      # 10 x tau_ahp (1.5 s), the slowest process in the model
LEAK = 0.02            # recovery check: leftover effect on completeness, including 2 SE, at most this
QUIET, HIGH = 0.5, 2.0 # flags only: CA3 activity below half or above twice the normal copy's
NEED = 3               # an effect must hold at 3 of the 5 levels
NORMAL_ON, NORMAL_OFF = ("normal", 0.0, True), ("normal", 0.0, False)
CODE = ["ame/brain", "scripts/brain_inhibition.py", "results/frozen_setting.json"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def dial(site, level):
    """Inhibition scales onto DG and CA3: 1 = normal, 1 - level at the weakened site."""
    return dict(dg=1.0 - level if site == "dg" else 1.0, ca3=1.0 - level if site == "ca3" else 1.0)


def partner(k):
    """Index of the similar memory paired with k, or None for a distinct memory."""
    if k < N_DISTINCT:
        return None
    return k + N_PAIRS if k < N_DISTINCT + N_PAIRS else k - N_PAIRS


def run(task):
    """One copy. task = (seed, site weakened while learning, level, learning on[, architecture]).

    The optional fifth element names a wiring design from results/architecture_tuned.json, for the
    architecture test. It travels in the task rather than in a module global because a pool worker
    on Windows re-imports this module and would not see a global set at run time. Without it the
    frozen design is used and the behaviour is exactly as before.
    """
    seed, site, level, learn_on = task[:4]
    arch = task[4] if len(task) > 4 else None
    t_start = time.time()
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr, make_patterns, similar_to
    from ame.brain.measure import Inhibition, learn, recall, recall_quick
    if arch is None:
        with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
            L = Layout(**json.load(f)["kw"])
    else:
        with open(os.path.join(RESULTS, "architecture_tuned.json")) as f:
            L = Layout(**json.load(f)["arch"][arch]["kw"])
    h = Hippocampus(L, seed=seed)
    inh = Inhibition(h)
    rng = np.random.default_rng(seed)
    distinct = make_patterns(N_DISTINCT, L.n_ec, 20, rng)
    base = make_patterns(N_PAIRS, L.n_ec, 20, rng)
    pats = distinct + base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in base]
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    order = rng.permutation(len(pats))
    n = len(pats)

    def weights():
        return {k: np.array(h.S[k].w_plastic) for k in h.learning}

    def noise(step):                                # same random input in every copy, per step
        b2.seed(2_000_000 + 1000 * seed + step)

    h.net.store("start")
    # common codes: each memory shown to the untrained circuit, normal inhibition, learning off, undone
    h.can_learn = False
    codes = []
    for k, p in enumerate(pats):
        h.net.restore("start")
        noise(100 + k)
        codes.append(learn(h, p)[0])
    code_id = hashlib.sha256(np.concatenate(codes).astype("<f8").tobytes()).hexdigest()[:16]

    # learning, with inhibition normal or weakened
    h.net.restore("start")
    noise(0)
    inh.set(**dial(site, level))
    h.can_learn = learn_on
    before, act, own_codes = weights(), dict(dg=[], ca3=[]), [None] * n
    for k in order:
        own_codes[k], a = learn(h, pats[k])
        for area in act:
            act[area].append(a[area]["hz"])
    after = weights()
    up = sum(float(np.clip(after[k] - before[k], 0, None).sum()) for k in after)
    down = sum(float(np.clip(before[k] - after[k], 0, None).sum()) for k in after)
    ahp_end = float(np.abs(np.array(h.cells.z_ahp_)).mean())

    # inhibition back to normal, rest, and save the rested circuit
    inh.set()
    noise(1)
    h.rest(REST_MS)
    ahp_rested = float(np.abs(np.array(h.cells.z_ahp_)).mean())
    h.net.store("rested")

    def test(s, x):
        """Every cue starts from the same rested moment, with inhibition set for recall."""
        out, hz_ca3, hz_dg = [], [], []
        for k, cue in enumerate(cues):
            h.net.restore("rested")
            inh.set(**dial(s, x))
            noise(200 + k)
            o, a = recall_quick(h, cue)
            out.append(np.array(o))
            hz_ca3.append(a["ca3"]["hz"])
            hz_dg.append(a["dg"]["hz"])
        own = [corr(o, codes[k]) for k, o in enumerate(out)]
        right = [float(int(np.argmax([corr(o, c) for c in codes])) == k and o.std() > 0) for k, o in enumerate(out)]
        sim = [k for k in range(n) if partner(k) is not None]
        pm = [own[k] - corr(out[k], codes[partner(k)]) for k in sim]
        return dict(own=float(np.mean(own)), own_d=float(np.mean(own[:N_DISTINCT])),
                    own_s=float(np.mean([own[k] for k in sim])), pair_margin=float(np.mean(pm)),
                    right_d=float(np.mean(right[:N_DISTINCT])), right_s=float(np.mean([right[k] for k in sim])),
                    enc=float(np.mean([corr(o, own_codes[k]) for k, o in enumerate(out)])),
                    ca3_hz=float(np.mean(hz_ca3)), dg_hz=float(np.mean(hz_dg))), out

    tests = {}
    tests["none"], first = test("normal", 0.0)
    if site == "normal":                            # weakened only at recall, on the normal copies
        for s in SITES:
            for x in LEVELS:
                tests[f"{s}@{x}"], _ = test(s, x)
    else:                                           # weakened in both phases
        tests["same"], _ = test(site, level)
    r = dict(up=up, down=down, learn_dg_hz=float(np.mean(act["dg"])), learn_ca3_hz=float(np.mean(act["ca3"])),
             ahp_end=ahp_end, ahp_rested=ahp_rested, code_id=code_id, tests=tests)
    if seed in CHECK_SEEDS:
        _, again = test("normal", 0.0)
        h.net.restore("rested")
        now = weights()
        r["repeat_ok"] = all((a == b).all() for a, b in zip(first, again))
        r["weights_ok"] = all((now[k] == after[k]).all() for k in now)
        quick_ok = True
        for s, x in (("normal", 0.0), (site, level)):
            got = []
            for f in (recall, recall_quick):
                h.net.restore("rested")
                inh.set(**dial(s, x))
                noise(200)
                got.append(np.array(f(h, cues[0])[0]))
            quick_ok &= bool((got[0] == got[1]).all())
        r["quick_ok"] = quick_ok
    r["minutes"] = (time.time() - t_start) / 60
    return r


def job(task):
    return task, run(task)


def conditions():
    return [NORMAL_ON, NORMAL_OFF] + [(s, x, on) for s in SITES for x in LEVELS for on in (True, False)]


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


def flag(ratio):
    return " QUIET" if ratio < QUIET else (" HIGH" if ratio > HIGH else "")


def analyse(R):
    """R: {(site, level, learning on): [result per seed, in the same seed order]}."""
    def v(c, f, test="none"):
        return np.array([r["tests"][test][f] for r in R[c]])

    def mean(c, f):
        return float(np.mean([r[f] for r in R[c]]))

    N, N0 = NORMAL_ON, NORMAL_OFF
    g0 = v(N, "own") - v(N0, "own")
    out = dict(gain0=stat(g0), learned=sign(stat(g0)) > 0,
               same_codes=all(len({R[c][i]["code_id"] for c in R}) == 1 for i in range(len(R[N]))),
               pm0=stat(v(N, "pair_margin")))
    out["valid"] = out["learned"] and out["same_codes"]
    LESS, MORE = "the gain from learning is reduced", "the gain from learning is increased"
    for s in SITES:
        rows = []
        for x in LEVELS:
            on, of, t = (s, x, True), (s, x, False), f"{s}@{x}"
            leak = [stat(v(of, f) - v(N0, f)) for f in ("own_d", "own_s")]
            rows.append(dict(
                level=x, leak=leak, clean=all(abs(m) + 2 * se <= LEAK for m, se in leak),
                both=stat((v(on, "own", "same") - v(of, "own", "same")) - g0),
                learn=stat((v(on, "own") - v(of, "own")) - g0),
                recall=stat((v(N, "own", t) - v(N0, "own", t)) - g0),
                confuse=stat(v(on, "pair_margin", "same") - v(N, "pair_margin")),
                confuse_learn=stat(v(on, "pair_margin") - v(N, "pair_margin")),
                confuse_recall=stat(v(N, "pair_margin", t) - v(N, "pair_margin")),
                both_d=stat(v(on, "own_d", "same") - v(N, "own_d")), both_s=stat(v(on, "own_s", "same") - v(N, "own_s")),
                right_s=stat(v(on, "right_s", "same") - v(N, "right_s")),
                up=mean(on, "up") / mean(N, "up"),
                down=mean(on, "down") / mean(N, "down"),
                learn_hz=dict(dg=mean(on, "learn_dg_hz") / mean(N, "learn_dg_hz"),
                              ca3=mean(on, "learn_ca3_hz") / mean(N, "learn_ca3_hz")),
                both_hz=float(v(on, "ca3_hz", "same").mean() / v(N, "ca3_hz").mean()),
                recall_hz=float(v(N, "ca3_hz", t).mean() / v(N, "ca3_hz").mean()),
                recall_dg_hz=float(v(N, "dg_hz", t).mean() / v(N, "dg_hz").mean())))
        ok = [r for r in rows if r["clean"]]
        testable = out["valid"] and len(ok) >= NEED
        out[s] = dict(
            rows=rows, n_clean=len(ok),
            q1=verdict([sign(r["both"]) for r in ok], LESS, MORE) if testable else "not testable",
            q2=verdict([sign(r["learn"]) for r in ok], LESS, MORE) if testable else "not testable",
            q3=verdict([sign(r["recall"]) for r in rows], LESS, MORE) if out["valid"] else "not testable",
            q4=(verdict([sign(r["confuse"]) for r in ok], "similar memories are more confused",
                        "similar memories are less confused") if testable else "not testable"))
    return out


def fmt(x):
    return f"{x[0]:+.3f} ± {x[1]:.3f}" + {-1: " ↓", 0: "", 1: " ↑"}[sign(x)]


def report(R, seeds, commit):
    a = analyse(R)
    ahp = [r["ahp_rested"] / r["ahp_end"] for c in R for r in R[c] if r["ahp_end"] > 1e-15]
    t = ["# Weakened inhibition during learning, recall or both, in a rested circuit", "",
         f"Seeds {seeds}; loss of inhibition {list(LEVELS)}; code commit {commit}; rest {REST_MS / 1000:.0f} s. "
         "Rules: spec change log (written before this run). Differences are paired by circuit, mean ± standard "
         "error; ↓ / ↑ = beyond 2 standard errors. \"No clear effect\" does not mean \"no effect\". "
         "Gain from learning = completeness with learning on minus off, against the same codes in every copy.", "",
         f"- **Did the normal circuit learn?** Gain from learning {fmt(a['gain0'])}: {'yes' if a['learned'] else 'NO'}.",
         f"- **Same scoring codes in every copy of a circuit:** {'yes' if a['same_codes'] else 'NO'}.",
         f"- **Experiment valid (both of the above):** {'yes' if a['valid'] else 'NO: every verdict is not testable'}.",
         f"- Similar pairs, normal circuit: own code minus partner's code {fmt(a['pm0'])}.",
         "- Slow after-spike adaptation left after the rest (largest share of its value before the rest): "
         f"{f'{max(ahp):.3%}' if ahp else 'none to measure'}.", ""]
    for s in SITES:
        o = a[s]
        t += [f"## Inhibition onto {s.upper()} weakened", "",
              f"1. Weak while learning and recalling (as in the disease): **{o['q1']}** ({o['n_clean']}/5 levels pass recovery)",
              f"2. Weak only while learning, tested normally: **{o['q2']}**",
              f"3. Weak only while recalling, normal learning: **{o['q3']}**",
              f"4. Weak in both, similar pairs (own minus partner's code): **{o['q4']}**", "",
              f"| loss | recovery: distinct / similar, learning off (limit {LEAK}) | 1. both | 2. learning only | "
              "3. recall only | 4. similar pairs, both | CA3 activity, both / recall only vs normal |",
              "|---|---|---|---|---|---|---|"]
        t += [f"| {r['level']} | {fmt(r['leak'][0])} / {fmt(r['leak'][1])} {'pass' if r['clean'] else 'FAIL'} | "
              f"{fmt(r['both'])} | {fmt(r['learn'])} | {fmt(r['recall'])} | {fmt(r['confuse'])} | "
              f"{r['both_hz']:.2f}×{flag(r['both_hz'])} / {r['recall_hz']:.2f}×{flag(r['recall_hz'])} |" for r in o["rows"]]
        t += ["", "Reported, not scored (learning on, vs the normal copy):", "",
              "| loss | completeness, distinct / similar (both) | right memory, similar (both) | similar pairs: learning only / recall only | "
              "strengthening / weakening | activity while learning, DG / CA3 | DG in recall only |",
              "|---|---|---|---|---|---|---|"]
        t += [f"| {r['level']} | {fmt(r['both_d'])} / {fmt(r['both_s'])} | {fmt(r['right_s'])} | "
              f"{fmt(r['confuse_learn'])} / {fmt(r['confuse_recall'])} | {r['up']:.2f}× / {r['down']:.2f}× | "
              f"{r['learn_hz']['dg']:.2f}× / {r['learn_hz']['ca3']:.2f}× | {r['recall_dg_hz']:.2f}× |" for r in o["rows"]]
        t.append("")
    return "\n".join(t)


# --- commands ------------------------------------------------------------------------------

def check():
    """Protocol checks and timing on training seeds. Not a result, and not used to set limits."""
    T = [(s, *c) for s in CHECK_SEEDS for c in (NORMAL_ON, NORMAL_OFF, *[(x, 0.9, on) for x in SITES
                                                                        for on in (True, False)])]
    t0 = time.time()
    path = os.path.join(RESULTS, "inhibition_rested_check.jsonl")
    version = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:12]
    R = simulate(T, path, version)
    print(f"wall time for {len(T)} jobs: {(time.time() - t0) / 60:.1f} min (0.0 = read from the saved file); job minutes: "
          f"normal {max(R[t]['minutes'] for t in T if t[1] == 'normal'):.1f}, "
          f"weakened {max(R[t]['minutes'] for t in T if t[1] != 'normal'):.1f}")
    ok = True

    def claim(text, true):
        nonlocal ok
        ok &= bool(true)
        print(("  ok    " if true else "  WRONG ") + text)

    claim("every copy: repeating all cues gives identical responses", all(R[t]["repeat_ok"] for t in T))
    claim("every copy: testing changed no connection", all(R[t]["weights_ok"] for t in T))
    claim("every copy: quick recall gives the same response as recall", all(R[t]["quick_ok"] for t in T))
    claim("learning off changed no connection", all(R[t]["up"] == 0 and R[t]["down"] == 0 for t in T if not t[3]))
    claim("learning on changed connections (normal)", all(R[(s, *NORMAL_ON)]["up"] > 0 for s in CHECK_SEEDS))
    claim("all copies of a circuit share the same scoring codes",
          all(len({R[t]["code_id"] for t in T if t[0] == s}) == 1 for s in CHECK_SEEDS))
    claim("the rest leaves under 0.1% of the slow adaptation",
          all(R[t]["ahp_rested"] <= 1e-3 * R[t]["ahp_end"] + 1e-15 for t in T))
    claim("normal copies include every recall-only test (10 plus normal)",
          all(len(R[t]["tests"]) == 11 for t in T if t[1] == "normal"))
    print("For information only (2 circuits, 90% loss):")
    for s in CHECK_SEEDS:
        n = lambda c, f, k="none": R[(s, *c)]["tests"][k][f]  # noqa: E731
        print(f"  seed {s}: normal gain {n(NORMAL_ON, 'own') - n(NORMAL_OFF, 'own'):+.3f}; "
              f"pair margin {n(NORMAL_ON, 'pair_margin'):+.3f}; CA3 {n(NORMAL_ON, 'ca3_hz'):.2f} Hz")
        for x in SITES:
            c1, c0 = (x, 0.9, True), (x, 0.9, False)
            print(f"    {x}: leftover (learning off) distinct {n(c0, 'own_d') - n(NORMAL_OFF, 'own_d'):+.4f}, "
                  f"similar {n(c0, 'own_s') - n(NORMAL_OFF, 'own_s'):+.4f}; CA3 in recall: both "
                  f"{n(c1, 'ca3_hz', 'same'):.2f} Hz, recall only {n(NORMAL_ON, 'ca3_hz', f'{x}@0.9'):.2f} Hz; "
                  f"learning CA3 {R[(s, *c1)]['learn_ca3_hz']:.2f} Hz")
    print("ALL CHECKS PASS" if ok else "A CHECK FAILED")
    sys.exit(0 if ok else 1)


def main_run():
    if git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the code and settings first, so the result can be traced to one version.")
    commit = git("log", "-1", "--format=%h", "--", *CODE)    # last change to the code, not to the notes
    C = conditions()
    R = simulate([(s, *c) for c in C for s in SEEDS], os.path.join(RESULTS, "inhibition_progress.jsonl"), commit)
    by = {c: [R[(s, *c)] for s in SEEDS] for c in C}
    with open(os.path.join(RESULTS, "inhibition_raw.json"), "w") as f:
        json.dump(dict(seeds=SEEDS, levels=LEVELS, commit=commit,
                       results=[dict(condition=c, rows=v) for c, v in by.items()]), f, indent=1)
    text = report(by, SEEDS, commit)
    with open(os.path.join(RESULTS, "inhibition.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text.encode("ascii", "replace").decode())


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--run"]:
        main_run()
    else:
        sys.exit(__doc__)
