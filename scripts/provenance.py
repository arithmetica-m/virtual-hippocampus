"""
Trace a claim back to the simulations and the checks that produced it - or that killed it.

results/claims.json says where each claim comes from. This verifies that bookkeeping against the
repository rather than trusting it: every file named must exist, every record file must carry
simulations, every manifest named must be one the validity checker actually runs, and the validity
verdict for those records is fetched live rather than quoted. A claim whose paperwork does not
check out is reported as broken provenance, which is the only useful kind of failure for a tool
like this.

Withdrawn claims are first-class here. Tracing a claim to the evidence that supported it is
ordinary; tracing one to the control that withdrew it is the thing this project's record can
actually do, so withdrawn claims carry the same trail as the rest.

What this is not: it does not decide whether a claim is true, and it cannot tell whether the rules
a claim was tested against were good ones. It checks that a claim's stated evidence exists, is
reachable, and passed the checks it says it passed.

    python scripts/provenance.py            write results/provenance.md
    python scripts/provenance.py ca3-storing   trace one claim to the terminal
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

STATUS = {"supported": "supported", "qualified": "qualified", "withdrawn": "**withdrawn**",
          "untested": "untested"}


def count_records(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return None
    n = 0
    for ln in open(p, encoding="utf-8"):
        if ln.strip():
            n += 1
    return n


def validity_verdicts():
    """Run the checker now, so a claim's validity line is fetched and not quoted."""
    import scripts.validity_report as VR
    from ame.validity import check
    out = {}
    mans = list(VR.MANIFESTS)
    for ck in (True, False):
        m = VR.similarity_manifest(ck)
        if os.path.exists(os.path.join(ROOT, m["records"][0])):
            mans.append(m)
    for man in mans:
        rep = check(man, ROOT)
        out[man["experiment"]] = (rep.count("PASS"), rep.count("WARN"), rep.count("FAIL"),
                                  [f"{c}: {d}" for s, c, d in rep.lines if s == "FAIL"])
    return out


def trace(claim, verdicts):
    """Everything a reader needs to follow the claim, plus whatever does not check out."""
    problems = []
    rec_lines = []
    for r in claim["records"]:
        n = count_records(r)
        if n is None:
            problems.append(f"record file missing: `{r}`")
        elif n == 0:
            problems.append(f"record file holds no simulations yet: `{r}`")
        else:
            rec_lines.append(f"`{r}` ({n} simulations)")
    for key in ("scripts", "reports"):
        for f in claim.get(key, []):
            if not os.path.exists(os.path.join(ROOT, f)):
                problems.append(f"{key[:-1]} missing: `{f}`")
    vlines = []
    for name in claim.get("manifests", []):
        if name not in verdicts:
            problems.append(f"manifest named but not run by the checker: {name}")
            continue
        p, w, f, fails = verdicts[name]
        vlines.append(f"{name}: {p} passed, {w} warned, {f} failed"
                      + (f" ({'; '.join(fails)})" if fails else ""))
    return rec_lines, vlines, problems


def main():
    with open(os.path.join(RESULTS, "claims.json"), encoding="utf-8") as f:
        data = json.load(f)
    verdicts = validity_verdicts()
    one = next((a for a in sys.argv[1:] if not a.startswith("-")), None)

    L = ["# Where each claim comes from", "",
         "Every claim traced to the simulations, scripts, reports, pre-registration and validity "
         "checks behind it. The trail in `results/claims.json` is written by hand, so this script "
         "verifies it against the repository instead of trusting it: files must exist, record "
         "files must hold simulations, and each validity verdict is produced by running the "
         "checker now rather than quoting an earlier run.", "",
         "Withdrawn claims carry the same trail as supported ones. Tracing a claim to its "
         "supporting evidence is ordinary; tracing one to the control that withdrew it is what "
         "this record is for.", "",
         "This does not decide whether a claim is true, and it cannot tell whether the rules a "
         "claim was tested against were good ones. It checks that the stated evidence exists, is "
         "reachable, and passed the checks it claims to have passed.", "",
         "| claim | status |", "|---|---|"]
    for c in data["claims"]:
        L.append(f"| [{c['statement']}](#{c['id']}) | {STATUS[c['status']]} |")
    L.append("")

    broken = 0
    for c in data["claims"]:
        if one and c["id"] != one:
            continue
        rec, vlines, problems = trace(c, verdicts)
        broken += bool(problems)
        L += [f"<a id=\"{c['id']}\"></a>", f"## {c['statement']}", "",
              f"**Status:** {STATUS[c['status']]}. {c['qualification']}", "",
              f"**Effect:** {c['effect']}", "",
              "**Simulations:** " + ("; ".join(rec) if rec else "none recorded"), "",
              "**Code:** " + ", ".join(f"`{s}`" for s in c["scripts"]), "",
              "**Reports:** " + ", ".join(f"[{os.path.basename(r)}]({os.path.basename(r)})"
                                          for r in c["reports"]), "",
              f"**Rules fixed in:** {c['preregistration']}", "",
              "**Controls:** " + "; ".join(c["controls"]), ""]
        if vlines:
            L += ["**Validity of those runs, checked now:**", ""] + \
                 [f"- {v}" for v in vlines] + [""]
        if problems:
            L += ["**Broken provenance:**", ""] + [f"- {p}" for p in problems] + [""]
        if one:
            print("\n".join(L[L.index(f"## {c['statement']}"):]))
            return

    L += ["## Summary", "",
          f"{len(data['claims'])} claims: "
          + ", ".join(f"{sum(1 for c in data['claims'] if c['status'] == s)} {s}"
                      for s in ("supported", "qualified", "withdrawn"))
          + f". {broken} with provenance that does not check out.", ""]
    with open(os.path.join(RESULTS, "provenance.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"wrote results/provenance.md ({len(data['claims'])} claims, {broken} with problems)")


if __name__ == "__main__":
    main()
