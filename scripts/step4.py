"""Step 4 experiment: brain-inspired versions vs the best baseline, fairly.

1. tune every system (ACT-R included) on 30 TRAINING lives, per budget
2. grade on 100 TEST lives: ACT-R, v1, v2, v3, v4
3. paired tests: is the engine really better than ACT-R, life by life?
4. the v4 trade-off curve: how much context recall costs in overall score
5. ablations: switch off one mechanism at a time -> what did each contribute?
6. robustness: a much noisier emotion signal -> does the advantage survive?

    python scripts/step4.py          # writes results/step4.md
"""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import METRICS, evaluate, paired_difference  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.systems.baselines import ACTR  # noqa: E402
from ame.world import LifeConfig, generate_lives  # noqa: E402

BUDGETS = (None, 60, 30)
TRAIN = generate_lives(30, seed=0)
TEST = generate_lives(100, seed=1000)
RETRO_GRID = [dict(retro_gain=g, anchor_threshold=a)
              for g, a in itertools.product((0.1, 0.25, 0.5, 0.75, 1.0), (0.6, 0.8))]
OUT = []


def log(line=""):
    print(line, flush=True)
    OUT.append(line)


def best(systems, lives, budget):
    res = evaluate(systems, lives, budget)
    i = max(range(len(res)), key=lambda j: res[j].mean("overall"))
    return systems[i], res[i]


def clone(m, name, **changes):
    kw = dict(changepoint=m.changepoint, reconsolidation=m.reconsolidation, tagging=m.tagging,
              triage=m.triage, retro=m.retro, eps=m.eps, prior_rate=m.prior_rate, beta=m.beta,
              triage_threshold=m.triage_threshold, history_strength=m.history_strength,
              retro_gain=m.retro_gain, anchor_threshold=m.anchor_threshold)
    kw.update(changes)
    return AdaptiveMemory(name=name, **kw)


def tune(budget):
    actr, _ = best([ACTR(d, t) for d, t in itertools.product(
        (0.3, 0.5, 0.7), (-4, -3, -2.5, -2, -1.5, -1, -0.5))], TRAIN, budget)
    v2, _ = best([AdaptiveMemory(changepoint=True, reconsolidation=True, eps=e,
                                 prior_rate=r / 365, name="v2")
                  for e, r in itertools.product((0.02, 0.05, 0.1, 0.2), (0.5, 1, 2, 4))],
                 TRAIN, budget)
    v3, v3_train = best([clone(v2, "v3", tagging=True, triage=True, beta=b, triage_threshold=th,
                               history_strength=hs)
                         for b, th, hs in itertools.product((2, 4, 6, 10), (0.0, 0.2, 0.4, 0.6),
                                                            (0, 1.5, 3, 5))], TRAIN, budget)
    # v4: the most context recall available for at most 0.01 loss in overall (training lives)
    cands = [clone(v3, "v4", retro=True, **g) for g in RETRO_GRID]
    res = evaluate(cands, TRAIN, budget)
    ok = [(r.mean("context_recall"), i) for i, r in enumerate(res)
          if r.mean("overall") >= v3_train.mean("overall") - 0.01]
    v4 = cands[max(ok)[1]] if ok else clone(v3, "v4", retro=True, retro_gain=0.0)
    return actr, v2, v3, v4


def settings(m):
    if isinstance(m, ACTR):
        return f"d={m.d:g}, τ={m.tau:g}"
    parts = [f"ε={m.eps:g}", f"prior changes={m.prior_rate * 365:g}/yr"]
    if m.tagging:
        parts += [f"β={m.beta:g}", f"triage={m.triage_threshold:g}", f"history={m.history_strength:g}"]
    if m.retro:
        parts += [f"retro gain={m.retro_gain:g}", f"anchor≥{m.anchor_threshold:g}"]
    return ", ".join(parts)


def fmt(r, m):
    return f"{r.mean(m):.1f} ± {r.ci(m):.1f}" if m == "mean_size" else f"{r.mean(m):.3f} ± {r.ci(m):.3f}"


def main():
    t0 = time.time()
    log("# Step 4: brain-inspired memory vs the best baseline\n")
    log("All settings tuned on 30 training lives (seeds 0-29), separately per budget. "
        "Every number below is from 100 separate test lives (seeds 1000-1099). "
        "`context_recall` is reported separately and is never part of `overall`.")
    tuned = {}
    for budget in BUDGETS:
        label = "unlimited" if budget is None else f"{budget} items"
        actr, v2, v3, v4 = tune(budget)
        tuned[budget] = (actr, v2, v3, v4)
        systems = [actr, AdaptiveMemory(name="v1_two_systems"), clone(v2, "v2_change_detection"),
                   clone(v3, "v3_emotional_tagging"), clone(v4, "v4_emotional_anchors")]
        res = evaluate(systems, TEST, budget)
        log(f"\n## Budget: {label}\n")
        for s in (actr, v2, v3, v4):
            log(f"- **{s.name}** tuned: {settings(s)}")
        log("")
        log("| system | " + " | ".join(METRICS) + " |")
        log("|---|" + "---|" * len(METRICS))
        for r in res:
            log(f"| {r.system} | " + " | ".join(fmt(r, m) for m in METRICS) + " |")
        log("\nPaired tests against ACT-R (same 100 lives; difference, p-value):\n")
        log("| metric | v2 − ACT-R | v3 − ACT-R | v4 − ACT-R |")
        log("|---|---|---|---|")
        for m in ("overall", "current_acc", "stale_rate", "misled_rate", "past_acc",
                  "important_recall", "context_recall"):
            cells = []
            for r in res[2:]:
                d = paired_difference(r, res[0], m)
                cells.append(f"{d['diff']:+.3f} (p={d['p']:.2g})")
            log(f"| {m} | " + " | ".join(cells) + " |")
        print(f"   [{time.time() - t0:.0f}s]", flush=True)

    log("\n## The v4 trade-off: buying context recall\n")
    log("Retroactive tagging lends strength to ordinary moments around emotional ones. "
        "More lending means more context recalled, but less space for everything else.\n")
    for budget in (60, 30):
        _, _, v3, _ = tuned[budget]
        curve = [clone(v3, "v3 (no lending)")] + [
            clone(v3, f"gain {g:g}", retro=True, retro_gain=g, anchor_threshold=0.6)
            for g in (0.1, 0.25, 0.5, 0.75, 1.0)]
        res = evaluate(curve, TEST, budget)
        log(f"\n### Budget {budget}\n")
        log("| setting | overall | important recall | context recall | size |")
        log("|---|---|---|---|---|")
        for r in res:
            log(f"| {r.system} | {r.mean('overall'):.3f} | {r.mean('important_recall'):.3f} | "
                f"{r.mean('context_recall'):.3f} | {r.mean('mean_size'):.1f} |")
        print(f"   [{time.time() - t0:.0f}s]", flush=True)

    log("\n## Ablations: switch off one mechanism at a time\n")
    log("Starting from v4 with its tuned settings; Δ is paired against the full system.\n")
    for budget in (60, 30):
        _, _, _, v4 = tuned[budget]
        variants = [clone(v4, "v4 (all on)"),
                    clone(v4, "− change detection", changepoint=False),
                    clone(v4, "− reconsolidation", reconsolidation=False),
                    clone(v4, "− emotional tagging", tagging=False),
                    clone(v4, "− sleep triage", triage=False),
                    clone(v4, "− retroactive tagging", retro=False)]
        res = evaluate(variants, TEST, budget)
        log(f"\n### Budget {budget}\n")
        log("| variant | overall | Δ overall (p) | stale | misled | past | important | trivial | context | size |")
        log("|---|---|---|---|---|---|---|---|---|---|")
        for r in res:
            d = None if r is res[0] else paired_difference(r, res[0], "overall")
            dt = "—" if d is None else f"{d['diff']:+.3f} ({d['p']:.2g})"
            log(f"| {r.system} | {r.mean('overall'):.3f} | {dt} | {r.mean('stale_rate'):.3f} | "
                f"{r.mean('misled_rate'):.3f} | {r.mean('past_acc'):.3f} | "
                f"{r.mean('important_recall'):.3f} | {r.mean('trivial_recall'):.3f} | "
                f"{r.mean('context_recall'):.3f} | {r.mean('mean_size'):.1f} |")
        print(f"   [{time.time() - t0:.0f}s]", flush=True)

    log("\n## Robustness: a noisier emotion signal (budget 60)\n")
    log("The simulation ties emotion to importance, which could flatter emotional tagging. "
        "Here the emotion cue is made much noisier, with every setting left as tuned above.\n")
    log("| emotion noise (sd) | ACT-R overall | v4 overall | v4 important recall | v4 trivial recall |")
    log("|---|---|---|---|---|")
    actr, _, _, v4 = tuned[60]
    for noise in (0.15, 0.3, 0.5):
        lives = generate_lives(100, seed=1000, config=LifeConfig(emotion_noise=noise))
        a, b = evaluate([actr, clone(v4, "v4")], lives, 60)
        log(f"| {noise} | {a.mean('overall'):.3f} | {b.mean('overall'):.3f} | "
            f"{b.mean('important_recall'):.3f} | {b.mean('trivial_recall'):.3f} |")

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "step4.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    print(f"\nwritten results/step4.md  [{time.time() - t0:.0f}s]")


if __name__ == "__main__":
    main()
