"""
Data for the demo page: real spikes from one counted circuit, replayed in the browser.

Reruns circuit seed 141 from the inhibition experiment (results/inhibition.md) with the same
protocol, the same random input and the same code, and also keeps every spike. Recording spikes
does not change the simulation, so every score must equal the saved counted result for seed 141;
the script checks that and refuses to write the file if any differs.

Conditions (inhibition onto the area, during learning and/or recall):
  healthy                       normal circuit, learning on
  not learned                   normal circuit, learning off (what recall gives with no memory)
  weak CA3 brakes, learning     70% loss while learning, normal at recall
  weak CA3 brakes, recall       normal learning, 70% loss at recall
  weak CA3 brakes, both         70% loss in both (a model setting, not a measured loss in people)
  weak DG brakes, both          70% loss onto DG in both
  CA3 runaway                   90% loss onto CA3 in both

    python scripts/demo_data.py     -> docs/demo/data.json  (about 10 minutes)
"""
import importlib.util
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("inh", os.path.join(ROOT, "scripts", "brain_inhibition.py"))
inh_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inh_mod)
N_DISTINCT, N_PAIRS, OVERLAP, REST_MS = inh_mod.N_DISTINCT, inh_mod.N_PAIRS, inh_mod.OVERLAP, inh_mod.REST_MS
dial, partner = inh_mod.dial, inh_mod.partner

SEED = 141
LEARN_SHOWN = (0, 4)          # memories whose learning is recorded: one distinct, one of a similar pair
COPIES = {                    # copy -> recall tests to record (test name -> (site, level) at recall)
    ("normal", 0.0, True): {"none": ("normal", 0.0), "ca3@0.7": ("ca3", 0.7)},
    ("normal", 0.0, False): {"none": ("normal", 0.0)},
    ("ca3", 0.7, True): {"none": ("normal", 0.0), "same": ("ca3", 0.7)},
    ("dg", 0.7, True): {"same": ("dg", 0.7)},
    ("ca3", 0.9, True): {"same": ("ca3", 0.9)},
}
CONDITIONS = [  # id, label, copy, test, what it means
    ("healthy", "Healthy", ("normal", 0.0, True), "none", "Normal inhibition while storing and recalling."),
    ("unlearned", "Nothing learned", ("normal", 0.0, False), "none", "Learning switched off: what recall looks like with no memory stored."),
    ("ca3_learn", "Weak CA3 brakes while storing", ("ca3", 0.7, True), "none", "70% of inhibition onto CA3 lost while memories are stored, normal again at recall."),
    ("ca3_recall", "Weak CA3 brakes while recalling", ("normal", 0.0, True), "ca3@0.7", "Memories stored normally; 70% of inhibition onto CA3 lost at recall only."),
    ("ca3_both", "Weak CA3 brakes in both", ("ca3", 0.7, True), "same", "70% of CA3 inhibition removed, while storing and recalling. A model setting, not a measured loss in people."),
    ("dg_both", "Weak DG brakes in both", ("dg", 0.7, True), "same", "70% of inhibition onto DG lost while storing and recalling."),
    ("runaway", "CA3 runaway", ("ca3", 0.9, True), "same", "90% lost onto CA3 in both: a seizure-like state, flagged in the results."),
]


MAX_SPIKES = 6000   # a denser recording keeps every k-th spike (only the runaway); rates and scores use all


def thin(r):
    k = -(-len(r["t"]) // MAX_SPIKES)
    return dict(t=r["t"][::k], i=r["i"][::k], every=k) if k > 1 else dict(r, every=1)


def spikes(h, t0, t1):
    t = np.asarray(h.spk.t_ / 1e-3)
    i = np.asarray(h.spk.i)
    keep = (t >= t0) & (t < t1)
    return dict(t=np.round((t[keep] - t0) * 2).astype(int).tolist(), i=i[keep].astype(int).tolist())  # t in 0.5 ms steps


def run(copy):
    """The counted protocol of scripts/brain_inhibition.py run(), step for step, plus spike records."""
    site, level, learn_on = copy
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr, make_patterns, similar_to
    from ame.brain.measure import Inhibition, learn, recall_quick
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=SEED)
    inh = Inhibition(h)
    rng = np.random.default_rng(SEED)
    distinct = make_patterns(N_DISTINCT, L.n_ec, 20, rng)
    base = make_patterns(N_PAIRS, L.n_ec, 20, rng)
    pats = distinct + base + [similar_to(p, L.n_ec, OVERLAP, rng) for p in base]
    cues = [rng.choice(p, 10, replace=False) for p in pats]
    order = rng.permutation(len(pats))
    n = len(pats)

    def noise(step):
        b2.seed(2_000_000 + 1000 * SEED + step)

    h.net.store("start")
    h.can_learn = False
    codes = []
    for k, p in enumerate(pats):
        h.net.restore("start")
        noise(100 + k)
        codes.append(learn(h, p)[0])

    h.net.restore("start")
    noise(0)
    inh.set(**dial(site, level))
    h.can_learn = learn_on
    learning = {}
    for k in order:
        t0 = float(h.net.t_ * 1000)
        learn(h, pats[k])
        if k in LEARN_SHOWN:
            learning[int(k)] = thin(spikes(h, t0, t0 + L.learn_ms))
    inh.set()
    noise(1)
    h.rest(REST_MS)
    h.net.store("rested")

    tests = {}
    for name, (s, x) in COPIES[copy].items():
        out, cue_rec = [], []
        for k, cue in enumerate(cues):
            h.net.restore("rested")
            inh.set(**dial(s, x))
            noise(200 + k)
            t0 = float(h.net.t_ * 1000)
            o, a = recall_quick(h, cue)
            out.append(np.array(o))
            cue_rec.append(dict(ca3_hz=a["ca3"]["hz"], dg_hz=a["dg"]["hz"], raster=thin(spikes(h, t0, t0 + L.test_ms))))
        own = [corr(o, codes[k]) for k, o in enumerate(out)]
        best = [int(np.argmax([corr(o, c) for c in codes])) for o in out]
        for k, c in enumerate(cue_rec):
            c.update(own=float(own[k]), best=best[k] if out[k].std() > 0 else -1,
                     partner=(float(corr(out[k], codes[partner(k)])) if partner(k) is not None else None),
                     active=np.flatnonzero(out[k]).astype(int).tolist())
        sim = [k for k in range(n) if partner(k) is not None]
        summary = dict(own=float(np.mean(own)), own_d=float(np.mean(own[:N_DISTINCT])),
                       own_s=float(np.mean([own[k] for k in sim])),
                       pair_margin=float(np.mean([own[k] - corr(out[k], codes[partner(k)]) for k in sim])),
                       ca3_hz=float(np.mean([c["ca3_hz"] for c in cue_rec])))
        tests[name] = dict(summary=summary, cues=cue_rec)
    return copy, dict(
        tests=tests, learning=learning,
        codes=[np.flatnonzero(c).astype(int).tolist() for c in codes],     # CA3 cells (0-based within CA3)
        patterns=[np.asarray(p).astype(int).tolist() for p in pats],
        cues=[np.asarray(c).astype(int).tolist() for c in cues], off={k: list(map(int, v)) for k, v in h.off.items()})


def main():
    t_start = time.time()
    saved = {}
    for line in open(os.path.join(ROOT, "results", "inhibition_progress.jsonl"), encoding="utf-8"):
        if line.strip():
            d = json.loads(line)
            if d["task"][0] == SEED:
                saved[tuple(d["task"][1:])] = (d["commit"], d["r"])
    with Pool(len(COPIES)) as pool:
        got = dict(pool.map(run, list(COPIES)))
    bad = []
    for copy, r in got.items():
        commit, s = saved[tuple(copy)]
        for name, t in r["tests"].items():
            for f, v in t["summary"].items():
                if v != s["tests"][name][f]:
                    bad.append((copy, name, f, v, s["tests"][name][f]))
    if bad:
        for b in bad:
            print("DIFFERS from the counted run:", b)
        sys.exit("Not written: the rerun does not reproduce the counted results.")
    print(f"all {sum(len(r['tests']) for r in got.values()) * 5} scores equal the counted run (commit {commit})")
    from ame.brain.circuit import Layout
    with open(os.path.join(ROOT, "results", "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    ref = got[("normal", 0.0, True)]
    out = dict(seed=SEED, counted_commit=commit, n=dict(ec=L.n_ec, dg=L.n_dg, ca3=L.n_ca3, dg_i=L.n_dg_inh, ca3_i=L.n_ca3_inh),
               learn_ms=L.learn_ms, test_ms=L.test_ms, n_distinct=N_DISTINCT, n_pairs=N_PAIRS,
               off=ref["off"], codes=ref["codes"], patterns=ref["patterns"], cues=ref["cues"],
               conditions=[dict(id=c, label=lab, about=about, copy=list(cp), test=t,
                                summary=got[cp]["tests"][t]["summary"], cues=got[cp]["tests"][t]["cues"],
                                learning=got[cp]["learning"]) for c, lab, cp, t, about in CONDITIONS])
    os.makedirs(os.path.join(ROOT, "docs", "demo"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "demo", "data.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"written docs/demo/data.json in {(time.time() - t_start) / 60:.1f} min")


if __name__ == "__main__":
    main()
