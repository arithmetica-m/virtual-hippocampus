"""
Does a new memory displace an old one because it resembles the target, or because it resembles the
target's rival?

results/interference.md showed that memories learned later capture 44% of wrong recalls, up from a
measured 5%. It could not say why. Its most surprising feature was that the effect ran *backwards*
across similarity: the rise was smallest where the target's own partner was most similar, as though
the closest rival absorbed the wrong answers and so shielded the target. That produced a hypothesis
after the fact, and this is a pre-registered test of it on fresh circuits.

Three arms, differing only in what the new memories resemble:

    A unrelated    the second list is built independently, as in the completion map
    B like_target  each new memory is built similar to the memory under test
    C like_rival   each new memory is built similar to that memory's existing partner

A design trap worth recording, found while writing this and not after running it: "similar to the
target's rival", applied to all twelve targets, produces the *same set of patterns* as "similar to
the target", because partnering is symmetric. The contrast only exists per target. So within each
pair one member is the memory under test and the other is its rival; only the first is recalled and
scored, and the second is stored to compete. Six memories are tested per circuit, one per overlap.

The prediction, fixed before the run. If displacement is driven by resemblance to the target, arm B
shows the larger rise in new-memory capture. If it is driven by resemblance to the competitor - the
shielding account the earlier analysis suggested - arm C does. Either outcome is informative and
the rule does not move afterwards.

Rules, fixed here before any counted simulation:
  * 20 circuits, 261-280, and six cue fractions. **Also changed after the check**: the plan said
    12 circuits and four cues. By the check's own numbers arms B and C sit about one percentage
    point apart on the primary measure, which 12 circuits cannot resolve, so the counted run buys
    power rather than reporting an underpowered null. Increasing power cannot select an outcome,
    the check ran only on training circuits 21 and 22, and both changes are recorded here before
    the first counted simulation. Protocol check first on 21 and 22
  * normal inhibition throughout: this asks about similarity structure, not about damage
  * every arm run with learning on and with learning off, and every number below is the difference
  * primary measure: second-list intrusions as a share of *all* recalls, after the second list
    minus before it, with the learning-off arm subtracted. An arm shows displacement if that rise
    clears 2 SE over circuits. **Changed after the protocol check, before the counted run.** The
    rule first named the share of *wrong* recalls, which is a ratio whose denominator is only
    10-20 recalls per circuit and smaller still with learning off; the check produced two infinite
    standard errors and a corrected value of +53.8% +/- 41.0%, so no verdict could rest on it. A
    share of all recalls has a denominator fixed by the design and identical in both arms. The
    share-of-wrong version is still reported, as a secondary measure, with its instability stated
  * the hypothesis test is the paired B-vs-C difference across circuits, which must clear 2 SE
  * secondary: the change in the target's own completeness, and whether wrong recalls are blends
    or outright intrusions, reported per arm
  * new-memory similarity is fixed at NEW_OVERLAP for both B and C, so the arms differ only in
    which old memory the new one resembles, never in how similar it is

    python scripts/interference_similarity.py --check     protocol check on 21 and 22
    python scripts/interference_similarity.py --run       the counted run
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
RESULTS = os.path.join(ROOT, "results")

SEEDS = list(range(261, 281))
CHECK_SEEDS = (21, 22)
OVERLAPS = (0.1, 0.25, 0.4, 0.55, 0.7, 0.85)   # one pair per overlap: 12 stored, 6 tested
CUES = (0.2, 0.3, 0.45, 0.6, 0.75, 0.9)
NEW_OVERLAP = 0.55                             # how similar a new memory is, in both B and C
REST_MS = 15000.0
K_PATTERN = 20
T_MARGIN = 0.05
T_FLOOR = 0.05
ARMS = ("unrelated", "like_target", "like_rival")
OUTCOMES = ("correct", "blend", "wrong", "nothing")
CODE = ["ame/brain", "scripts/interference_similarity.py", "results/frozen_setting.json"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def build_targets(rng, n_ec):
    """6 pairs, one per overlap. Index 2i is the memory under test, 2i+1 is its rival."""
    from ame.brain.circuit import make_patterns, similar_to
    pats, meta = [], []
    for ov in OVERLAPS:
        a = make_patterns(1, n_ec, K_PATTERN, rng)[0]
        b = similar_to(a, n_ec, ov, rng)
        i = len(pats)
        pats += [a, b]
        meta += [dict(overlap=ov, partner=i + 1, tested=True),
                 dict(overlap=ov, partner=i, tested=False)]
    return pats, meta


def build_second(arm, targets, rng, n_ec):
    """Six new memories, one per pair, matched in number and in similarity across the arms."""
    from ame.brain.circuit import make_patterns, similar_to
    if arm == "unrelated":
        return list(make_patterns(len(OVERLAPS), n_ec, K_PATTERN, rng))
    out = []
    for i in range(0, len(targets), 2):
        anchor = targets[i] if arm == "like_target" else targets[i + 1]
        out.append(similar_to(anchor, n_ec, NEW_OVERLAP, rng))
    return out


def classify(own, other, flat):
    if flat or max(own, other) < T_FLOOR:
        return "nothing"
    if own - other >= T_MARGIN:
        return "correct"
    if other - own >= T_MARGIN:
        return "wrong"
    return "blend"


def run(task):
    """One copy. task = (seed, arm, learning on)."""
    seed, arm, learn_on = task
    t0 = time.time()
    import brian2 as b2
    from ame.brain.circuit import Hippocampus, Layout, corr
    from ame.brain.measure import Inhibition, learn, recall_quick
    with open(os.path.join(RESULTS, "frozen_setting.json")) as f:
        L = Layout(**json.load(f)["kw"])
    h = Hippocampus(L, seed=seed)
    Inhibition(h).set()                            # normal inhibition everywhere in this experiment
    rng = np.random.default_rng(seed)
    targets, meta = build_targets(rng, L.n_ec)
    extra = build_second(arm, targets, rng, L.n_ec)
    allpats = list(targets) + list(extra)
    n_old = len(targets)
    tested = [k for k in range(n_old) if meta[k]["tested"]]
    cues = {(k, f): rng.choice(p, int(round(f * K_PATTERN)), replace=False)
            for k, p in enumerate(targets) for f in CUES}
    order1, order2 = rng.permutation(n_old), rng.permutation(len(extra))

    def noise(step):
        b2.seed(7_000_000 + 1000 * seed + step)

    h.net.store("start")
    h.can_learn = False
    codes = []
    for k, p in enumerate(allpats):                # codes from the untrained circuit, then undone
        h.net.restore("start")
        noise(100 + k)
        codes.append(learn(h, p)[0])
    code_id = hashlib.sha256(np.concatenate(codes).astype("<f8").tobytes()).hexdigest()[:16]

    h.net.restore("start")
    noise(0)
    h.can_learn = learn_on

    def learn_list(pats, order):
        for k in order:
            learn(h, pats[k])

    def probe(tag, step0):
        rows = []
        noise(step0)
        h.rest(REST_MS)
        h.net.store("rested")
        for k in tested:
            for f in CUES:
                h.net.restore("rested")
                noise(step0 + 1 + k * len(CUES) + CUES.index(f))
                out, act = recall_quick(h, cues[(k, f)])
                out = np.array(out)
                cs = np.array([corr(out, c) for c in codes])
                own = float(cs[k])
                who = int(next(i for i in np.argsort(cs)[::-1] if i != k))
                rows.append(dict(pass_=tag, k=k, cue=f, overlap=meta[k]["overlap"],
                                 own=own, other=float(cs[who]), other_k=who,
                                 other_is_new=bool(who >= n_old),
                                 other_is_partner=bool(who == meta[k]["partner"]),
                                 partner=float(cs[meta[k]["partner"]]),
                                 flat=bool(out.std() == 0),
                                 ca3_hz=float(act["ca3"]["hz"])))
        return rows

    learn_list(targets, order1)
    rows = probe("before", 1000)
    learn_list(extra, order2)
    rows += probe("after", 5000)
    return dict(rows=rows, code_id=code_id, n_old=n_old, n_new=len(extra),
                minutes=(time.time() - t0) / 60.0)


def job(task):
    return task, run(task)


def simulate(tasks, path, commit):
    done = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if d["commit"] != commit:
                    sys.exit(f"{path} holds results from commit {d['commit']}, code is now "
                             f"{commit}. Return to that version; don't mix them.")
                done[tuple(d["task"])] = d["r"]
    todo = [t for t in tasks if t not in done]
    print(f"{len(tasks)} simulations, {len(tasks) - len(todo)} already done, {len(todo)} to run",
          flush=True)
    if todo:
        with Pool(12) as pool, open(path, "a", encoding="utf-8") as out:
            out.write("\n")
            for n, (task, r) in enumerate(pool.imap_unordered(job, todo, chunksize=1), 1):
                out.write(json.dumps(dict(task=list(task), commit=commit, r=r)) + "\n")
                out.flush()
                done[tuple(task)] = r
                if n % 6 == 0 or n == len(todo):
                    print(f"  {n}/{len(todo)} done", flush=True)
    return done


def main():
    checking = "--check" in sys.argv
    if not checking and git("status", "--porcelain", "--", *CODE):
        sys.exit("Commit the model, this script and the frozen setting before the counted run.")
    commit = git("rev-parse", "--short", "HEAD")
    seeds = list(CHECK_SEEDS) if checking else SEEDS
    tasks = [(s, a, on) for a in ARMS for on in (True, False) for s in seeds]
    name = "interference_similarity_check" if checking else "interference_similarity"
    print(f"{'protocol check' if checking else 'counted run'}: {len(ARMS)} arms x "
          f"{len(seeds)} circuits x 2 learning states", flush=True)
    R = simulate(tasks, os.path.join(RESULTS, f"{name}_progress.jsonl"), commit)
    with open(os.path.join(RESULTS, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump({"|".join(map(str, k)): v for k, v in R.items()}, f)
    print(f"wrote results/{name}.json")


if __name__ == "__main__":
    main()
