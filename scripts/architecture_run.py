"""
Phase 2 of the architecture test (pre-registered in the spec change log, 2026-12-26): does the
project's strongest finding survive a deliberately different wiring design?

The finding under test, and nothing else: weakening CA3 inhibition damages memories while they
are being stored, not while they are being recalled.

This runs the existing inhibition experiment unchanged, on fresh circuits, once per architecture.
It deliberately reuses scripts/brain_inhibition.py rather than reimplementing it, because a second
implementation would confound the architecture with the code that measures it.

  - architectures: the frozen design plus every variant matched in phase 1, each already frozen
  - circuits 241-252, never the circuits any variant was tuned on
  - CA3 only, five levels, weakened while storing or while recalling, learning-off arm throughout
  - verdict fixed in advance: the finding reproduces in a design if, at 3 of the 5 levels, the
    storing-only effect is negative beyond 2 SE and the recall-only effect is not
  - no pooling across architectures, and nothing is re-tuned after a counted result

Architectures run one at a time and in order, so stopping early still leaves a complete answer for
every design already finished. Resumable: each simulation is saved as it lands and skipped on
restart. Stopping loses only the simulations in flight.

    python scripts/architecture_run.py            all architectures, in order
    python scripts/architecture_run.py mossy      just one
"""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

SEEDS = list(range(241, 253))
SITE = "ca3"
NEED = 3                 # of the five levels, as in the original run
CODE = ["ame/brain", "scripts/brain_inhibition.py", "scripts/architecture_run.py",
        "results/frozen_setting.json", "results/architecture_tuned.json"]


def load_experiment():
    """The counted experiment itself, imported rather than copied."""
    spec = importlib.util.spec_from_file_location(
        "brain_inhibition", os.path.join(ROOT, "scripts", "brain_inhibition.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules["brain_inhibition"] = m          # pool workers re-import it by this name
    spec.loader.exec_module(m)
    return m


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def assess(bi, R, arch):
    """The pre-registered rule, using the original experiment's own formulas and nothing new.

    Storing-only and recall-only are not two different tasks: a copy weakened while storing is
    tested at normal recall ("none"), while the recall-only effect is read from the *normal*
    copies tested with CA3 weakened ("ca3@x"). Both have the learning-off copy subtracted and
    then the baseline gain from learning, g0, removed, exactly as in results/inhibition.md.
    """
    def v(c, f, test="none"):
        return np.array([R[(s, *c, arch)][f] if f in R[(s, *c, arch)]
                         else R[(s, *c, arch)]["tests"][test][f] for s in SEEDS])

    N, N0 = bi.NORMAL_ON, bi.NORMAL_OFF
    g0 = v(N, "own") - v(N0, "own")
    rows, store_hits, recall_clear = [], 0, 0
    for x in bi.LEVELS:
        on, of, t = (SITE, x, True), (SITE, x, False), f"{SITE}@{x}"
        learn = bi.stat((v(on, "own") - v(of, "own")) - g0)
        recall = bi.stat((v(N, "own", t) - v(N0, "own", t)) - g0)
        ratio = float(np.mean([R[(s, *on, arch)]["tests"]["none"]["ca3_hz"] for s in SEEDS])
                      / np.mean([R[(s, *N, arch)]["tests"]["none"]["ca3_hz"] for s in SEEDS]))
        rows.append(dict(level=x, learn=learn, recall=recall, flag=bi.flag(ratio), ratio=ratio))
        if bi.sign(learn) < 0:
            store_hits += 1
        if bi.sign(recall) >= 0:
            recall_clear += 1
    return rows, store_hits, recall_clear


def main():
    if git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the model, the scripts and the tuned settings before the counted run.")
    commit = git("rev-parse", "--short", "HEAD")
    tuned_path = os.path.join(RESULTS, "architecture_tuned.json")
    if not os.path.exists(tuned_path):
        sys.exit("Run scripts/architecture_tune.py first.")
    with open(tuned_path, encoding="utf-8") as f:
        tuned = json.load(f)
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or list(tuned["arch"])
    bad = [n for n in names if n not in tuned["arch"]]
    if bad:
        sys.exit(f"not matched in phase 1: {bad}")
    # the frozen design first, as the concurrent control on these same fresh circuits
    names.sort(key=lambda n: (n != "frozen", n))

    bi = load_experiment()
    C = [c for c in bi.conditions() if c[0] in ("normal", SITE)]
    print(f"{len(names)} architectures x {len(SEEDS)} circuits x {len(C)} conditions = "
          f"{len(names) * len(SEEDS) * len(C)} simulations, one architecture at a time\n", flush=True)

    all_R, done_names = {}, []
    for n in names:
        print(f"--- {n}: {tuned['arch'][n]['why']}", flush=True)
        tasks = [(s, *c, n) for c in C for s in SEEDS]
        R = bi.simulate(tasks, os.path.join(RESULTS, f"architecture_progress_{n}.jsonl"), commit)
        all_R.update(R)
        done_names.append(n)
        write_report(bi, all_R, done_names, tuned, commit)
        print(f"--- {n} done; results/architecture.md updated\n", flush=True)


def write_report(bi, R, names, tuned, commit):
    L = ["# Does the CA3 storing result depend on this one wiring design?", "",
         f"Circuits {SEEDS[0]}-{SEEDS[-1]}, none of them used to tune anything. Commit `{commit}`. "
         "The experiment, the memories, the cues and the scoring are the same code as the original "
         "run; only the wiring differs. Each variant was brought to a matched healthy baseline "
         "first (results/architecture_tune.md) and frozen before this run.", "",
         "The rule, fixed before any of this: the finding reproduces in a design if, at "
         f"{NEED} of the 5 levels, weakening CA3 inhibition **while memories are stored** damages "
         "them beyond 2 SE, and weakening it **while they are recalled** does not. Every effect "
         "below already has its learning-off copy subtracted, which is the correction that "
         "withdrew an earlier result in this project.", ""]
    for n in names:
        rows, store_ok, recall_ok = assess(bi, R, n)
        passed = store_ok >= NEED and recall_ok >= NEED
        L += [f"## {n} - {tuned['arch'][n]['why']}", "",
              f"Matched at x{tuned['arch'][n]['multiplier']:g}: healthy completeness "
              f"{tuned['arch'][n]['own']:.3f}, pair margin {tuned['arch'][n]['pair_margin']:.3f}.",
              "", "| inhibition lost | weakened while storing | weakened while recalling | "
              "CA3 rate vs healthy |", "|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['level']:.0%} | {r['learn'][0]:+.3f} ± {2 * r['learn'][1]:.3f} | "
                     f"{r['recall'][0]:+.3f} ± {2 * r['recall'][1]:.3f} | "
                     f"{r['ratio']:.2f}x{r['flag']} |")
        L += ["", f"Storing damaged beyond 2 SE at **{store_ok} of 5** levels; recall not damaged "
                  f"at **{recall_ok} of 5**. **{'Reproduces' if passed else 'Does not reproduce'}** "
                  f"under the pre-registered rule.", ""]
    if len(names) > 1:
        L += ["## What this means", "",
              "A finding that holds in every design is a property of the mechanism and may be "
              "described as one. A finding that fails in any design is a property of this circuit "
              "as much as of the mechanism, and every claim resting on it is restated as holding "
              "in one wiring scheme. Which assumption made the difference is then the result worth "
              "reporting, not a disappointment.", ""]
    with open(os.path.join(RESULTS, "architecture.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    main()
