"""Scoring for scripts/receiver_experiment.py. Rules: spec change log 2026-12-11, fixed before the
counted circuits were recorded. Differences are paired by circuit: mean and standard error."""
import os

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DOSES = (0, 25, 50, 100, 200, 400, 800)
TOP = DOSES[-1]


def val(c, cond, n):
    return c["res"]["genuine:0" if n == 0 else f"{cond}:{n}"]["complete"]


def paired(res, a, b):
    d = np.array([val(c, *a) - val(c, *b) for c in res])
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


def beyond(m, se):
    return abs(m) > 2 * se


def report(res, s):
    L = []
    none = np.mean([val(c, "genuine", 0) for c in res])
    q1 = paired(res, ("genuine", TOP), ("genuine", 0))
    v1 = ("yes" if beyond(*q1) and q1[0] >= 0.10 else
          "small" if beyond(*q1) and q1[0] > 0 else "no clear effect")
    q2 = paired(res, ("genuine", TOP), ("shuffled", TOP))
    v2 = "yes" if beyond(*q2) and q2[0] > 0 else "not shown"
    sig = [n for n in DOSES[1:] if beyond(*paired(res, ("genuine", n), ("genuine", 0)))
           and paired(res, ("genuine", n), ("genuine", 0))[0] > 0]
    means = {n: np.mean([val(c, "genuine", n) for c in res]) for n in DOSES}
    best = max(DOSES[1:], key=lambda n: means[n])
    down = paired(res, ("genuine", TOP), ("genuine", best)) if best != TOP else (0.0, 1.0)
    last = paired(res, ("genuine", TOP), ("genuine", DOSES[-2]))
    v3 = ("turns down" if best != TOP and beyond(*down) and down[0] < 0 else
          "plateau" if not beyond(*last) else "still rising")
    gp = np.mean([val(c, "perfect", TOP) - val(c, "genuine", 0) for c in res])
    share = (q1[0] / gp) if gp > 0 else float("nan")
    # descriptive: do memories replayed more often gain more?
    x, y = [], []
    for c in res:
        sh = np.array(c["replay_share"], float) / max(1, sum(c["replay_share"]))
        g = np.array(c["res"][f"genuine:{TOP}"]["each"]) - np.array(c["res"]["genuine:0"]["each"])
        x += sh.tolist(); y += g.tolist()
    rho = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
    nb = [c["n_bursts"] for c in res]

    L += ["# Can a second memory system learn from hippocampal replay alone?", "",
          f"Circuits {res[0]['seed']}-{res[-1]['seed']} (frozen hippocampus, new circuits); receiver setting "
          f"rate {s.rate}, gain {s.gain} (chosen on training circuits 21-23 from 'none' and 'perfect' only). "
          f"Rules: spec change log 2026-12-11, fixed before these circuits were recorded. Bursts per 60 s sleep: "
          f"{min(nb)}-{max(nb)}. Completeness = share of a memory's receiver code rebuilt from half its input, "
          "hippocampus disconnected. Differences paired by circuit, mean ± SE.", "",
          "| Replay events | genuine | shuffled | perfect (upper bound) | genuine − none |",
          "|---|---|---|---|---|"]
    for n in DOSES:
        g = np.mean([val(c, "genuine", n) for c in res])
        sh = np.mean([val(c, "shuffled", n) for c in res]) if n else g
        pf = np.mean([val(c, "perfect", n) for c in res]) if n else g
        d = paired(res, ("genuine", n), ("genuine", 0)) if n else (0.0, 0.0)
        L.append(f"| {n} | {g:.3f} | {sh:.3f} | {pf:.3f} | {d[0]:+.3f} ± {d[1]:.3f}{' ↑' if n and beyond(*d) and d[0] > 0 else ' ↓' if n and beyond(*d) else ''} |")
    L += ["", f"- **Q1 Does real replay build recall without the hippocampus? {v1}.** "
              f"{TOP} events vs none: {q1[0]:+.3f} ± {q1[1]:.3f} (none {none:.3f}; needs ≥ +0.10 beyond 2 SE).",
          f"- **Q2 Is it the memory content, not just activity? {v2}.** Genuine vs shuffled at {TOP}: "
              f"{q2[0]:+.3f} ± {q2[1]:.3f}.",
          f"- **Q3 Dose: {v3}.** Doses beyond 2 SE above none: {sig or 'none'}; best mean at {best}.",
          f"- **Q4 Share of the upper bound reached at {TOP} events:** {share:.0%} "
              f"(perfect − none {gp:+.3f}).",
          f"- Descriptive: memories replayed more often gained more? correlation {rho:+.2f} "
              f"({len(x)} memories).", "",
          "A computational stand-in for the cortex, not cortical neurons. Event counts are not nights. "
          "Replay comes from one 60 s sleep with hippocampal learning off."]
    with open(os.path.join(ROOT, "results", "receiver.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
