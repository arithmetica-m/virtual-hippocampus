"""Neural prototype: do the networks deliver functions the equation engine lacks, and do
brain behaviours emerge without hand-set numbers? Requirements F1-F5: docs/neural_plan.md.

    python scripts/neural_tests.py          # writes results/neural.md
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np  # noqa: E402

from ame.neural import NeuralMemory, random_items  # noqa: E402

CUE = 200


def corrupt(cue, frac, rng, wrong=False):
    """Remove `frac` of the cue's active units (and, if `wrong`, switch on as many wrong ones)."""
    c = cue.copy()
    on, off = np.flatnonzero(c), np.flatnonzero(c == 0)
    k = int(round(frac * len(on)))
    c[rng.choice(on, k, replace=False)] = 0
    if wrong:
        c[rng.choice(off, k, replace=False)] = 1
    return c


def nearest(cue, X, rows):
    """Nearest-neighbour lookup over stored cues (the RAG-like baseline)."""
    C = X[rows, :CUE]
    sims = C @ cue / (np.linalg.norm(C, axis=1) * (np.linalg.norm(cue) + 1e-12) + 1e-12)
    return rows[int(np.argmax(sims))]


def f1_partial_cue(M=300):
    X, rng = random_items(M), np.random.default_rng(11)
    m = NeuralMemory()
    for x in X:
        m.store(x)
    exact = {X[i, :CUE].tobytes(): i for i in range(M)}
    rows, out = np.arange(M), []
    for frac in (0.0, 0.3, 0.5, 0.7):
        for wrong in (False, True):
            if frac == 0 and wrong:
                continue
            idx = rng.choice(M, 150, replace=False)
            cues = [corrupt(X[i, :CUE], frac, rng, wrong) for i in idx]
            ca3 = np.mean([m.recall(c, list(rows), "hpc") == i for c, i in zip(cues, idx)])
            ex = np.mean([exact.get(c.tobytes()) == i for c, i in zip(cues, idx)])
            nn = np.mean([nearest(c, X, rows) == i for c, i in zip(cues, idx)])
            out.append((f"{int(frac * 100)}% {'replaced by wrong bits' if wrong else 'missing'}", ca3, ex, nn))
    return out


def f2_degradation(M=300):
    X, rng = random_items(M), np.random.default_rng(12)
    out = []
    for f in (0.0, 0.1, 0.3, 0.5, 0.7, 0.85):
        m = NeuralMemory(seed=3)
        for x in X:
            m.store(x)
        m.lesion(f)
        idx = rng.choice(M, 150, replace=False)
        ca3 = np.mean([m.recall(X[i, :CUE], list(range(M)), "hpc") == i for i in idx])
        slots = 1.0 - f                                     # one memory per slot: lost if hit
        keep = np.flatnonzero(rng.random(M) >= f)           # nearest-neighbour store losing records
        nn_rows = np.mean([(i in set(keep)) and nearest(X[i, :CUE], X, keep) == i for i in idx]) if len(keep) else 0.0
        out.append((f, ca3, slots, nn_rows))
    return out


def similar_items(pairs, overlap, seed=13):
    """Pairs of memories that share `overlap` of their active units (cue and content)."""
    base = random_items(pairs, seed=seed)
    rng = np.random.default_rng(seed + 1)
    X = []
    for b in base:
        sib = b.copy()
        for lo, hi in ((0, CUE), (CUE, 2 * CUE)):
            on = lo + np.flatnonzero(b[lo:hi])
            off = lo + np.flatnonzero(b[lo:hi] == 0)
            k = int(round((1 - overlap) * len(on)))
            sib[rng.choice(on, k, replace=False)] = 0
            sib[rng.choice(off, k, replace=False)] = 1
        X += [b, sib]
    return np.array(X)


def f3_separation(pairs=100, overlap=0.8):
    X = similar_items(pairs, overlap)
    M = len(X)
    out = {}
    for label, dg in (("with dentate gyrus (sparse, expanded code)", True),
                      ("without (CA3 gets the raw input pattern)", False)):
        m = NeuralMemory(dg=dg, n_ca3=1000 if dg else 400)
        for x in X:
            m.store(x)
        res = [m.recall(X[i, :CUE], list(range(M)), "hpc") for i in range(M)]
        correct = np.mean([r == i for i, r in enumerate(res)])
        confused = np.mean([r == (i ^ 1) for i, r in enumerate(res)])
        out[label] = (correct, confused)
    return out


def life(eta, days=40, per_day=8, replays=40, lesion=1.0, seed=4):
    """Store `per_day` memories a day, replay into the cortex each night, then lesion CA3 and
    test recall from the cortex. Returns accuracy by age (days since the memory was stored)."""
    X = random_items(days * per_day, seed=seed)
    m = NeuralMemory(eta=eta, seed=seed)
    for d in range(days):
        for j in range(per_day):
            m.store(X[d * per_day + j])
        m.replay(replays)
    m.lesion(lesion)
    M = len(X)
    acc = np.array([m.recall(X[i, :CUE], list(range(M))) == i for i in range(M)], float)
    age = np.array([days - 1 - i // per_day for i in range(M)])
    return acc, age


def f4_ribot():
    out = []
    for lesion in (1.0, 0.7):
        acc, age = life(eta=0.05, lesion=lesion)
        bins = [(0, 5), (5, 10), (10, 20), (20, 30), (30, 40)]
        out.append((lesion, [(f"{lo}-{hi} days", acc[(age >= lo) & (age < hi)].mean()) for lo, hi in bins]))
    return out


def f5_eta():
    out = []
    for eta in (0.005, 0.02, 0.05, 0.2, 0.5, 1.0):
        acc, age = life(eta=eta)
        out.append((eta, acc[age >= 20].mean(), acc[age < 10].mean(), acc.mean()))
    return out


def main():
    lines = ["# Neural prototype -- functions and emergent behaviour\n",
             "Requirements fixed beforehand: docs/neural_plan.md. CA3: 1,000 neurons, 3% active."]
    print("F1...", flush=True)
    lines += ["\n## F1 recall from a damaged cue (300 memories stored)\n",
              "| cue damage | CA3 attractor | exact lookup (engine) | nearest neighbour (RAG-like) |",
              "|---|---|---|---|"]
    lines += [f"| {lab} | {a:.2f} | {b:.2f} | {c:.2f} |" for lab, a, b, c in f1_partial_cue()]
    print("F2...", flush=True)
    lines += ["\n## F2 losing storage (300 memories stored)\n",
              "| fraction destroyed | CA3 (neurons killed) | one memory per slot (engine) | nearest-neighbour store (records lost) |",
              "|---|---|---|---|"]
    lines += [f"| {f:.2f} | {a:.2f} | {b:.2f} | {c:.2f} |" for f, a, b, c in f2_degradation()]
    print("F3...", flush=True)
    lines += ["\n## F3 telling similar memories apart (100 pairs sharing 80% of their active units)\n",
              "| | correct | recalled its look-alike |", "|---|---|---|"]
    lines += [f"| {k} | {c:.2f} | {x:.2f} |" for k, (c, x) in f3_separation().items()]
    print("F4...", flush=True)
    lines += ["\n## F4 Ribot gradient from replay alone (40 days, 8 memories/day, then CA3 lesioned)\n"]
    for lesion, rows in f4_ribot():
        lines.append(f"- CA3 lesion {int(lesion * 100)}%: " + ", ".join(f"{k}: {v:.2f}" for k, v in rows))
    print("F5...", flush=True)
    lines += ["\n## F5 cortical learning rate (full CA3 lesion; cortex only)\n",
              "| eta | old memories (20-40 days) | recent (0-10 days) | all |", "|---|---|---|---|"]
    lines += [f"| {e} | {o:.2f} | {r:.2f} | {a:.2f} |" for e, o, r, a in f5_eta()]
    path = os.path.join(os.path.dirname(__file__), "..", "results", "neural.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
