"""Grade memory systems on the same simulated lives and print the score table.

    python scripts/run_benchmark.py            # 50 lives
    python scripts/run_benchmark.py 200        # more lives = tighter confidence intervals
    python scripts/run_benchmark.py 50 40      # with a memory budget of 40 items
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from ame.evaluate import evaluate, table  # noqa: E402
from ame.systems.reference import Amnesic, FirstImpression  # noqa: E402
from ame.world import generate_lives  # noqa: E402

SYSTEMS = [Amnesic(), FirstImpression()]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else None
    lives = generate_lives(n, seed=1000)     # the fixed "test set" of lives
    t = time.time()
    results = evaluate(SYSTEMS, lives, budget)
    print(f"{n} lives, {sum(len(l.queries) for l in lives)} questions, "
          f"budget {budget or 'unlimited'}, {time.time() - t:.1f}s\n")
    print(table(results))


if __name__ == "__main__":
    main()
