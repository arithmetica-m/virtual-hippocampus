"""
Run the experiment-validity checks over the runs this project actually counted.

Each experiment gets a manifest saying what it was supposed to be; ame/validity.py compares that
with what the records show. The manifests here are reconstructed after the fact, which is itself a
limitation and is stated in the report: a manifest written before the run is a pre-registration,
one written afterwards can only catch what the author did not already know to look for. For any
future experiment the manifest should be committed with the rules, before the first counted
simulation.

    python scripts/validity_report.py
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from ame.validity import check                                         # noqa: E402

LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)
SITES = ("dg", "ca3")


def inhibition_conditions():
    """What scripts/brain_inhibition.py calls conditions(): the healthy pair, plus every site,
    level and learning state weakened in both phases."""
    C = [("normal", 0.0, True), ("normal", 0.0, False)]
    for s in SITES:
        for x in LEVELS:
            C += [(s, x, True), (s, x, False)]
    return C


def arch_manifest(name, commit="258dc50"):
    seeds = list(range(241, 253))
    C = [c for c in inhibition_conditions() if c[0] in ("normal", "ca3")]
    return dict(
        experiment=f"architecture / {name}",
        records=[f"results/architecture_progress_{name}.jsonl"],
        commit=commit,
        seeds=seeds,
        conditions=[(s, *c, name) for c in C for s in seeds],
        key_suffix=[name],                       # these records carry the design name in the task
        measurements=["own", "pair_margin", "right_d", "right_s", "ca3_hz", "learn_ca3_hz"],
        controls=dict(
            stored=dict(on=("*", "normal", 0.0, True), off=("*", "normal", 0.0, False), field="own"),
            learning_off_leak=dict(family="ca3", levels=list(LEVELS), field="own",
                                   test="same", min_effect=0.02, max_share=0.5),
        ),
        families={"ca3": dict(levels=list(LEVELS), claimed=True, min_effect=0.05)},
        thresholds=[],
        protocol=dict(rest_ms=15000.0, slowest_tau_ms=1500.0, max_residual=1e-6),
        silent=dict(field="ca3_hz", max_share=0.2),
        pathological=dict(field="ca3_hz", max_ratio=10.0),
        min_circuits=12,
    )


def inhibition_manifest():
    seeds = list(range(141, 153))
    return dict(
        experiment="original inhibition run (141-152)",
        records=["results/inhibition_progress.jsonl"],
        commit="0bb3b6c",
        seeds=seeds,
        conditions=[(s, *c) for c in inhibition_conditions() for s in seeds],
        measurements=["own", "pair_margin", "right_d", "right_s", "ca3_hz", "learn_ca3_hz"],
        controls=dict(
            stored=dict(on=("*", "normal", 0.0, True), off=("*", "normal", 0.0, False), field="own"),
            learning_off_leak=dict(family="dg", levels=list(LEVELS), field="pair_margin",
                                   test="same", min_effect=0.02, max_share=0.5),
        ),
        families={"ca3": dict(levels=list(LEVELS), claimed=True, min_effect=0.05),
                  "dg": dict(levels=list(LEVELS), claimed=True, min_effect=0.05)},
        protocol=dict(rest_ms=15000.0, slowest_tau_ms=1500.0, max_residual=1e-6),
        silent=dict(field="ca3_hz", max_share=0.2),
        pathological=dict(field="ca3_hz", max_ratio=10.0),
        min_circuits=12,
    )


def similarity_manifest(check=False):
    """Written before the counted run, not reconstructed after it - the first here to be so.

    Its records are shaped differently from the inhibition runs: one simulation holds many recalls
    in `rows` rather than a `tests` dictionary, so the measurement and activity checks that read
    per-test fields do not apply and are left out rather than faked. What it does check is what
    this design can actually get wrong: a missing arm, a mixed commit, an unmatched circuit set,
    and a control that never stored anything.
    """
    import scripts.interference_similarity as IS
    seeds = list(IS.CHECK_SEEDS) if check else IS.SEEDS
    name = "interference_similarity_check" if check else "interference_similarity"
    return dict(
        experiment=f"similarity displacement{' (protocol check)' if check else ''}",
        records=[f"results/{name}_progress.jsonl"],
        seeds=seeds,
        conditions=[(s, a, on) for a in IS.ARMS for on in (True, False) for s in seeds],
        measurements=[],
        code_group=(0, 1),                         # the arm is meant to change what is stored
        min_circuits=len(seeds),
        protocol=dict(rest_ms=IS.REST_MS, slowest_tau_ms=1500.0),
    )


MANIFESTS = [inhibition_manifest()] + [arch_manifest(n) for n in ("frozen", "mossy", "recur")]


def main():
    L = ["# Was each experiment able to answer its question?", "",
         "Every counted inhibition run checked against a manifest of what it was supposed to be. "
         "The checks are in `ame/validity.py`; what each one caught historically is in "
         "[validity_regression.md](validity_regression.md).", "",
         "**PASS**, **WARN** and **FAIL** mean different things and are not collapsed. A WARN is "
         "unusual but possibly legitimate - a model of memory damage is supposed to produce "
         "strange numbers, and promoting every oddity to a failure would make the checker useless. "
         "A FAIL means the condition cannot support the comparison asked of it.", "",
         "Three things this report does not run together. An experiment **passing its structural "
         "checks** means only that it ran the way it said it would. Being **able to answer its "
         "question** needs more: a design that could in principle separate the answers. And a "
         "**conclusion being supported** needs more again: the answer coming out one way rather "
         "than the other. The similarity-displacement run below passes every check here and its "
         "conclusion is still unsupported, because the result was null. Nothing on this page is "
         "evidence for a finding.", "",
         "One limitation, stated plainly: these manifests were written **after** the runs. A "
         "manifest written beforehand is a pre-registration and can catch what the author did not "
         "think to look for; one written afterwards can only catch what they did. Future "
         "experiments commit the manifest with the rules, before the first counted simulation.", ""]
    worst = 0
    mans = list(MANIFESTS)
    for is_check in (True, False):
        man = similarity_manifest(is_check)
        if os.path.exists(os.path.join(ROOT, man["records"][0])):
            mans.append(man)
    for man in mans:
        rep = check(man, ROOT)
        L += [f"## {man['experiment']}", ""] + rep.table() + [""]
        L += [f"{rep.count('PASS')} passed, {rep.count('WARN')} warned, "
              f"{rep.count('FAIL')} failed.", ""]
        worst = max(worst, rep.count("FAIL"))
        print(f"{man['experiment']:35s} PASS {rep.count('PASS'):2d}  WARN {rep.count('WARN')}  "
              f"FAIL {rep.count('FAIL')}")
    with open(os.path.join(ROOT, "results", "validity_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("\nwrote results/validity_report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
