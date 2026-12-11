"""
Can a simple second memory system learn memories from the hippocampus's replay alone?
(spec change log 2026-12-11; rules written before any recording of the counted circuits.)

Reads replay recorded from the frozen circuit (scripts/replay_record.py) and feeds it into the
cortical receiver (ame/brain/receiver.py). Conditions, at each dose (number of replay events):
  none      - the receiver's single awake exposure only (dose 0)
  genuine   - the first N recorded replay bursts, in time order
  shuffled  - the same bursts, each with its CA3 cells swapped for as many random CA3 cells
  perfect   - N events of the true CA3 codes, memories in a fixed shuffled order (upper bound)
Main measure: completeness of the receiver's recall from half cues, hippocampus disconnected.

    python scripts/receiver_experiment.py --calibrate 21 22 23   (training circuits only)
    python scripts/receiver_experiment.py --run                   (counted circuits 161-172)
"""
import json
import os
import sys
from dataclasses import asdict, replace
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from ame.brain.receiver import Receiver, Settings  # noqa: E402

REC = os.path.join(ROOT, "results", "replay_recordings")
DOSES = (0, 25, 50, 100, 200, 400, 800)
COUNTED = tuple(range(161, 173))
GRID = [dict(rate=r, gain=g) for r in (0.01, 0.03, 0.1) for g in (1.0, 3.0)]
SETTINGS_FILE = os.path.join(ROOT, "results", "receiver_setting.json")


def load(seed):
    with open(os.path.join(REC, f"seed_{seed}.json")) as f:
        return json.load(f)


def events(d, cond, n):
    """The CA3 cell sets fed to the receiver for `n` events of condition `cond`."""
    seed = d["seed"]
    B = [np.array(b["cells"], int) for b in d["bursts"]][:n]
    if cond == "genuine":
        return B
    if cond == "shuffled":
        rng = np.random.default_rng(seed + 7)
        return [np.sort(rng.choice(d["n_ca3"], len(b), replace=False)) for b in B]
    if cond == "perfect":
        rng = np.random.default_rng(seed + 11)
        order = np.concatenate([rng.permutation(10) for _ in range(n // 10 + 1)])[:len(B)]
        return [np.array(d["codes"][m], int) for m in order]
    raise ValueError(cond)


def run_one(d, s: Settings, cond, n):
    r = Receiver(d["n_ec"], d["n_ca3"], s, seed=d["seed"])
    for p, c in zip(d["patterns"], d["codes"]):
        r.experience(np.array(p, int), np.array(c, int))
    if n > 0:
        for cells in events(d, cond, n):
            r.replay(cells)
    cues = [np.array(c, int) for c in d["cues"]]
    each = [float(r.recall(c) @ r.codes[m] / s.k) for m, c in enumerate(cues)]
    return dict(complete=float(np.mean(each)), each=each, best=r.best_match(cues))


def per_circuit(args):
    seed, s, conds = args
    d = load(seed)
    out = dict(seed=seed, n_bursts=len(d["bursts"]), res={})
    for cond in conds:
        for n in DOSES:
            if n == 0 and cond != "genuine":
                continue
            out["res"][f"{cond}:{n}"] = run_one(d, s, cond, n)
    # which memory each burst replays: most of its code's cells active (as in D6)
    win = []
    for b in d["bursts"][:max(DOSES)]:
        cells = set(b["cells"])
        o = [np.mean([c in cells for c in code]) if code else 0.0 for code in d["codes"]]
        win.append(int(np.argmax(o)))
    out["replay_share"] = np.bincount(win, minlength=10).tolist()
    return out


def calibrate(seeds):
    """Fixed before any counted run: use only 'none' and 'perfect' (never genuine or shuffled).
    Keep settings with none <= 0.40 and perfect at the top dose >= 0.80; among them take the
    lowest 'none' (ties: smaller rate, then smaller gain)."""
    rows = []
    with Pool(min(12, len(seeds) * len(GRID))) as pool:
        jobs = [(seed, Settings(**g), ("perfect",)) for g in GRID for seed in seeds]
        res = pool.map(per_circuit_calib, jobs)
    for k, g in enumerate(GRID):
        r = res[k * len(seeds):(k + 1) * len(seeds)]
        none = float(np.mean([x["none"] for x in r]))
        top = float(np.mean([x["perfect"] for x in r]))
        rows.append(dict(g, none=none, perfect=top, ok=none <= 0.40 and top >= 0.80))
        print(f"rate {g['rate']:<5} gain {g['gain']:<4} none {none:.2f}  perfect@{max(DOSES)} {top:.2f}"
              f"  {'ok' if rows[-1]['ok'] else ''}", flush=True)
    ok = [r for r in rows if r["ok"]]
    if not ok:
        print("no setting meets the calibration rule; stop (no counted run)")
        sys.exit(1)
    best = min(ok, key=lambda r: (r["none"], r["rate"], r["gain"]))
    s = replace(Settings(), rate=best["rate"], gain=best["gain"])
    with open(SETTINGS_FILE, "w") as f:
        json.dump(dict(settings=asdict(s), calibration_seeds=list(seeds), grid=rows), f, indent=1)
    print("chosen:", asdict(s))


def per_circuit_calib(args):
    seed, s, _ = args
    d = load(seed)
    return dict(none=run_one(d, s, "genuine", 0)["complete"],
                perfect=run_one(d, s, "perfect", max(DOSES))["complete"])


def main():
    if sys.argv[1:2] == ["--calibrate"]:
        calibrate([int(a) for a in sys.argv[2:]])
    elif sys.argv[1:2] == ["--run"]:
        from receiver_report import report               # analysis kept separate
        with open(SETTINGS_FILE) as f:
            s = Settings(**json.load(f)["settings"])
        with Pool(12) as pool:
            res = pool.map(per_circuit, [(seed, s, ("genuine", "shuffled", "perfect")) for seed in COUNTED])
        with open(os.path.join(ROOT, "results", "receiver_raw.json"), "w") as f:
            json.dump(dict(settings=asdict(s), circuits=res), f, indent=1)
        report(res, s)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
