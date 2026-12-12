"""
Does spreading replay evenly across memories transfer more of them? (spec change log 2026-12-12,
rules written before circuits 173-184 were recorded.)

Same receiver and setting as the receiver test (results/receiver_setting.json, unchanged).
For each circuit, at 400 and 800 events:
  none     - awake exposure only
  natural  - the first N recorded bursts (as in the receiver test)
  even     - N real bursts, N/10 per memory: each burst is labelled with the memory whose strong
             CA3 cells it activates most (bursts touching no memory's code are not used); each
             memory gets its own bursts in time order, reused from the start if it has too few
             in the 60 s recording. A memory with no burst at all gets none, and the others
             share its events. The receiver adds up link changes, so event order does not matter.
  perfect  - N events of the true CA3 codes (upper bound)

    python scripts/replay_record.py 173 ... 184
    python scripts/even_replay.py                 -> results/even_replay.md, even_replay_raw.json
    python scripts/even_replay.py 21 22 23        -> a check on training circuits (_check files)
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ame.brain.receiver import Receiver, Settings  # noqa: E402
from receiver_experiment import events, load, SETTINGS_FILE  # noqa: E402

CIRCUITS = tuple(int(a) for a in sys.argv[1:]) or tuple(range(173, 185))
OUT = "_check" if sys.argv[1:] else ""          # a run on other circuits (e.g. training) is only a check
DOSES = (400, 800)


def label(d):
    """Memory each burst replays most (share of its strong cells active); -1 if it touches none."""
    out = []
    for b in d["bursts"]:
        cells = set(b["cells"])
        o = np.array([np.mean([c in cells for c in code]) if code else 0.0 for code in d["codes"]])
        out.append(int(np.argmax(o)) if o.max() > 0 else -1)
    return np.array(out)


def even_events(d, n):
    lab = label(d)
    have = [m for m in range(10) if (lab == m).any()]
    per = [n // len(have) + (1 if k < n % len(have) else 0) for k in range(len(have))]
    out = []
    for m, q in zip(have, per):
        idx = np.flatnonzero(lab == m)
        reps = np.resize(idx, q)                         # own bursts in time order, reused if too few
        out += [np.array(d["bursts"][i]["cells"], int) for i in reps]
    return out, len(have)


def score(d, s, ev):
    r = Receiver(d["n_ec"], d["n_ca3"], s, seed=d["seed"])
    for p, c in zip(d["patterns"], d["codes"]):
        r.experience(np.array(p, int), np.array(c, int))
    for cells in ev:
        r.replay(cells)
    return [float(r.recall(np.array(c, int)) @ r.codes[m] / s.k) for m, c in enumerate(d["cues"])]


def circuit(args):
    seed, s = args
    d = load(seed)
    lab = label(d)
    share = np.bincount(lab[:max(DOSES)][lab[:max(DOSES)] >= 0], minlength=10).tolist()
    res = {"none": score(d, s, [])}
    used = {}
    for n in DOSES:
        res[f"natural:{n}"] = score(d, s, events(d, "genuine", n))
        ev, used[n] = even_events(d, n)
        res[f"even:{n}"] = score(d, s, ev)
        res[f"perfect:{n}"] = score(d, s, events(d, "perfect", n))
    counts = np.bincount(lab[lab >= 0], minlength=10).tolist()
    return dict(seed=seed, n_bursts=len(d["bursts"]), share_first800=share, bursts_per_memory=counts,
                memories_used=used, res=res)


def ps(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def verdict(m, se, pos="yes", neg="worse"):
    return pos if m > 2 * se else neg if m < -2 * se else "no clear effect"


def main():
    with open(SETTINGS_FILE) as f:
        s = Settings(**json.load(f)["settings"])
    with Pool(12) as pool:
        C = pool.map(circuit, [(seed, s) for seed in CIRCUITS])
    with open(os.path.join(ROOT, "results", f"even_replay{OUT}_raw.json"), "w") as f:
        json.dump(dict(settings=s.__dict__, circuits=C), f, indent=1)
    mean = lambda c, k: float(np.mean(c["res"][k]))
    T = DOSES[-1]
    q0 = ps([mean(c, f"natural:{T}") - mean(c, "none") for c in C])
    q0v = "yes" if q0[0] >= 0.10 and q0[0] > 2 * q0[1] else "small" if q0[0] > 2 * q0[1] else "no"
    q1 = {n: ps([mean(c, f"even:{n}") - mean(c, f"natural:{n}") for c in C]) for n in DOSES}
    lo, hi = [], []
    for c in C:
        order = np.argsort(c["share_first800"], kind="stable")      # least replayed first
        g = np.array(c["res"][f"even:{T}"]) - np.array(c["res"][f"natural:{T}"])
        lo.append(g[order[:5]].mean()); hi.append(g[order[5:]].mean())
    q2l, q2h = ps(lo), ps(hi)
    gp = np.mean([mean(c, f"perfect:{T}") - mean(c, "none") for c in C])
    sh_nat = np.mean([mean(c, f"natural:{T}") - mean(c, "none") for c in C]) / gp
    sh_even = np.mean([mean(c, f"even:{T}") - mean(c, "none") for c in C]) / gp
    L = ["# Does spreading replay evenly transfer more memories?" + (" (CHECK on other circuits, not a result)" if OUT else ""), "",
         f"Circuits {C[0]['seed']}-{C[-1]['seed']} ({'not the counted circuits' if OUT else 'new'}; frozen hippocampus). Receiver setting unchanged from the "
         f"receiver test (rate {s.rate}, gain {s.gain}). Rules: spec change log 2026-12-12, fixed before these "
         "circuits were recorded. Completeness of recall from half cues, hippocampus disconnected; differences "
         "paired by circuit, mean ± SE.", "",
         "| Events | none | natural | even | perfect | even − natural |", "|---|---|---|---|---|---|"]
    for n in DOSES:
        L.append(f"| {n} | {np.mean([mean(c, 'none') for c in C]):.3f} | "
                 f"{np.mean([mean(c, f'natural:{n}') for c in C]):.3f} | {np.mean([mean(c, f'even:{n}') for c in C]):.3f} | "
                 f"{np.mean([mean(c, f'perfect:{n}') for c in C]):.3f} | {q1[n][0]:+.3f} ± {q1[n][1]:.3f} |")
    reused = np.mean([sum(1 for b in c["bursts_per_memory"] if b < T // 10) for c in C])
    L += ["",
          f"- **Q0 Does the receiver result replicate on new circuits? {q0v}.** Natural replay at {T} vs none: "
          f"{q0[0]:+.3f} ± {q0[1]:.3f} (needs ≥ +0.10 beyond 2 SE; was +0.232).",
          f"- **Q1 Does even replay transfer more overall? {verdict(*q1[T])}.** Even − natural at {T}: "
          f"{q1[T][0]:+.3f} ± {q1[T][1]:.3f} (at 400: {q1[400][0]:+.3f} ± {q1[400][1]:.3f}, reported).",
          f"- **Q2 Who gains and who pays?** The 5 least-replayed memories per circuit: {q2l[0]:+.3f} ± {q2l[1]:.3f} "
          f"({verdict(*q2l, 'gain', 'lose')}); the 5 most-replayed: {q2h[0]:+.3f} ± {q2h[1]:.3f} "
          f"({verdict(*q2h, 'gain', 'lose')}).",
          f"- **Q3 Share of the improvement clean repetition gives, at {T}:** natural {sh_nat:.0%}, even {sh_even:.0%}.",
          "",
          f"Memories with fewer than {T // 10} labelled bursts in the whole 60 s (their bursts were reused): "
          f"{reused:.1f} per circuit. A computational stand-in for the cortex; event counts are not nights."]
    with open(os.path.join(ROOT, "results", f"even_replay{OUT}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
