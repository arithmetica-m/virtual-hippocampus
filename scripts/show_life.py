"""Print one simulated life as a diary, with the hidden truth the grader sees.

    python scripts/show_life.py            # seed 0
    python scripts/show_life.py 7 --all    # seed 7, every line
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.world import generate_life  # noqa: E402

TAG = {"state": "", "change": "  <- REAL CHANGE", "noise": "  <- NOT TRUE (misleading)",
       "retraction": "  <- takes back #{r}", "episode": ""}


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
    show_all = "--all" in sys.argv
    life = generate_life(seed)
    print("Summary:", life.summary(), "\n")

    print("Diary (hidden labels on the right are only visible to the grader):")
    lines = [o for o in life.observations
             if show_all or o.kind != "state" or o.slot == "study_goal"]
    for o in lines[: None if show_all else 45]:
        tag = TAG[o.kind].format(r=o.retracts)
        if o.kind == "episode":
            tag = f"  [salience {o.true_salience:.2f}]" + (" [asked to remember]" if o.remember_request else "")
        print(f"  #{o.id:<4} day {o.day:6.1f}  {o.text}{tag}")

    print("\nTrue timeline of study_goal:",
          " -> ".join(f"{v} (from day {d:.0f})" for d, v in life.timelines["study_goal"]))

    print("\nSample questions with their correct answers:")
    shown = set()
    for q in life.queries:
        if q.qtype in shown:
            continue
        shown.add(q.qtype)
        extra = f" as of day {q.at_day:.0f}" if q.at_day is not None else ""
        print(f"  day {q.day:5.0f}  [{q.qtype:<7}] {q.slot}{extra}?  answer: {q.answer!r}  "
              f"(weight {q.weight:.2f})")


if __name__ == "__main__":
    main()
