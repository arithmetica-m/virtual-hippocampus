"""
Was this experiment worth drawing a conclusion from?

A simulation can run perfectly and still be unable to answer the question it was built for. Every
error this project has had to withdraw a finding over was of that kind: the code did what it was
told, and what it was told could not have tested the claim. This module checks the second thing.

It takes two inputs and compares them:

  manifest   what the experiment was supposed to be - conditions, controls, measurements, the
             protocol, how many circuits a comparison needs, any absolute threshold it relies on
  records    what actually happened, as the run saved it

and reports PASS, WARN or FAIL per check. The three are kept apart on purpose. A WARN is a result
that is unusual and may be perfectly legitimate; promoting warnings to failures would make the
checker useless, because a model of memory damage is *supposed* to produce strange numbers. Only a
condition that cannot support the comparison asked of it is a FAIL.

What it deliberately does not do: decide whether a comparison is scientifically meaningful. It can
see that a perturbation family damaged nothing; it cannot know that a conclusion was resting on
that family. That link has to be declared in the manifest, which is the honest division of labour -
the checker enforces a specification, it does not invent one.
"""
from __future__ import annotations

import json
import math
import os
from collections import Counter

LEVELS_KEY = "levels"


class Report:
    """PASS / WARN / FAIL lines, kept separate and never silently promoted."""

    def __init__(self, name: str):
        self.name = name
        self.lines: list[tuple[str, str, str]] = []

    def add(self, status: str, check: str, detail: str):
        """SKIP is not a soft FAIL. A check that could not be evaluated - because the records it
        needed are absent - says nothing about the experiment, and reporting that as a scientific
        failure is the one way a checker can be worse than no checker. This happened on the first
        run of this module: a key mismatch made every lookup miss, and the family check announced
        that the perturbation damaged nothing."""
        assert status in ("PASS", "WARN", "FAIL", "SKIP")
        self.lines.append((status, check, detail))

    def count(self, status: str) -> int:
        return sum(1 for s, _, _ in self.lines if s == status)

    @property
    def failed(self) -> bool:
        return self.count("FAIL") > 0

    def table(self) -> list[str]:
        out = ["| check | result | detail |", "|---|---|---|"]
        order = {"FAIL": 0, "WARN": 1, "SKIP": 2, "PASS": 3}
        for s, c, d in sorted(self.lines, key=lambda L: order[L[0]]):
            mark = {"FAIL": "**FAIL**", "WARN": "WARN", "SKIP": "not evaluated",
                    "PASS": "PASS"}[s]
            out.append(f"| {c} | {mark} | {d} |")
        return out


def mean_se(xs):
    xs = [float(x) for x in xs]
    n = len(xs)
    m = sum(xs) / n
    if n < 2:
        return m, float("inf")
    var = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(var / n)


def load_records(paths, root="."):
    """Every saved simulation, keyed by its task. Blank lines are skipped: the progress files
    start with one, which cost an afternoon once."""
    recs = {}
    dupes = []
    for p in paths:
        full = os.path.join(root, p)
        if not os.path.exists(full):
            raise FileNotFoundError(full)
        for ln in open(full, encoding="utf-8"):
            ln = ln.strip()
            if not ln:
                continue
            d = json.loads(ln)
            key = tuple(d["task"])
            if key in recs:
                dupes.append(key)
            recs[key] = d
    return recs, dupes


def get(rec, field, test=None):
    r = rec["r"]
    if test is None:
        return r[field] if field in r else r["tests"]["none"][field]
    return r["tests"][test][field]


def check(manifest: dict, root=".") -> Report:
    m = manifest
    rep = Report(m["experiment"])
    recs, dupes = load_records(m["records"], root)
    seeds = list(m["seeds"])
    sfx = tuple(m.get("key_suffix", ()))          # extra task elements, e.g. the architecture name

    def key(seed, cond):
        return (seed, *tuple(cond), *sfx)

    def have(conds):
        return all(key(s, c) in recs for s in seeds for c in conds)

    # ---------------------------------------------------------------- integrity
    expected = [tuple(t) for t in m["conditions"]]
    missing = [t for t in expected if t not in recs]
    rep.add("FAIL" if missing else "PASS", "every declared condition was run",
            f"{len(missing)} of {len(expected)} missing" if missing
            else f"all {len(expected)} present")
    rep.add("FAIL" if dupes else "PASS", "no condition run twice",
            f"{len(dupes)} duplicated" if dupes else "no duplicates")
    extra = [t for t in recs if t not in expected]
    rep.add("WARN" if extra else "PASS", "nothing ran that was not declared",
            f"{len(extra)} undeclared records, which may be a leftover resume file"
            if extra else "records match the manifest exactly")

    commits = Counter(d["commit"] for d in recs.values())
    rep.add("FAIL" if len(commits) > 1 else "PASS", "one commit across all records",
            f"{len(commits)} commits: {dict(commits)}" if len(commits) > 1
            else f"all at {next(iter(commits))}")
    if m.get("commit"):
        ok = set(commits) == {m["commit"]}
        rep.add("PASS" if ok else "FAIL", "records carry the commit the manifest declares",
                f"declared {m['commit']}, found {list(commits)}")

    # Which parts of a task identify one stimulus set. Usually the circuit alone: the same seed
    # must build the same memories in every condition. An experiment whose arms deliberately
    # differ in what is stored says so with code_group, and the identity is then required within
    # each arm rather than across them - narrowing the scope to what the design actually fixes,
    # not relaxing it. Comparing across arms there would flag a difference the design is about.
    grp = tuple(m.get("code_group", (0,)))
    ids = {}
    for t, d in recs.items():
        cid = d["r"].get("code_id")
        if cid is not None:
            ids.setdefault(tuple(t[i] for i in grp), set()).add(cid)
    bad = {s: v for s, v in ids.items() if len(v) > 1}
    if ids:
        what = ("each circuit was built identically everywhere it appears" if grp == (0,)
                else "each circuit built the same memories in every condition of its arm")
        rep.add("FAIL" if bad else "PASS", what,
                f"{len(bad)} differ: {list(bad)[:3]}" if bad
                else f"{len(ids)} circuit/arm pairs, one code each" if grp != (0,)
                else f"{len(ids)} circuits, one code each")

    # ------------------------------------------------------------- measurements
    for f in m.get("measurements", []):
        miss = [t for t in expected if t in recs and not _has(recs[t], f)]
        rep.add("FAIL" if miss else "PASS", f"`{f}` recorded everywhere",
                f"absent in {len(miss)} records" if miss else "present in every record")

    # ------------------------------------------------------------ control validity
    ctl = m.get("controls", {})
    if "stored" in ctl:
        on, off = tuple(ctl["stored"]["on"]), tuple(ctl["stored"]["off"])
        field = ctl["stored"].get("field", "own")
        if have([on[1:], off[1:]]):
            g = [get(recs[key(s, on[1:])], field) - get(recs[key(s, off[1:])], field)
                 for s in seeds]
            mu, se = mean_se(g)
            ok = mu > 2 * se
            rep.add("PASS" if ok else "FAIL", "the healthy control actually stored memories",
                    f"learning gain {mu:+.3f} ± {2 * se:.3f} on `{field}`"
                    + ("" if ok else " - does not clear 2 SE, so nothing here measures memory"))

    for fam, spec in m.get("families", {}).items():
        if not spec.get("claimed"):
            continue
        floor = spec.get("min_effect", 0.0)   # significance alone is not damage: a -0.015 wobble
        hits, best, seen = 0, (0.0, 0.0), 0   # cannot test a claim about damage either
        for x in spec[LEVELS_KEY]:
            on = (fam, x, True)
            off = (fam, x, False)
            if not have([on, off, ("normal", 0.0, True), ("normal", 0.0, False)]):
                continue
            seen += 1
            base = [get(recs[key(s, ("normal", 0.0, True))], "own")
                    - get(recs[key(s, ("normal", 0.0, False))], "own") for s in seeds]
            d = [(get(recs[key(s, on)], "own") - get(recs[key(s, off)], "own")) - b
                 for s, b in zip(seeds, base)]
            mu, se = mean_se(d)
            if mu < -2 * se and abs(mu) >= floor:
                hits += 1
            if mu < best[0]:
                best = (mu, se)
        if not seen:
            rep.add("SKIP", f"the `{fam}` perturbation damaged memory at least once",
                    "the records for this family are not in this run")
            continue
        rep.add("PASS" if hits else "FAIL",
                f"the `{fam}` perturbation damaged memory at least once",
                f"damaged at {hits} of {seen} levels tested by at least {floor:.3f} and "
                f"beyond 2 SE, strongest {best[0]:+.3f} ± {2 * best[1]:.3f}"
                + ("" if hits else " - a family that never damages memory cannot test a claim "
                                   "about damage, and a conclusion drawn inside it is undefined"))

    leak = m.get("controls", {}).get("learning_off_leak")
    if leak:
        fam, field = leak["family"], leak.get("field", "own")
        # Which test window. A manipulation applied only while storing is, by construction,
        # identical to its baseline when recall is normal - that is what "weakened while storing"
        # means - so reading "none" here produces exact zeros and a vacuous pass. The leak lives
        # in the window where the dial is also turned at recall. This was caught by the regression
        # suite: the first version passed the very result this project withdrew.
        win = leak.get("test", "same")
        worst = None
        for x in leak[LEVELS_KEY]:
            if not have([(fam, x, True), (fam, x, False),
                         ("normal", 0.0, True), ("normal", 0.0, False)]):
                continue
            on = [get(recs[key(s, (fam, x, True))], field, win)
                  - get(recs[key(s, ("normal", 0.0, True))], field) for s in seeds]
            off = [get(recs[key(s, (fam, x, False))], field, win)
                   - get(recs[key(s, ("normal", 0.0, False))], field) for s in seeds]
            mo, mf = mean_se(on)[0], mean_se(off)[0]
            if abs(mo) >= leak.get("min_effect", 0.0):
                share = mf / mo
                if worst is None or share > worst[1]:
                    worst = (x, share, mo, mf)
        if worst is None:
            rep.add("SKIP", f"the `{fam}` effect is not mostly present without learning",
                    "the records for this family are not in this run")
        else:
            x, share, mo, mf = worst
            status = "FAIL" if share > leak.get("max_share", 0.5) else (
                "WARN" if share > 0.25 else "PASS")
            rep.add(status, f"the `{fam}` effect is not mostly present without learning",
                    f"at {x:.0%} the circuit that stored nothing shows {mf:+.3f} of the "
                    f"{mo:+.3f} effect ({share:.0%})")

    # --------------------------------------------------------------- thresholds
    for th in m.get("thresholds", []):
        floor = []
        for s in seeds:
            k = key(s, tuple(th["baseline"])[1:])
            if k in recs:
                floor.append(get(recs[k], th["field"], th.get("test")))
        if floor:
            hi = max(floor)
            ok = th["value"] > hi
            rep.add("PASS" if ok else "FAIL",
                    f"threshold `{th['name']}` sits above what an untrained circuit scores",
                    f"{th['name']} = {th['value']:.3f}, untrained circuits reach {hi:.3f}"
                    + ("" if ok else " - anything above the threshold includes responses from a "
                                     "circuit that learned nothing"))

    # ------------------------------------------------------------------ protocol
    pr = m.get("protocol", {})
    if "rest_ms" in pr and "slowest_tau_ms" in pr:
        need = 10 * pr["slowest_tau_ms"]
        ok = pr["rest_ms"] >= need
        rep.add("PASS" if ok else "FAIL", "the circuit was rested long enough before recall",
                f"rested {pr['rest_ms']:.0f} ms against {need:.0f} ms needed "
                f"(10 x the slowest process)")
    resid = [get(recs[t], "ahp_rested") for t in expected
             if t in recs and _has(recs[t], "ahp_rested")]
    if resid:
        mx = max(abs(v) for v in resid)
        tol = pr.get("max_residual", 1e-6)
        rep.add("PASS" if mx <= tol else "FAIL", "no adaptation left over when recall began",
                f"largest residual {mx:.2e}")

    # ------------------------------------------------------- measurement validity
    sil = m.get("silent", {})
    field = sil.get("field", "ca3_hz")
    zero = [t for t in expected if t in recs and _has(recs[t], field) and get(recs[t], field) == 0]
    if sil:
        frac = len(zero) / max(1, len(expected))
        status = "PASS" if not zero else ("WARN" if frac <= sil.get("max_share", 0.2) else "FAIL")
        rep.add(status, "no silent circuits carrying the result",
                f"{len(zero)} of {len(expected)} records have {field} = 0"
                + (" - legitimate under a switch-off drug, but any correlation resting on them "
                   "must be reported with and without" if zero else ""))

    hot = m.get("pathological", {})
    if hot:
        # Every test window, not just normal recall: the worst activity this project ever saw was
        # in the window where the dial was also turned at recall, so reading only "none" would
        # have missed the 131x runaway entirely.
        field, mult = hot.get("field", "ca3_hz"), hot.get("max_ratio", 10.0)
        base = {s: get(recs[key(s, ("normal", 0.0, True))], field) for s in seeds
                if key(s, ("normal", 0.0, True)) in recs}
        ratios = []
        for tk in expected:
            if tk not in recs or tk[0] not in base or base[tk[0]] <= 0:
                continue
            for win, vals in recs[tk]["r"].get("tests", {}).items():
                if field in vals:
                    ratios.append((vals[field] / base[tk[0]], tk, win))
        if ratios:
            over = [r for r in ratios if r[0] > mult]
            worst, wtk, wwin = max(ratios)
            rep.add("WARN" if over else "PASS", "no circuit in a pathological state",
                    f"worst {worst:.1f}x the healthy rate, at {wtk[1]}@{wtk[2]} in the `{wwin}` "
                    f"window; {len(over)} of {len(ratios)} measurements above {mult:g}x"
                    + (" - a seizure-like circuit can be a real consequence of the manipulation, "
                       "so this warns rather than fails, but a verdict resting on it must say so"
                       if over else ""))

    for f in m.get("measurements", []):
        vals = [get(recs[t], f) for t in expected if t in recs and _has(recs[t], f)]
        if len(set(vals)) == 1 and len(vals) > 1:
            rep.add("WARN", f"`{f}` is not constant across the run",
                    f"every record reports {vals[0]} - a measure that never moves cannot "
                    f"separate anything")

    # -------------------------------------------------------- statistical validity
    need = m.get("min_circuits", 0)
    if need:
        per = Counter(t[1:] for t in recs)
        thin = {c: n for c, n in per.items() if n < need}
        rep.add("FAIL" if thin else "PASS", f"every condition has at least {need} circuits",
                f"{len(thin)} conditions thinner than that" if thin
                else f"{len(per)} conditions, {min(per.values())} circuits at least")
        sets = {}
        for t in recs:
            sets.setdefault(t[1:], set()).add(t[0])
        uneven = [c for c, s in sets.items() if s != set(seeds)]
        rep.add("FAIL" if uneven else "PASS", "the same circuits appear in every condition",
                f"{len(uneven)} conditions use a different set of circuits, so the comparison "
                f"is not matched" if uneven else "all conditions matched on circuits")
    return rep


def _has(rec, field, test="none"):
    r = rec["r"]
    return field in r or (("tests" in r) and test in r["tests"] and field in r["tests"][test])
