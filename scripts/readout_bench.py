"""
Readout bench: how much can a measurement that does not know the answer key tell you about a
memory system? (Rules: spec change log 2026-12-17, written before the counted run.)

Proxies (ame/brain/readouts.py) are computable from activity alone. Ground truth (completeness,
right memory, confusion with a similar partner) needs the stored code. Only a model has both, so
only a model can measure how often a proxy says "fine" while the memory is damaged.

The perturbation is present throughout: while memories are learned, through the rest, and at
recall. That is the realistic case, not a test of when a treatment should act.

    python scripts/readout_bench.py --check     training seeds 21-22, protocol and timing
    python scripts/readout_bench.py --run       counted run (seeds 201-212)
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

from ame.brain.drugs import LEVELS          # noqa: E402  0.1 ... 0.9
from ame.brain.readouts import NAMES as _N  # noqa: E402
NAMES = _N + ("ripple_hz",)        # ripples are only defined for the sleep window

SEEDS = list(range(201, 213))
CHECK_SEEDS = (21, 22)
N_DISTINCT, N_PAIRS, OVERLAP = 4, 4, 0.5
REST_MS = 15000.0
SLEEP_MS = 10000.0         # measurement-only sleep, on a branch that is thrown away (see below)
DAMAGED = 0.05             # completeness must fall by at least this to count as damaged
BAND = 2.0                 # a proxy reads "normal" inside mean +/- 2 SD of the controls
FAMILIES = ("ca3_inh", "dg_inh", "scopolamine", "ketamine")
PROGRESS = os.path.join(RESULTS, "readout_progress.jsonl")


def conditions():
    out = [("control", 0.0)]
    for fam in FAMILIES:
        out += [(fam, x) for x in LEVELS]
    return out


def partner(k):
    """Index of the similar partner of memory k, or None for the distinct ones."""
    if k < N_DISTINCT:
        return None
    j = k - N_DISTINCT
    return N_DISTINCT + (j + N_PAIRS) % (2 * N_PAIRS)


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()


def run(task):
    """One copy: one circuit under one condition, present the whole time."""
    seed, fam, level = task
    t_start = time.time()
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr, make_patterns, similar_to
    from ame.brain.drugs import receptors
    from ame.brain.measure import Inhibition, recall_quick
    from ame.brain import readouts
    from brian2 import ms as MS
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    inh = Inhibition(h)
    rng = np.random.default_rng(seed)
    distinct = make_patterns(N_DISTINCT, L.n_ec, 20, rng)
    base = make_patterns(N_PAIRS, L.n_ec, 20, rng)
    pats = distinct + base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in base]
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    order = rng.permutation(len(pats))
    n = len(pats)

    def noise(step):
        b2.seed(2_000_000 + 1000 * seed + step)

    def apply_condition():
        """Set the perturbation. Inhibition families scale the dial; drugs set receptors."""
        if fam == "ca3_inh":
            inh.set(ca3=1.0 - level)
        elif fam == "dg_inh":
            inh.set(dg=1.0 - level)
        elif fam in ("scopolamine", "ketamine"):
            h.apply(receptors({fam: level}))

    h.net.store("start")
    # common codes: every memory shown to the untrained circuit, unperturbed, learning off
    h.can_learn = False
    codes = []
    for k, p in enumerate(pats):
        h.net.restore("start")
        noise(100 + k)
        codes.append(np.array(h.learn(p)["ca3"]))
    code_id = hashlib.sha256(np.concatenate(codes).astype("<f8").tobytes()).hexdigest()[:16]

    # --- learning, with the perturbation on -------------------------------------------------
    h.net.restore("start")
    noise(0)
    h.can_learn = True
    apply_condition()
    learn_px = []
    for k in order:
        t0 = float(h.net.t / MS)
        h.learn(pats[k])
        learn_px.append(readouts.window(h, t0, t0 + L.learn_ms))

    # --- rest, perturbation still on ---------------------------------------------------------
    noise(1)
    h.rest(REST_MS)
    h.net.store("rested")
    # Quiet wakeful rest is silent in this model by construction (no spontaneous drive, EC near
    # zero), so it can carry no information. The off-task window is a sleep instead, run with
    # learning off on a branch that is restored away afterwards, so measuring cannot change recall.
    noise(2)
    t0 = float(h.net.t / MS)
    st, si = h.sleep(SLEEP_MS, plastic=False)
    rest_px = readouts.window(h, t0 + 300.0, t0 + SLEEP_MS)
    rest_px["ripple_hz"] = len(h.ripples(st, si, SLEEP_MS)) / (SLEEP_MS / 1000.0)
    h.net.restore("rested")

    # --- recall ------------------------------------------------------------------------------
    out, recall_px = [], []
    for k, cue in enumerate(cues):
        h.net.restore("rested")
        apply_condition()
        noise(200 + k)
        t0 = float(h.net.t / MS)
        o = recall_quick(h, cue)[0]
        out.append(np.array(o))
        recall_px.append(readouts.window(h, t0, t0 + L.test_ms))
    own = [corr(o, codes[k]) for k, o in enumerate(out)]
    right = [float(int(np.argmax([corr(o, c) for c in codes])) == k and o.std() > 0) for k, o in enumerate(out)]
    sim = [k for k in range(n) if partner(k) is not None]
    pm = [own[k] - corr(out[k], codes[partner(k)]) for k in sim]

    def avg(rows):
        keys = [k for k in NAMES if rows[0].get(k) is not None]
        return {k: float(np.mean([r[k] for r in rows])) for k in keys}

    return dict(task=[seed, fam, level], commit=commit(), code_id=code_id,
                minutes=(time.time() - t_start) / 60,
                truth=dict(own=float(np.mean(own)), own_d=float(np.mean(own[:N_DISTINCT])),
                           own_s=float(np.mean([own[k] for k in sim])),
                           right=float(np.mean(right)), pair_margin=float(np.mean(pm))),
                proxy=dict(learn=avg(learn_px), sleep=avg([rest_px]), recall=avg(recall_px)))


def done():
    if not os.path.exists(PROGRESS):
        return {}
    out = {}
    for line in open(PROGRESS):
        if line.strip():
            r = json.loads(line)
            out[tuple(r["task"])] = r
    return out


def main():
    mode = sys.argv[1:2]
    seeds = list(CHECK_SEEDS) if mode == ["--check"] else SEEDS
    if mode not in (["--check"], ["--run"]):
        print(__doc__)
        return
    tasks = [(s, f, x) for s in seeds for f, x in conditions()]
    have = done() if mode == ["--run"] else {}
    todo = [t for t in tasks if t not in have]
    print(f"{len(tasks)} simulations, {len(todo)} to run", flush=True)
    t0 = time.time()
    with Pool(12) as pool, open(PROGRESS if mode == ["--run"] else os.devnull, "a") as fh:
        rows = list(have.values())
        for k, r in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            rows.append(r)
            if k % 12 == 0 or k == len(todo):
                print(f"  {k}/{len(todo)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    if mode == ["--check"]:
        c = [r for r in rows if r["task"][1] == "control"]
        print("code ids identical within a circuit:",
              all(len({r["code_id"] for r in rows if r["task"][0] == s}) == 1 for s in seeds))
        print("control completeness:", [round(r["truth"]["own"], 3) for r in c])
        for w in ("learn", "sleep", "recall"):
            print(f"  {w}: " + ", ".join(f"{k} {c[0]['proxy'][w][k]:.3g}" for k in c[0]["proxy"][w]))
        from readout_report import report
        report(rows, out_name="readout_bench_check")
        worst = max(rows, key=lambda r: r["minutes"])
        print(f"slowest simulation {worst['minutes']:.1f} min; "
              f"estimated counted run {len(SEEDS) * len(conditions()) * np.mean([r['minutes'] for r in rows]) / 12 / 60:.1f} h")
    else:
        from readout_report import report
        report(rows)


if __name__ == "__main__":
    main()
