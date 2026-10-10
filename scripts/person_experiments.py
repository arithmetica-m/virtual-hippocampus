"""Tests T1-T7 for the person-fitted memory model. Design and pass marks were fixed beforehand in
docs/spec_person_model.md.

    python scripts/person_experiments.py        # writes results/person_model.md
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from ame.person.estimator import Estimator  # noqa: E402
from ame.person.model import Params, SimPatient, make_memories  # noqa: E402
from ame.person.neural_patient import NeuralPatient  # noqa: E402
from ame.person.planner import Planner  # noqa: E402

DAYS, K = 180, 3


class HitRate:
    """The simple comparison method: remember each memory's past hit rate (pulled toward the
    overall hit rate while a memory has few showings)."""

    def __init__(self, m):
        self.hits, self.n, self.all_hits, self.all_n = np.zeros(m), np.zeros(m), 1.0, 2.0

    def predict(self, i):
        g = self.all_hits / self.all_n
        return (self.hits[i] + 2 * g) / (self.n[i] + 2)

    def update(self, i, y):
        self.hits[i] += y
        self.n[i] += 1
        self.all_hits += y
        self.all_n += 1


def sample_patient(seed, prm):
    rng = np.random.default_rng(seed)
    formed, emotion, importance = make_memories(100, rng, n_new=60, days=DAYS)
    s0 = rng.uniform(0.0, 0.5)
    r = float(np.exp(rng.uniform(np.log(0.0004), np.log(0.002))))
    return SimPatient(formed, emotion, s0, r, prm, rng), formed, emotion, importance, rng


def run_matched(args):
    """One simulated patient for 180 days. Returns everything the tests need."""
    seed, policy, true_changes, quiet = args
    prm_est = Params()
    prm_true = replace(prm_est, **true_changes)
    patient, formed, emotion, importance, rng = sample_patient(seed, prm_true)
    est = Estimator(formed, emotion, prm_est, seed=seed)
    base = HitRate(len(formed))
    planner = Planner(policy, importance, K, seed=seed)
    out = {"true": [], "est": [], "lo": [], "hi": [], "p": [], "pb": [], "y": [], "ok": 0, "shown": 0}
    for day in range(DAYS):
        active = patient.active()
        for i in planner.choose(float(day), active, est):
            p_signal, _ = est.predict(i)
            out["ok"] += bool(patient.u[i] <= patient.strength()[i])      # did it truly come to mind
            out["shown"] += 1
            y = patient.show(i)
            out["p"].append(p_signal)
            out["pb"].append(base.predict(i))
            out["y"].append(float(y))
            est.update(i, y)
            base.update(i, y)
            planner.feedback(i, float(day), y)
        if day == 89:
            out["forecast"] = est.forecast(90.0)
        patient.end_day()
        est.end_day()
        m, lo, hi = est.stage()
        out["true"].append(patient.s)
        out["est"].append(m)
        out["lo"].append(lo)
        out["hi"].append(hi)
    for _ in range(quiet):                         # a week with no showings, then the final check
        patient.end_day()
    keep = patient.active() & (importance >= 0.6)
    out["kept"] = float(patient.can_recall()[keep].mean())
    return out


def run_neural(seed):
    patient = NeuralPatient(seed=seed)
    est = Estimator(patient.formed, patient.emotion, Params(), seed=seed)
    base = HitRate(len(patient.formed))
    rng = np.random.default_rng(seed)
    out = {"p": [], "pb": [], "y": [], "dh": [], "lost": []}
    for day in range(120):
        for i in rng.choice(len(patient.formed), K, replace=False):
            i = int(i)
            out["p"].append(est.predict(i)[0])
            out["pb"].append(base.predict(i))
            y = patient.show(i)
            out["y"].append(float(y))
            est.update(i, y)
            base.update(i, y)
        patient.end_day()
        est.end_day()
        out["dh"].append(est.hippocampal_damage())
        out["lost"].append(patient.lost)
    return out


# ---------------------------------------------------------------------------- measures
def ece(p, y, bins=10):
    """Expected calibration error: when it says 70%, how far from 70% is the truth, on average."""
    p, y = np.asarray(p), np.asarray(y)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((idx == b).mean() * abs(p[idx == b].mean() - y[idx == b].mean())
                     for b in range(bins) if (idx == b).any()))


def brier(p, y):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def auc(p, y):
    """Chance that a recognised showing was given a higher probability than an unrecognised one."""
    p, y = np.asarray(p), np.asarray(y)
    order = np.argsort(p)
    ranks = np.empty(len(p))
    ranks[order] = np.arange(1, len(p) + 1)
    pos, neg = y.sum(), (1 - y).sum()
    return float((ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)) if pos and neg else float("nan")


def reliability(p, y, bins=5):
    p, y = np.asarray(p), np.asarray(y)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return [(f"{b / bins:.1f}-{(b + 1) / bins:.1f}", float(p[idx == b].mean()), float(y[idx == b].mean()),
             int((idx == b).sum())) for b in range(bins) if (idx == b).any()]


def mark(ok):
    return "✅ pass" if ok else "❌ fail"


def main():
    L = ["# Person-fitted memory model: test results\n",
         "Design, tests and pass marks were fixed beforehand in docs/spec_person_model.md.",
         "Simulated patients: 100 life memories + 60 events logged during 180 days; 3 showings a day.\n"]
    with ProcessPoolExecutor() as pool:
        main_runs = list(pool.map(run_matched, [(s, "random", {}, 0) for s in range(1000, 1060)]))
        policies = ["random", "rotation", "important first", "model"]
        plan = {pol: list(pool.map(run_matched, [(s, pol, {}, 7) for s in range(2000, 2040)])) for pol in policies}
        limits = {"signals twice as noisy as assumed (slip, guess = 0.2)": {"slip": 0.2, "guess": 0.2},
                  "consolidation twice as fast as assumed": {"kappa": 0.023}}
        lim = {k: list(pool.map(run_matched, [(s, "random", v, 0) for s in range(3000, 3030)]))
               for k, v in limits.items()}
        neural = list(pool.map(run_neural, range(4000, 4012)))

    true, est = np.array([r["true"] for r in main_runs]), np.array([r["est"] for r in main_runs])
    lo, hi = np.array([r["lo"] for r in main_runs]), np.array([r["hi"] for r in main_runs])
    err = np.abs(est - true)
    cover = ((true >= lo) & (true <= hi))

    L += ["## T1 Recovery: does the estimated stage approach the true stage?\n",
          "| after | average error | 90% range contains the truth | average width of the range |",
          "|---|---|---|---|"]
    for d in (30, 90, 180):
        L.append(f"| day {d} | {err[:, d - 1].mean():.3f} | {cover[:, d - 1].mean():.0%} | {(hi - lo)[:, d - 1].mean():.2f} |")
    t1 = err[:, 89].mean() < 0.10 and err[:, 179].mean() < 0.07 and 0.80 <= cover[:, 30:].mean() <= 0.97
    L.append(f"\nCoverage over days 30-180: {cover[:, 30:].mean():.0%}. "
             f"Pass marks: error < 0.10 at day 90, < 0.07 at day 180, coverage 80-97%. **{mark(t1)}**\n")

    p = np.concatenate([r["p"] for r in main_runs])
    pb = np.concatenate([r["pb"] for r in main_runs])
    y = np.concatenate([r["y"] for r in main_runs])
    L += ["## T2 Calibration: when it says 70%, is it right 70% of the time?\n",
          "| it said | average prediction | what happened | showings |", "|---|---|---|---|"]
    L += [f"| {b} | {a:.2f} | {c:.2f} | {n} |" for b, a, c, n in reliability(p, y)]
    L.append(f"\nExpected calibration error: {ece(p, y):.3f} (pass mark < 0.05). **{mark(ece(p, y) < 0.05)}**\n")

    L += ["## T3 Better than a simple method?\n",
          "| | accuracy of probabilities (Brier, lower is better) | ranking (AUC, higher is better) |", "|---|---|---|",
          f"| the model | {brier(p, y):.4f} | {auc(p, y):.3f} |",
          f"| remember each memory's past hit rate | {brier(pb, y):.4f} | {auc(pb, y):.3f} |",
          f"\n**{mark(brier(p, y) < brier(pb, y) and auc(p, y) > auc(pb, y))}**\n"]

    f_err = np.abs(np.array([r["forecast"] for r in main_runs]) - true[:, 179])
    naive = np.abs(est[:, 89] - true[:, 179])
    L += ["## T4 Forecast: at day 90, predict the stage at day 180\n",
          f"Average error {f_err.mean():.3f} (pass mark < 0.10). For comparison, assuming no further change: "
          f"{naive.mean():.3f}. **{mark(f_err.mean() < 0.10)}**\n"]

    pn = np.concatenate([r["p"] for r in neural])
    pbn = np.concatenate([r["pb"] for r in neural])
    yn = np.concatenate([r["y"] for r in neural])
    rho = [spearmanr(r["dh"], r["lost"]).correlation for r in neural]
    t5 = ece(pn, yn) < 0.15 and auc(pn, yn) > 0.65 and np.nanmean(rho) > 0.7
    L += ["## T5 Mismatch: the patient is the neural-network model (12 patients, 120 days)\n",
          "| | calibration error | Brier | AUC |", "|---|---|---|---|",
          f"| the model | {ece(pn, yn):.3f} | {brier(pn, yn):.4f} | {auc(pn, yn):.3f} |",
          f"| past hit rate | {ece(pbn, yn):.3f} | {brier(pbn, yn):.4f} | {auc(pbn, yn):.3f} |",
          f"\nEstimated hippocampal damage vs true share of neurons lost: rank correlation "
          f"{np.nanmean(rho):.2f} (range {np.nanmin(rho):.2f} to {np.nanmax(rho):.2f}).",
          f"Pass marks: calibration error < 0.15, AUC > 0.65, correlation > 0.7. **{mark(t5)}**\n",
          "| it said | average prediction | what happened | showings |", "|---|---|---|---|"]
    L += [f"| {b} | {a:.2f} | {c:.2f} | {n} |" for b, a, c, n in reliability(pn, yn)]

    L += ["\n## T6 Planner: important memories still recallable a week after day 180 (40 patients)\n",
          "| schedule | important memories kept | showings that truly came to mind |", "|---|---|---|"]
    kept = {pol: np.array([r["kept"] for r in plan[pol]]) for pol in policies}
    succ = {pol: np.array([r["ok"] / r["shown"] for r in plan[pol]]) for pol in policies}
    for pol in policies:
        se = kept[pol].std(ddof=1) / np.sqrt(len(kept[pol]))
        L.append(f"| {pol} | {kept[pol].mean():.3f} ± {se:.3f} | {succ[pol].mean():.3f} |")
    others = [pol for pol in policies if pol != "model"]
    diffs = {pol: kept["model"] - kept[pol] for pol in others}
    t6 = all(d.mean() > 0 for d in diffs.values()) and all(succ["model"].mean() >= succ[pol].mean() for pol in others)
    L.append("\nModel-based minus each other schedule, same patients (mean ± standard error): " +
             "; ".join(f"{pol}: {d.mean():+.3f} ± {d.std(ddof=1) / np.sqrt(len(d)):.3f}" for pol, d in diffs.items()))
    L.append(f"Pass mark: more kept than every other schedule, with at least as many successful showings. **{mark(t6)}**\n")

    L += ["## T7 Limits: the estimator is given wrong assumptions (30 patients each; no pass mark)\n",
          "| what is wrong | stage error, day 90 | stage error, day 180 | 90% range contains truth | calibration error |",
          "|---|---|---|---|---|",
          f"| nothing (T1-T2) | {err[:, 89].mean():.3f} | {err[:, 179].mean():.3f} | {cover[:, 30:].mean():.0%} | {ece(p, y):.3f} |"]
    for name, runs in lim.items():
        t_, e_ = np.array([r["true"] for r in runs]), np.array([r["est"] for r in runs])
        c_ = (t_ >= np.array([r["lo"] for r in runs])) & (t_ <= np.array([r["hi"] for r in runs]))
        pp, yy = np.concatenate([r["p"] for r in runs]), np.concatenate([r["y"] for r in runs])
        L.append(f"| {name} | {np.abs(e_ - t_)[:, 89].mean():.3f} | {np.abs(e_ - t_)[:, 179].mean():.3f} | "
                 f"{c_[:, 30:].mean():.0%} | {ece(pp, yy):.3f} |")

    path = os.path.join(os.path.dirname(__file__), "..", "results", "person_model.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
