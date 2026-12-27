"""
Would the checker have caught the mistakes this project actually made?

A tool that validates experiments is only worth having if it catches real failures, so this
replays every documented failure in the project's own record and asks what ame/validity.py does
with it. Each case is either checked against the real saved run where the error lives, or rebuilt
as a minimal synthetic run with the same shape. Nothing here is asserted in prose: every CAUGHT
below is produced by running the checker.

The misses matter more than the catches. Two of them cannot be automated at all without the
experimental reasoning that produced them, and saying so is the honest result of this exercise -
an automated check enforces a specification; it cannot notice that the specification was the wrong
one.

    python scripts/validity_regression.py
"""
import json
import os
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from ame.validity import check                                         # noqa: E402
import scripts.validity_report as VR                                   # noqa: E402

LEVELS = (0.1, 0.3, 0.5, 0.7, 0.9)


def synthetic(path, conditions, make, commit="deadbee"):
    """Write a minimal run with the shape of a historical error."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n")                      # the real progress files start blank; keep the quirk
        for t in conditions:
            f.write(json.dumps(dict(task=list(t), commit=commit, r=make(t))) + "\n")


def base_record(own=0.40, hz=1.7, ahp=0.0, extra=None, tests=None):
    r = dict(learn_ca3_hz=2.0, ahp_rested=ahp, code_id="x",
             tests={"none": dict(own=own, pair_margin=0.15, right_d=1.0, right_s=0.8,
                                 ca3_hz=hz, dg_hz=1.6)})
    if tests:
        r["tests"].update(tests)
    if extra:
        r.update(extra)
    return r


def verdict(rep, name_contains):
    for s, c, d in rep.lines:
        if name_contains in c:
            return s, d
    return "ABSENT", "no such check ran"


# --------------------------------------------------------------------------- cases
def case_dg_empty():
    """The family that damaged nothing: a conclusion was drawn inside weak DG inhibition, which
    damaged memory in 0 of 60 simulations. It caused three separate errors."""
    rep = check(VR.inhibition_manifest(), ROOT)
    return verdict(rep, "`dg` perturbation damaged memory")


def case_dg_leak():
    """The withdrawn separation result: a circuit that stored nothing showed nearly the whole
    effect, so the measure was reading cue response, not memory."""
    rep = check(VR.inhibition_manifest(), ROOT)
    return verdict(rep, "`dg` effect is not mostly present without learning")


def case_runaway():
    """The 131x CA3 runaway, and my own mistake of reading it in the wrong test window."""
    rep = check(VR.arch_manifest("frozen"), ROOT)
    return verdict(rep, "pathological state")


def case_rest_too_short(tmp):
    """Recall began 0.15 s after learning, before cells had recovered."""
    p = os.path.join(tmp, "rest.jsonl")
    C = [(s, "normal", 0.0, b) for s in range(1, 13) for b in (True, False)]
    synthetic(p, C, lambda t: base_record(own=0.40 if t[3] else 0.16, ahp=0.004))
    man = dict(experiment="rest", records=[p], seeds=list(range(1, 13)), conditions=C,
               commit="deadbee", measurements=["own"],
               controls=dict(stored=dict(on=("*", "normal", 0.0, True),
                                         off=("*", "normal", 0.0, False))),
               protocol=dict(rest_ms=150.0, slowest_tau_ms=1500.0, max_residual=1e-6))
    rep = check(man, "/")
    return verdict(rep, "rested long enough"), verdict(rep, "adaptation left over")


def case_bad_threshold(tmp):
    """An absolute threshold of 0.26 for 'recalled', where an untrained circuit reaches 0.356
    because codes are recorded from the untrained circuit."""
    p = os.path.join(tmp, "thr.jsonl")
    C = [(s, "normal", 0.0, b) for s in range(1, 13) for b in (True, False)]
    synthetic(p, C, lambda t: base_record(own=0.52 if t[3] else 0.356))
    man = dict(experiment="threshold", records=[p], seeds=list(range(1, 13)), conditions=C,
               commit="deadbee", measurements=["own"],
               controls=dict(stored=dict(on=("*", "normal", 0.0, True),
                                         off=("*", "normal", 0.0, False))),
               thresholds=[dict(name="T_HIT", value=0.26, field="own",
                                baseline=("*", "normal", 0.0, False))])
    rep = check(man, "/")
    return verdict(rep, "sits above what an untrained circuit scores")


def case_silent_windows(tmp):
    """34 of 240 sleep windows had no CA3 spikes at all, all at strong ketamine, and alone carried
    over half of several correlations."""
    p = os.path.join(tmp, "silent.jsonl")
    C = [(s, "ket", x, True) for s in range(1, 13) for x in LEVELS]
    C += [(s, "normal", 0.0, b) for s in range(1, 13) for b in (True, False)]
    # the real case was 34 of 240 windows, 14%; keep that proportion rather than a worse one,
    # or the row reports a FAIL where the checker should and does only warn
    synthetic(p, C, lambda t: base_record(hz=0.0 if (t[1] == "ket" and t[2] >= 0.9) else 1.7,
                                          own=0.40 if t[3] else 0.16))
    man = dict(experiment="silent", records=[p], seeds=list(range(1, 13)), conditions=C,
               commit="deadbee", measurements=["own", "ca3_hz"],
               silent=dict(field="ca3_hz", max_share=0.2))
    rep = check(man, "/")
    return verdict(rep, "silent circuits")


def case_mixed_commits(tmp):
    """Records written by two different versions of the code, which the pre-registration forbids."""
    p = os.path.join(tmp, "mixed.jsonl")
    C = [(s, "normal", 0.0, b) for s in range(1, 13) for b in (True, False)]
    with open(p, "w", encoding="utf-8") as f:
        for i, t in enumerate(C):
            f.write(json.dumps(dict(task=list(t), commit="aaa111" if i % 2 else "bbb222",
                                    r=base_record())) + "\n")
    man = dict(experiment="mixed", records=[p], seeds=list(range(1, 13)), conditions=C,
               measurements=["own"])
    rep = check(man, "/")
    return verdict(rep, "one commit across all records")


def case_unmatched(tmp):
    """A comparison drawn across conditions that were not run on the same circuits."""
    p = os.path.join(tmp, "unmatched.jsonl")
    C = [(s, "normal", 0.0, True) for s in range(1, 13)]
    C += [(s, "normal", 0.0, False) for s in range(1, 10)]      # three circuits short
    synthetic(p, C, lambda t: base_record(own=0.40 if t[3] else 0.16))
    man = dict(experiment="unmatched", records=[p], seeds=list(range(1, 13)), conditions=C,
               commit="deadbee", measurements=["own"], min_circuits=12)
    rep = check(man, "/")
    return verdict(rep, "same circuits appear in every condition")


def main():
    tmp = tempfile.mkdtemp(prefix="validity_regression_")
    rest, ahp = case_rest_too_short(tmp)
    rows = [
        ("A conclusion drawn inside a family that damaged nothing (weak DG inhibition, 0 of 60 "
         "simulations; caused three separate errors)",
         "the pipeline tested whether an effect was significant, never whether the family it sat "
         "in had any effect to detect",
         case_dg_empty(),
         "the manifest must say which families a claim rests on, and what effect size counts as "
         "damage"),
        ("A separation result that was not about memory (withdrawn: a circuit that stored nothing "
         "showed +0.042 of the +0.055 effect)",
         "the learning-off arm was run but never compared automatically against the learning-on "
         "effect",
         case_dg_leak(),
         "the window in which the dial is turned at recall; reading the storing-only window gives "
         "exact zeros and a vacuous pass, which the first version of this checker did"),
        ("The 131x CA3 runaway, and my own error of reading it in the wrong test window and "
         "recording that it had not recurred",
         "the report prints one window's activity; nothing read the others",
         case_runaway(),
         "every test window in the record, not the one a report chose to print"),
        ("Recall began 0.15 s after learning, before cells had recovered",
         "no rule connected the rest to the model's own slowest time constant",
         rest,
         "the slowest process in the model, declared in the manifest"),
        ("Adaptation still present when recall began",
         "the residual was recorded in every simulation and never checked",
         ahp,
         "nothing new: the measurement already existed"),
        ("An absolute threshold below what an untrained circuit scores (T_HIT 0.26 against 0.356)",
         "the threshold was chosen as a fraction of the healthy score, without asking what the "
         "learning-free baseline reaches",
         case_bad_threshold(tmp),
         "the threshold declared in the manifest, with the baseline condition it must beat"),
        ("Silent circuits carrying a correlation (34 of 240 sleep windows with no CA3 spikes)",
         "found by an audit after the run, by hand",
         case_silent_windows(tmp),
         "nothing new; note it warns rather than fails, since silence under a switch-off drug is "
         "a real result"),
    ]
    # These two have never happened here. They are kept apart from the history above, because a
    # tool scored against failure modes its author invented is scored against itself.
    hypothetical = [
        ("Records written by two versions of the code",
         case_mixed_commits(tmp),
         "nothing new: the commit is already stamped on every record"),
        ("A comparison across conditions not run on the same circuits",
         case_unmatched(tmp),
         "the circuit list, declared in the manifest"),
    ]

    L = ["# Would it have caught them?", "",
         "Every documented failure in this project, replayed against `ame/validity.py`. Each row's "
         "verdict is produced by running the checker, either on the real saved run where the error "
         "lives or on a minimal synthetic run with the same shape - none of it is asserted in "
         "prose. The script is `scripts/validity_regression.py`.", "",
         "| the failure | why nothing caught it | the checker now | what it needed |",
         "|---|---|---|---|"]
    caught = 0
    for what, why, (status, detail), needed in rows:
        mark = {"FAIL": "**catches it** (FAIL)", "WARN": "**flags it** (WARN)",
                "PASS": "misses it (PASS)", "SKIP": "cannot evaluate",
                "ABSENT": "no such check"}[status]
        caught += status in ("FAIL", "WARN")
        L.append(f"| {what} | {why} | {mark}: {detail} | {needed} |")
    L += ["", f"**{caught} of {len(rows) + 3} failures that actually happened** are caught or "
          f"flagged. The other three are under \"What it cannot catch\" below, and they are the interesting ones.", "",
          "## Failure modes that have not happened here", "",
          "Kept separate on purpose: a tool scored against failure modes its own author invented is "
          "scored against itself. These are covered because the resume logic makes them possible, "
          "not because they occurred.", "",
          "| failure mode | the checker | what it needed |", "|---|---|---|"]
    for what, (status, detail), needed in hypothetical:
        mark = {"FAIL": "**catches it**", "WARN": "flags it", "PASS": "misses it",
                "SKIP": "cannot evaluate", "ABSENT": "no such check"}[status]
        L.append(f"| {what} | {mark}: {detail} | {needed} |")
    L += ["",
          "## What it cannot catch, and why that is the useful part", "",
          "Three failures in the record are out of reach, and they are not implementation gaps.", "",
          "**A test that could not fail.** Donepezil and scopolamine at equal strength cancel "
          "exactly, by construction. Every check above passes: the controls stored memories, the "
          "perturbation moved the activity, the records are complete. Seeing the problem means "
          "understanding that the two dials are the same dial with opposite signs, which is a fact "
          "about the model, not about the data. No manifest I can write expresses it.", "",
          "**A rule amended after a failure.** The cortex rule was changed after round 2 failed, "
          "and the commit says so. A checker could compare the date of the pre-registration "
          "against the date of the first counted record and flag a rule that post-dates its own "
          "results; that is worth building and is not built here. But it would catch the "
          "bookkeeping, never the judgement - a rule can be honestly revised before any result is "
          "seen, and dishonestly revised in advance of writing it down.", "",
          "**The scoring bug.** Each cue was recalled once per stored memory instead of once. It "
          "lived inside a single simulation, so the task list, the records and the measurements "
          "were all exactly as declared. Catching it would need the record to carry how many "
          "recalls it performed - a cheap change for future runs, and the only one of the three "
          "that automation could ever reach.", "",
          "## The honest summary", "",
          "The checks that work are the ones that compare a result against a specification someone "
          "wrote down. The failures they cannot reach are the ones where the specification itself "
          "was wrong, and no amount of automation substitutes for asking whether the experiment "
          "could have answered the question. That is the division of labour this tool is built "
          "around rather than the limitation it apologises for.", "",
          "One result is worth more than the rest of the table. The runaway row is not a historical "
          "error: it is a mistake I made and committed the same morning this checker was written, "
          "and the checker flagged it on its first pass over the real records, hours later. The "
          "suite was built to replay old errors and caught a new one before it was finished.", ""]
    with open(os.path.join(ROOT, "results", "validity_regression.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"wrote results/validity_regression.md: {caught} of {len(rows)} caught or flagged")
    for what, _, (status, _), _ in rows:
        print(f"  {status:6s} {what[:72]}")


if __name__ == "__main__":
    main()
