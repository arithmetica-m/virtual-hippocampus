"""
Two deliberately flawed experiments, side by side: one the checker catches, one it cannot.

results/validity_regression.md replays this project's real failures. This is narrower and makes the
boundary concrete, because the boundary is the part worth understanding. Both experiments below are
synthetic and built to be worthless. One is worthless in a way a specification can express. The
other is worthless in a way no specification I can write expresses, and every check passes.

    python scripts/validity_demo.py
"""
import json
import os
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from ame.validity import check                                         # noqa: E402

SEEDS = list(range(1, 13))
LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)


def write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n")
        for task, r in rows:
            f.write(json.dumps(dict(task=list(task), commit="demo001", r=r)) + "\n")


def rec(own, hz=1.7):
    return dict(ahp_rested=0.0, code_id="c", learn_ca3_hz=2.0,
                tests={"none": dict(own=own, pair_margin=0.15, right_d=1.0, right_s=0.8,
                                    ca3_hz=hz, dg_hz=1.6),
                       "same": dict(own=own, pair_margin=0.15, right_d=1.0, right_s=0.8,
                                    ca3_hz=hz, dg_hz=1.6)})


def caught(tmp):
    """The control never stored anything. Everything else about the run is immaculate."""
    p = os.path.join(tmp, "caught.jsonl")
    C = [(s, "normal", 0.0, b) for s in SEEDS for b in (True, False)]
    C += [(s, "drug", x, b) for s in SEEDS for x in LEVELS for b in (True, False)]
    rows = []
    for t in C:
        # a circuit that learned nothing scores the same with learning on or off
        rows.append((t, rec(0.16 - 0.10 * t[2])))
    write(p, rows)
    man = dict(experiment="flawed: the control stored nothing", records=[p], seeds=SEEDS,
               conditions=C, commit="demo001", measurements=["own", "ca3_hz"],
               controls=dict(stored=dict(on=("*", "normal", 0.0, True),
                                         off=("*", "normal", 0.0, False), field="own")),
               families={"drug": dict(levels=list(LEVELS), claimed=True, min_effect=0.05)},
               protocol=dict(rest_ms=15000.0, slowest_tau_ms=1500.0, max_residual=1e-6),
               silent=dict(field="ca3_hz", max_share=0.2), min_circuits=12)
    return man, check(man, "/")


def missed(tmp):
    """Two dials that cancel by construction, which is the hypothesis being 'tested'.

    This is the shape of a real failure in this project: donepezil and scopolamine at equal
    strength cancel exactly, because in the model they are the same parameter with opposite signs.
    The experiment reports no difference and calls it evidence of cancellation. It could never have
    reported anything else. Every record is complete, the healthy control stores memories, the
    activity is sane, the circuits are matched - and the manifest cannot say "these two
    manipulations are not independent", because that is a fact about the model, not about the data.
    """
    p = os.path.join(tmp, "missed.jsonl")
    C = [(s, "normal", 0.0, b) for s in SEEDS for b in (True, False)]
    C += [(s, "combo", x, b) for s in SEEDS for x in LEVELS for b in (True, False)]
    rows = []
    for t in C:
        learned = t[3]
        # The combo arm is identical to healthy by construction, at every strength. Activity does
        # vary, as it did in the real case - holding it constant would hand the checker a different
        # flaw to find and make this a weaker demonstration than it should be.
        hz = 1.7 + 0.25 * t[2] + 0.03 * (t[0] % 5)
        rows.append((t, rec(0.40 if learned else 0.16, hz=hz)))
    write(p, rows)
    man = dict(experiment="flawed: a test that cannot fail", records=[p], seeds=SEEDS,
               conditions=C, commit="demo001", measurements=["own", "ca3_hz"],
               controls=dict(stored=dict(on=("*", "normal", 0.0, True),
                                         off=("*", "normal", 0.0, False), field="own")),
               # no damage family is declared, because the hypothesis *is* that nothing changes:
               # declaring one would be declaring the opposite experiment
               protocol=dict(rest_ms=15000.0, slowest_tau_ms=1500.0, max_residual=1e-6),
               silent=dict(field="ca3_hz", max_share=0.2), min_circuits=12)
    return man, check(man, "/")


def main():
    tmp = tempfile.mkdtemp(prefix="validity_demo_")
    L = ["# Two worthless experiments, one of which passes every check", "",
         "Both runs below are synthetic and built to be incapable of answering their question. "
         "They differ in whether that incapacity is expressible as a specification. This is the "
         "boundary of what `ame/validity.py` can do, demonstrated rather than described.", ""]
    for title, (man, rep) in (("Caught", caught(tmp)), ("Missed", missed(tmp))):
        L += [f"## {title}: {man['experiment'].split(': ', 1)[1]}", ""] + rep.table() + \
             ["", f"{rep.count('PASS')} passed, {rep.count('WARN')} warned, "
                  f"{rep.count('FAIL')} failed.", ""]
    L += ["## Why the second one gets through", "",
          "The second experiment applies two manipulations that cancel exactly, because in the "
          "model they are the same parameter with opposite signs. It reports no difference and "
          "calls that evidence of cancellation, when no other result was reachable. This is not "
          "hypothetical: donepezil and scopolamine at matched strength did exactly this here, and "
          "it is in the record as a design flaw rather than a result.", "",
          "Every check passes, and each one passes honestly. The healthy control did store "
          "memories. The records are complete and carry one code version. The circuits are "
          "matched, the activity is sane, the rest was long enough. No damage family is declared, "
          "because the hypothesis is that nothing changes - declaring one would describe a "
          "different experiment. Seeing the problem requires knowing that the two dials are not "
          "independent, which is a fact about the model rather than about the data, and nothing a "
          "manifest can state.", "",
          "The useful conclusion is narrow and worth being exact about. A validity checker can "
          "enforce that an experiment followed the rules it declared. It cannot determine that "
          "the rules were good ones, and a project that treats a clean validity report as "
          "evidence of a sound experiment has made a new version of the old mistake.", ""]
    with open(os.path.join(ROOT, "results", "validity_demo.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("wrote results/validity_demo.md")
    for title, (man, rep) in (("caught", caught(tmp)), ("missed", missed(tmp))):
        print(f"  {title:7s} PASS {rep.count('PASS'):2d}  WARN {rep.count('WARN')}  "
              f"FAIL {rep.count('FAIL')}")


if __name__ == "__main__":
    main()
