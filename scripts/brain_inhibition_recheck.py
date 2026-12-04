# Independent recalculation of results/inhibition.md from the saved progress file.
# Does not import the experiment's script or use analyse(). Parts marked EXTRA are not scored.
import json, statistics as st
from collections import Counter

rows = [json.loads(l) for l in open('results/inhibition_progress.jsonl', encoding='utf-8') if l.strip()]
S, L, SITES = list(range(141, 153)), [.1, .3, .5, .7, .9], ('dg', 'ca3')
keys = [tuple(d['task']) for d in rows]
plan = {(s, 'normal', 0.0, on) for s in S for on in (True, False)} | \
       {(s, g, x, on) for s in S for g in SITES for x in L for on in (True, False)}
print('results', len(rows), '| unique', len(set(keys)), '| planned set', set(keys) == plan,
      '| commits', dict(Counter(d['commit'] for d in rows)))
R = {(s, g, x, bool(on)): d['r'] for (s, g, x, on), d in zip(keys, rows)}
off_changed = sum(abs(r['up']) + abs(r['down']) > 0 for k, r in R.items() if not k[3])
print('learning-off copies that changed a connection:', off_changed, 'of', sum(not k[3] for k in R))
print('same codes in every copy of a circuit:', all(len({r['code_id'] for k, r in R.items() if k[0] == s}) == 1 for s in S))

T = lambda s, g, x, on, f, t='none': R[(s, g, x, on)]['tests'][t][f]
N = lambda s, on, f, t='none': T(s, 'normal', 0.0, on, f, t)


def m(a):
    a = list(a); return st.mean(a), st.stdev(a) / len(a) ** .5


def sg(v): return -1 if v[0] < -2 * v[1] else (1 if v[0] > 2 * v[1] else 0)
def f(v): return f"{v[0]:+.3f}±{v[1]:.3f}" + {-1: 'v', 0: ' ', 1: '^'}[sg(v)]
def hz(g, x, on, t, field='ca3_hz', ref='none'):
    return st.mean(T(s, g, x, on, field, t) for s in S) / st.mean(N(s, True, field, ref) for s in S)


g0 = {s: N(s, True, 'own') - N(s, False, 'own') for s in S}
print('normal gain', f(m(g0.values())), '| normal pair margin', f(m(N(s, True, 'pair_margin') for s in S)))


def verdict(signs):
    lo, hi = sum(x < 0 for x in signs), sum(x > 0 for x in signs)
    return ('DOWN' if lo >= 3 else 'UP' if hi >= 3 else 'none') + f' ({lo} down, {hi} up)'


for g in SITES:
    print(f'\n== {g.upper()} ==')
    out = {q: [] for q in ('q1', 'q2', 'q3', 'q4')}
    for x in L:
        lk = [m(T(s, g, x, False, k) - N(s, False, k) for s in S) for k in ('own_d', 'own_s')]
        clean = all(abs(a) + 2 * b <= .02 for a, b in lk)
        q1 = m((T(s, g, x, True, 'own', 'same') - T(s, g, x, False, 'own', 'same')) - g0[s] for s in S)
        q2 = m((T(s, g, x, True, 'own') - T(s, g, x, False, 'own')) - g0[s] for s in S)
        t = f'{g}@{x}'
        q3 = m((N(s, True, 'own', t) - N(s, False, 'own', t)) - g0[s] for s in S)
        q4 = m(T(s, g, x, True, 'pair_margin', 'same') - N(s, True, 'pair_margin') for s in S)
        both_hz, rec_hz = hz(g, x, True, 'same'), st.mean(N(s, True, 'ca3_hz', t) for s in S) / st.mean(N(s, True, 'ca3_hz') for s in S)
        lrn_hz = st.mean(R[(s, g, x, True)]['learn_ca3_hz'] for s in S) / st.mean(R[(s, 'normal', 0.0, True)]['learn_ca3_hz'] for s in S)
        # EXTRA: the same confusion measure with learning OFF (weak at recall on an untrained circuit)
        x4 = m(T(s, g, x, False, 'pair_margin', 'same') - N(s, False, 'pair_margin') for s in S)
        n4 = sum(T(s, g, x, True, 'pair_margin', 'same') < N(s, True, 'pair_margin') for s in S)
        for q, v in (('q1', q1), ('q2', q2), ('q4', q4)):
            if clean: out[q].append((x, sg(v)))
        out['q3'].append((x, sg(q3)))
        print(f'{x}: clean {clean} | Q1 {f(q1)} | Q2 {f(q2)} | Q3 {f(q3)} | Q4 {f(q4)} ({n4}/12 circuits lower)'
              f' | CA3 Hz both {both_hz:.2f}x, learning {lrn_hz:.2f}x, recall-only {rec_hz:.2f}x'
              f' | EXTRA Q4 with learning off {f(x4)}')
    hi = {x: (hz(g, x, True, 'same') > 2, st.mean(R[(s, g, x, True)]['learn_ca3_hz'] for s in S) /
              st.mean(R[(s, 'normal', 0.0, True)]['learn_ca3_hz'] for s in S) > 2) for x in L}
    for q, v in out.items():
        counted = [x for x, s_ in v if s_ != 0]
        nhigh = sum(hi[x][0] for x in counted) if q in ('q1', 'q4') else \
            sum(hi[x][1] for x in counted) if q == 'q2' else 0
        print(f'  {q}: {verdict([s_ for _, s_ in v])}, levels beyond 2 SE {counted}, HIGH among them {nhigh}')
