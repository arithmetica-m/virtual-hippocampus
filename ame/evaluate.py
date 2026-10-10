"""
Step 2 -- the grader.

`run_life` plays one simulated life through a memory system in time order: every
statement is shown when it is said, and every exam question is asked on its day.
`evaluate` does that for many lives and reports each score separately, with a
95% confidence interval (how sure we are, given the variation between lives).

Scores (higher is better unless marked "lower"):
  current_acc       right about what is true *now*
  stale_rate        (lower) answered with an OUT-OF-DATE value for a topic that changed
  misled_rate       (lower) answered with something that was never true (a misleading remark)
  past_acc          right about what was true on an earlier day (history kept, not overwritten)
  important_recall  remembers meaningful moments (salience >= 0.5)
  trivial_recall    remembers trivial moments (low is fine -- forgetting lunch is good)
  abstain_rate      says "I don't know" when there is nothing to know
  context_recall    "what else happened around <important moment>?" -- recalls something
                    from around it. Reported separately, NOT part of `overall`.
  considered_f1     "what has she considered?" -- overlap (F1) between the values named
                    and the values genuinely held. Separate, NOT part of `overall`.
  volatility_acc    "how settled is this?" (stable / changed once / changes often).
                    Separate, NOT part of `overall`.
  mean_size         (lower) average number of stored items: the memory's cost
  overall           importance-weighted accuracy over every question. A transparent
                    summary; the individual scores above are the real result.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

import numpy as np
from scipy import stats

from .memory import MemorySystem, visible, visible_query
from .world import Life

METRICS = ("overall", "current_acc", "stale_rate", "misled_rate", "past_acc",
           "important_recall", "trivial_recall", "abstain_rate", "context_recall",
           "considered_f1", "volatility_acc", "mean_size")
SEPARATE = {"context", "considered", "volatility"}     # question types kept out of `overall`
LOWER_IS_BETTER = {"stale_rate", "misled_rate", "mean_size"}


class BudgetExceeded(RuntimeError):
    pass


def run_life(system: MemorySystem, life: Life, budget: Optional[int] = None,
             reader=None) -> List[dict]:
    """Returns one record per question: what was asked, answered, and the truth.

    budget: the most items the system may hold at any moment. Without a budget,
    storing everything is free and "what is worth keeping?" never has to be answered.
    Checked after every statement; going over it is an error, not a penalty.

    reader: if given (step 6), the system receives what the reader UNDERSTOOD from each
    sentence -- mistakes included -- instead of the tidy structured observation."""
    system.reset()
    if hasattr(system, "set_budget"):
        system.set_budget(budget)
    records = []
    obs = life.observations
    seen = reader.read_all(life) if reader is not None else [visible(o) for o in obs]
    i = 0
    for q in sorted(life.queries + life.context_queries + life.gist_queries,
                    key=lambda q: q.day):
        while i < len(obs) and obs[i].day <= q.day:
            system.advance(obs[i].day)
            system.observe(seen[i])
            i += 1
            if budget is not None and system.size() > budget:
                raise BudgetExceeded(f"{system.name} holds {system.size()} items "
                                     f"(budget {budget}) on day {obs[i - 1].day:.1f}")
        system.advance(q.day)
        records.append({"query": q, "answer": system.answer(visible_query(q)),
                        "size": system.size()})
    return records


def score_life(life: Life, records: List[dict]) -> Dict[str, float]:
    def wmean(pairs):
        pairs = list(pairs)
        if not pairs:
            return float("nan")
        w = np.array([p[1] for p in pairs], float)
        x = np.array([p[0] for p in pairs], float)
        return float((w * x).sum() / w.sum())

    cur, stale, misled, past, imp, triv, unk, overall = [], [], [], [], [], [], [], []
    ctx, cons, vol = [], [], []
    for r in records:
        q, a = r["query"], r["answer"]
        if q.qtype == "context":                 # separate scores, never in `overall`
            ctx.append((a is not None and a in q.accept, 1.0))
            continue
        if q.qtype == "considered":
            cons.append((_f1(a, q.accept), q.weight))
            continue
        if q.qtype == "volatility":
            vol.append((a == q.answer, q.weight))
            continue
        correct = a == q.answer
        overall.append((correct, q.weight))
        if q.qtype == "current":
            cur.append((correct, q.weight))
            earlier = {v for d, v in life.timelines[q.slot] if d <= q.day} - {q.answer}
            if earlier and _mentioned_before(life, q.slot, earlier, q.day):
                stale.append((a in earlier, q.weight))
            ever_true = {v for d, v in life.timelines[q.slot] if d <= q.day}
            misled.append((a is not None and a not in ever_true, q.weight))
        elif q.qtype == "past":
            past.append((correct, q.weight))
        elif q.qtype == "episode":
            sal = life.episodes[q.slot][2]
            (imp if sal >= 0.5 else triv).append((correct, 1.0))
        else:
            unk.append((a is None, 1.0))
    return {"overall": wmean(overall), "current_acc": wmean(cur), "stale_rate": wmean(stale),
            "misled_rate": wmean(misled), "past_acc": wmean(past),
            "important_recall": wmean(imp), "trivial_recall": wmean(triv),
            "abstain_rate": wmean(unk), "context_recall": wmean(ctx),
            "considered_f1": wmean(cons), "volatility_acc": wmean(vol),
            "mean_size": float(np.mean([r["size"] for r in records
                                        if r["query"].qtype not in SEPARATE])) if records else float("nan")}


def _f1(named, truth) -> float:
    """Overlap between two sets of values: 1 = identical, 0 = nothing in common."""
    if isinstance(named, str):
        named = {named}
    named, truth = set(named or ()), set(truth)
    if not named or not truth:
        return float(named == truth)
    hit = len(named & truth)
    if hit == 0:
        return 0.0
    precision, recall = hit / len(named), hit / len(truth)
    return 2 * precision * recall / (precision + recall)


def _mentioned_before(life, slot, values, day):
    """Only count staleness if an old value was actually said (otherwise it can't be 'stale')."""
    return any(o.slot == slot and o.value in values and o.kind in ("state", "change")
               and o.day <= day for o in life.observations)


@dataclass
class Result:
    system: str
    per_life: List[Dict[str, float]] = field(default_factory=list)

    def mean(self, m):
        return float(np.nanmean([r[m] for r in self.per_life]))

    def ci(self, m, level=0.95):
        x = np.array([r[m] for r in self.per_life], float)
        x = x[np.isfinite(x)]
        if len(x) < 2:
            return float("nan")
        return float(stats.t.ppf(0.5 + level / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def evaluate(systems: Sequence[MemorySystem], lives: Sequence[Life],
             budget: Optional[int] = None, reader=None) -> List[Result]:
    cache = {}
    results = []
    for s in systems:
        res = Result(s.name)
        for life in lives:
            if reader is not None and life.seed not in cache:
                cache[life.seed] = reader.read_all(life)        # read each life once
            rd = None if reader is None else _Cached(cache[life.seed])
            res.per_life.append(score_life(life, run_life(s, life, budget, rd)))
        results.append(res)
    return results


class _Cached:
    def __init__(self, seen):
        self.seen = seen

    def read_all(self, life):
        return self.seen


def paired_difference(a: Result, b: Result, metric: str) -> Dict[str, float]:
    """Is system A really better than B on `metric`? Compares them life-by-life on the
    same lives (a paired test), which is far more sensitive than comparing averages."""
    x = np.array([r[metric] for r in a.per_life], float)
    y = np.array([r[metric] for r in b.per_life], float)
    ok = np.isfinite(x) & np.isfinite(y)
    d = x[ok] - y[ok]
    if len(d) < 2 or np.all(d == 0):
        return {"diff": float(d.mean()) if len(d) else float("nan"), "p": 1.0}
    return {"diff": float(d.mean()), "p": float(stats.ttest_rel(x[ok], y[ok]).pvalue)}


def table(results: Sequence[Result], metrics: Sequence[str] = METRICS) -> str:
    w = max(12, max(len(r.system) for r in results) + 2)
    head = f"{'system':<{w}}" + "".join(f"{m:>18}" for m in metrics)
    lines = [head, "-" * len(head)]
    for r in results:
        cells = []
        for m in metrics:
            mu, ci = r.mean(m), r.ci(m)
            cells.append(f"{mu:>10.1f} ±{ci:<5.1f}" if m == "mean_size"
                         else f"{mu:>10.3f} ±{ci:<5.3f}")
        lines.append(f"{r.system:<{w}}" + "".join(f"{c:>18}" for c in cells))
    arrows = "  ".join(f"{m} {'↓' if m in LOWER_IS_BETTER else '↑'}" for m in metrics)
    lines.append(f"(± = 95% confidence interval over lives;  {arrows})")
    return "\n".join(lines)
