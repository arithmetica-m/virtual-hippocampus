"""Step 6 experiment: does the memory design still matter when input is real-ish language?

A. How well do the readers understand sentences with phrasings they never saw?
B. Every memory system under three reading conditions:
     perfect   -- the tidy structured truth (upper bound)
     reader    -- spelling patterns only
     meaning   -- plus a pretrained sentence model (all-MiniLM-L6-v2)

Readers are trained on 30 training lives; everything is graded on 50 test lives that use
a different phrasebook (unseen wordings and synonyms).

    python scripts/step6.py        # writes results/step6.md
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, paired_difference  # noqa: E402
from ame.reader import Reader, reader_accuracy  # noqa: E402
from ame.systems.adaptive import AdaptiveMemory  # noqa: E402
from ame.systems.baselines import ACTR, Log  # noqa: E402
from ame.systems.rag import RAG  # noqa: E402
from ame.world import generate_lives  # noqa: E402

TRAIN = generate_lives(30, seed=0)
TEST = generate_lives(50, seed=1000)
V4 = {None: dict(eps=0.05, prior_rate=0.5 / 365, beta=2, triage_threshold=0, history_strength=0,
                 retro_gain=0.5, anchor_threshold=0.6),
      60: dict(eps=0.1, prior_rate=1 / 365, beta=10, triage_threshold=0, history_strength=5,
               retro_gain=0.25, anchor_threshold=0.6)}
COLS = ("overall", "current_acc", "stale_rate", "misled_rate", "past_acc", "important_recall",
        "context_recall", "volatility_acc", "mean_size")


def systems(budget):
    return [Log(), ACTR(0.7, -4), RAG(),
            AdaptiveMemory(name="v4 (engine)", changepoint=True, reconsolidation=True,
                           tagging=True, triage=True, retro=True, **V4[budget])]


def main():
    t0 = time.time()
    out = ["# Step 6: from structured facts to language", "",
           "Readers trained on 30 training lives; all numbers from 50 test lives that speak with a "
           "**different phrasebook** (wordings and synonyms never seen in training).", ""]
    readers = {"reader": Reader(embed=False).fit(TRAIN), "meaning": Reader(embed=True).fit(TRAIN)}
    print(f"readers trained [{time.time() - t0:.0f}s]", flush=True)

    out += ["## A. How well the readers understand new phrasings", "",
            "| skill | spelling only | + meaning (pretrained) |", "|---|---|---|"]
    accs = {k: reader_accuracy(r, TEST) for k, r in readers.items()}
    for key in accs["reader"]:
        if key == "sentences":
            continue
        out.append(f"| {key} | {accs['reader'][key]:.3f} | {accs['meaning'][key]:.3f} |")
    out.append("")
    print("\n".join(out[-12:]), f"[{time.time() - t0:.0f}s]", flush=True)

    for budget in (None, 60):
        label = "unlimited" if budget is None else f"{budget} items"
        out += [f"## B. Memory systems, budget {label}", "",
                "| reading | system | " + " | ".join(COLS) + " |", "|---|---|" + "---|" * len(COLS)]
        by_cond = {}
        for cond in ("perfect", "reader", "meaning"):
            res = evaluate(systems(budget), TEST, budget,
                           reader=None if cond == "perfect" else readers[cond])
            by_cond[cond] = res
            for r in res:
                out.append(f"| {cond} | {r.system} | " + " | ".join(
                    f"{r.mean(m):.1f}" if m == "mean_size" else f"{r.mean(m):.3f}" for m in COLS) + " |")
            print(f"  {label} {cond} done [{time.time() - t0:.0f}s]", flush=True)
        out += ["", "Paired test, engine (v4) minus each baseline on overall, meaning reader:", "",
                "| vs | difference | p |", "|---|---|---|"]
        res = by_cond["meaning"]
        for r in res[:3]:
            d = paired_difference(res[3], r, "overall")
            out.append(f"| {r.system} | {d['diff']:+.3f} | {d['p']:.2g} |")
        out.append("")
        print("\n".join(out[-(len(res) * 3 + 10):]), flush=True)

    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "step6.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"written results/step6.md [{time.time() - t0:.0f}s]")


if __name__ == "__main__":
    main()
