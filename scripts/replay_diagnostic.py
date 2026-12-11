"""
Why did the cortex not learn from replay? (spec change log 2026-12-11, written before this ran.)

Reruns the 12 stage-2 cortex settings of rounds 1 and 2 on seeds 24-29, step for step as
scripts/brain_calibrate_cortex.py did, with read-only measurements added. The runs are
deterministic, so each setting's mean recall must equal the logged one; the script stops if not.

Per replay burst: which memory CA3 replays, how many cortical cells fire and how often, and
whether the cortex's pattern matches the same memory. Over the whole sleep: weight change in
cortical links within a memory's code vs between, compared with one awake exposure.
Descriptive only; C4 and C5 stay failed.

    python scripts/replay_diagnostic.py            -> results/replay_diagnostic.json / .md
"""
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

SEEDS = (24, 25, 26, 27, 28, 29)
SLEEP_MS = 10000.0
FIXED = dict(n_ctx=400, ach_ltp=1.0)
SOURCES = ("brain_calibration_cortex.json", "brain_calibration_cortex_r2.json")
CORE_SPIKES = 10            # a memory's code: cells above 10 Hz during its 1 s of learning (as D6)
BURST_MIN = 24              # D6 burst: > max(15, 0.03 x 800) CA3 spikes in a 10 ms bin, after 300 ms
CTX_WIN = 20.0              # cortex read in the 20 ms from the burst start (index links add delay)


def settings():
    with open(os.path.join(ROOT, "results", "brain_calibration_sleep.json")) as f:
        hpc = json.load(f)[0]["kw"]
    out = []
    for src in SOURCES:
        with open(os.path.join(ROOT, "results", src)) as f:
            for k, row in enumerate(json.load(f)):
                out.append(dict(name=f"{'r1' if src == SOURCES[0] else 'r2'}-{k + 1}",
                                kw={**hpc, **FIXED, **row["kw"]}, logged=row))
    return out


def eff(s):
    """Effective strength of each learning synapse, as the synapse uses it."""
    return np.clip(np.asarray(s.w) + np.asarray(s.w_plastic), 0, 3.0)


def measure(kw, seed):
    from ame.brain.circuit import Hippocampus, Layout, make_patterns, corr
    L = Layout(**kw)
    h = Hippocampus(L, seed=seed)
    rng = np.random.default_rng(seed)
    P = make_patterns(10, L.n_ec, 20, rng)
    c0 = h.off["ctx"][0]
    links = {k: (np.asarray(h.S[k].i), np.asarray(h.S[k].j)) for k in ("ctx_rec", "idx")}
    w_learn = []                                  # weight change made by each memory's own learning
    codes = []
    for p in P:
        before = {k: eff(h.S[k]) for k in links}
        codes.append(h.learn(p))
        w_learn.append({k: eff(h.S[k]) - before[k] for k in links})
    cx = [c["ctx"] for c in codes]
    ch = [c["ca3"] for c in codes]
    cues = [rng.choice(p, 10, replace=False) for p in P]

    def test():                                   # identical to brain_calibrate_cortex.measure
        out = {}
        for name in ("with", "alone"):
            h.disconnect_hippocampus(name == "alone")
            hx = hh = 0
            for k, cue in enumerate(cues):
                h.recall(cue)
                hx += int(np.argmax([corr(h.last["ctx"], c) for c in cx]) == k)
                hh += int(np.argmax([corr(h.last["ca3"], c) for c in ch]) == k)
            out[name] = (hx / 10, hh / 10)
        h.disconnect_hippocampus(False)
        return out

    before = test()
    w0 = {k: eff(h.S[k]) for k in links}
    n_spk0 = h.spk.num_spikes
    t, i = h.sleep(SLEEP_MS, plastic=True)
    w_sleep = {k: eff(h.S[k]) - w0[k] for k in links}
    # all spikes of the sleep (CA3 and cortex), read before the tests add more
    T = np.asarray(h.spk.t / b2ms())[n_spk0:] - h.t_sleep[0]
    I = np.asarray(h.spk.i)[n_spk0:]
    after = test()

    # --- codes: strong cells of each memory --------------------------------------------------
    core_h = [np.flatnonzero(c >= CORE_SPIKES) for c in ch]
    core_c = [np.flatnonzero(c >= CORE_SPIKES) for c in cx]
    # --- per burst ---------------------------------------------------------------------------
    a3, b3 = h.off["ca3"]
    m3 = (I >= a3) & (I < b3) & (T > 300)
    t3, i3 = T[m3], I[m3] - a3
    mc = (I >= c0) & (I < c0 + L.n_ctx)
    tc, ic = T[mc], I[mc] - c0
    counts = np.histogram(t3, bins=np.arange(300, SLEEP_MS + 1, 10))[0]
    bursts = []
    for b in np.flatnonzero(counts > BURST_MIN):
        a = 300 + 10 * b
        cells = np.unique(i3[(t3 >= a) & (t3 < a + 10)])
        o = np.array([np.isin(c, cells).mean() if len(c) else 0.0 for c in core_h])
        order = np.argsort(o)[::-1]
        v = np.bincount(ic[(tc >= a) & (tc < a + CTX_WIN)], minlength=L.n_ctx).astype(float)
        cs = [corr(v, c) for c in cx]
        bursts.append(dict(mem=int(order[0]), sel=float(o[order[0]] - o[order[1]]),
                           ctx_active=int((v > 0).sum()),
                           ctx_spk=float(v.sum() / max(1, (v > 0).sum())),
                           ctx_match=int(np.argmax(cs) == order[0]) if v.sum() > 0 else 0))
    # --- weight change within vs between memories --------------------------------------------
    # within: both cells in the same memory's code (cortex recurrent: cortex code -> cortex code;
    # index: CA3 code -> cortex code). between: every other link of that pathway.
    def split(k, dw):
        pre, post = links[k]
        pre_code = core_c if k == "ctx_rec" else core_h
        pre_off = c0 if k == "ctx_rec" else a3
        within = np.zeros(len(pre), bool)
        per_mem = []
        for m in range(10):
            sel = np.isin(pre - pre_off, pre_code[m]) & np.isin(post - c0, core_c[m])
            within |= sel
            per_mem.append(sel)
        return within, per_mem

    dw = {}
    for k in links:
        within, per_mem = split(k, None)
        between = ~within
        sleep = [w_sleep[k][s].mean() - w_sleep[k][between].mean() for s in per_mem if s.any()]
        learn = [w_learn[m][k][per_mem[m]].mean() - w_learn[m][k][between].mean()
                 for m in range(10) if per_mem[m].any()]
        dw[k] = dict(sleep=float(np.mean(sleep)) if sleep else 0.0,
                     learn=float(np.mean(learn)) if learn else 0.0,
                     n_within=int(within.sum()),
                     sleep_within=float(np.mean([w_sleep[k][s].mean() for s in per_mem if s.any()]))
                     if sleep else 0.0,
                     sleep_between=float(w_sleep[k][between].mean()))
    return dict(seed=seed,
                alone_before=before["alone"][0], alone_after=after["alone"][0],
                with_before=before["with"][0], with_after=after["with"][0],
                ca3_before=before["with"][1], ca3_after=after["with"][1],
                code_ctx=float(np.mean([len(c) for c in core_c])),
                code_ca3=float(np.mean([len(c) for c in core_h])),
                bursts=bursts, dw=dw)


def b2ms():
    import brian2 as b2
    return b2.ms


def job(args):
    name, kw, seed = args
    return name, measure(kw, seed)


def classify(s):
    """Reading rule fixed in the spec before the run."""
    if s["ctx_active_med"] < 0.2 * s["code_ctx"]:
        return "a: too little replay reaches the cortex"
    if s["match"] <= 0.30:
        return "b: replay reaches the cortex but no longer carries the memory"
    if s["dw_ctx_rec_ratio"] < 0.25:
        return ("c: the learning step fails (too little drive)" if s["ctx_spk"] < 1.5
                else "c: the learning step fails (rule mismatch)")
    return "none of the three"


def main():
    S = settings()
    t0 = time.time()
    with Pool(12) as pool:
        res = pool.map(job, [(s["name"], s["kw"], seed) for s in S for seed in SEEDS])
    print(f"{len(res)} simulations in {(time.time() - t0) / 60:.1f} min", flush=True)
    by = {s["name"]: [r for n, r in res if n == s["name"]] for s in S}
    rows, bad = [], []
    for s in S:
        r = by[s["name"]]
        for k in ("alone_before", "alone_after", "with_before", "with_after", "ca3_before", "ca3_after"):
            if abs(np.mean([x[k] for x in r]) - s["logged"][k]) > 1e-9:
                bad.append((s["name"], k, np.mean([x[k] for x in r]), s["logged"][k]))
        B = [b for x in r for b in x["bursts"]]
        dwr = [x["dw"]["ctx_rec"] for x in r]
        dwi = [x["dw"]["idx"] for x in r]
        learn_r = np.mean([d["learn"] for d in dwr])
        row = dict(name=s["name"],
                   alone=(s["logged"]["alone_before"], s["logged"]["alone_after"]),
                   connected=(s["logged"]["with_before"], s["logged"]["with_after"]),
                   bursts=len(B) / len(r),
                   ca3_sel=float(np.mean([b["sel"] for b in B])) if B else 0.0,
                   code_ctx=float(np.mean([x["code_ctx"] for x in r])),
                   code_ca3=float(np.mean([x["code_ca3"] for x in r])),
                   ctx_active_med=float(np.median([b["ctx_active"] for b in B])) if B else 0.0,
                   ctx_spk=float(np.mean([b["ctx_spk"] for b in B if b["ctx_active"] > 0])) if B else 0.0,
                   match=float(np.mean([b["ctx_match"] for b in B])) if B else 0.0,
                   dw_ctx_rec_sleep=float(np.mean([d["sleep"] for d in dwr])),
                   dw_ctx_rec_learn=float(learn_r),
                   dw_ctx_rec_ratio=float(np.mean([d["sleep"] for d in dwr]) / learn_r) if learn_r > 0 else 0.0,
                   dw_idx_sleep=float(np.mean([d["sleep"] for d in dwi])),
                   dw_idx_learn=float(np.mean([d["learn"] for d in dwi])),
                   setting={k: s["kw"][k] for k in s["logged"]["kw"]})
        row["class"] = classify(row)
        rows.append(row)
    with open(os.path.join(ROOT, "results", "replay_diagnostic.json"), "w") as f:
        json.dump(dict(rows=rows, reproduction_failures=bad, raw={n: r for n, r in by.items()}), f, indent=1)
    if bad:
        print("REPRODUCTION FAILED, nothing is read from this run:")
        for b in bad:
            print("  ", b)
        sys.exit(1)
    lines = ["# Replay diagnostic: why the cortex did not learn from replay", "",
             "Rules: spec change log 2026-12-11 (written before the run). Seeds 24-29 (training), the 12 "
             "stage-2 cortex settings of rounds 1 and 2. All recall numbers reproduce the logged ones exactly. "
             "Descriptive only; C4 and C5 stay failed.", "",
             "| Setting | cortex alone before -> after | connected | bursts | CA3 selectivity | cortex code (cells) "
             "| cortex cells per burst (median) | spikes per active cell | cortex matches CA3's memory "
             "| link change, sleep vs one awake exposure | class |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['name']} | {r['alone'][0]:.2f} -> {r['alone'][1]:.2f} | {r['connected'][0]:.2f} -> "
                     f"{r['connected'][1]:.2f} | {r['bursts']:.0f} | {r['ca3_sel']:.2f} | {r['code_ctx']:.0f} | "
                     f"{r['ctx_active_med']:.0f} | {r['ctx_spk']:.2f} | {r['match']:.0%} | "
                     f"{r['dw_ctx_rec_ratio']:.0%} ({r['dw_ctx_rec_sleep']:+.4f} vs {r['dw_ctx_rec_learn']:+.4f}) "
                     f"| {r['class']} |")
    tally = {}
    for r in rows:
        tally[r["class"]] = tally.get(r["class"], 0) + 1
    lines += ["", "**Classes:** " + "; ".join(f"{k}: {v}" for k, v in tally.items()), "",
              "Link change = cortical recurrent links within a memory's code minus all others; index links "
              "(CA3 -> cortex) are in the JSON. Chance for 'matches' is 10%."]
    with open(os.path.join(ROOT, "results", "replay_diagnostic.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
