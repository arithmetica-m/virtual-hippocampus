"""
Week 1 checks: does each building block behave like its real counterpart, on its own?
(spec: docs/spec_virtual_brain.md, section 9, week 1). Writes results/brain_cells.md.

These checks compare against textbook physiology, not against any drug's memory effect.

    python scripts/brain_cell_checks.py
"""
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from ame.brain.cells import (Receptors, b2, excitatory, inhibitory, mV, ms, nA,  # noqa: E402
                             neurons)


def firing(current_na, r=Receptors(), dur=500):
    b2.start_scope()
    g = neurons(1, r)
    g.I_ext = current_na * nA
    sp = b2.SpikeMonitor(g)
    b2.run(dur * ms)
    t = np.array(sp.t / ms)
    return t


def psp(kind, hold_mv=None, r=Receptors(), w=1.0):
    """Peak change in voltage after one input spike, and its half-width. `hold_mv` holds the cell
    near that voltage with a steady current (to show the NMDA magnesium block)."""
    b2.start_scope()
    g = neurons(1, Receptors(), name="post")
    src = b2.SpikeGeneratorGroup(1, [0], [50] * ms)
    if kind == "gaba":
        s = inhibitory(src, g, r, i=0, j=0)
    else:
        s = excitatory(src, g, r, i=0, j=0, nmda_ratio=(0.0 if kind == "ampa" else 1.0))
        if kind == "nmda":
            s.ampa_scale = 0.0
        s.plastic = 0.0
    s.w = w
    if hold_mv is not None:                                     # steady current to sit near hold_mv
        dv = (hold_mv + 70.6) * mV
        g.I_ext = (30 * b2.nS + g.a_eff[0]) * dv            # leak + steady adaptation current
        g.w_ad = g.a_eff[0] * dv
        g.v = hold_mv * mV
    m = b2.StateMonitor(g, "v", record=0, dt=0.1 * ms)
    b2.run(300 * ms)
    v = np.array(m.v[0] / mV)
    t = np.array(m.t / ms)
    base = v[(t > 40) & (t < 50)].mean()
    dv = v - base
    k = np.argmax(np.abs(dv) * (t > 50))
    peak = dv[k]
    above = np.flatnonzero(np.abs(dv) >= abs(peak) / 2)
    half = (above[-1] - above[0]) * 0.1 if len(above) else 0.0
    return peak, half


def pairing(r=Receptors(), post_spikes=True, pre_spikes=True, n=30, gap_ms=10, learn="event", burst=1,
            k_post=None):
    """Classic LTP protocol: presynaptic spike, then a postsynaptic spike `gap_ms` later,
    repeated n times at 5 Hz. Returns the change in synaptic strength. `burst` > 1 makes the
    postsynaptic cell fire that many spikes 10 ms apart (Pike et al. 1999); `k_post` overrides the
    calcium per postsynaptic spike (the circuit's burst-dependent setting; fast rule only)."""
    b2.start_scope()
    g = neurons(1, Receptors(), name="post")
    t_pre = np.arange(n) * 200.0 + 100
    src = b2.SpikeGeneratorGroup(1, [0] * n if pre_spikes else [], (t_pre if pre_spikes else []) * ms)
    s = excitatory(src, g, r, i=0, j=0, learn=learn)
    s.w = 0.5
    if k_post is not None:
        s.namespace["k_post"] = k_post
    if post_spikes:                                             # brief strong current pulses make the post cell spike
        times = np.zeros(int((n * 200 + 300) * 10))
        for t0 in t_pre + gap_ms:
            for j in range(burst):
                times[int((t0 + 10 * j) * 10):int((t0 + 10 * j + 3) * 10)] = 5.0
        g.namespace["drive"] = b2.TimedArray(times * nA, dt=0.1 * ms)
        g.run_regularly("I_ext = drive(t)", dt=0.1 * ms)
    b2.run((n * 200 + 300) * ms)
    return float(s.w_plastic[0])


def circuit_k_post():
    """k_post of the circuit setting in use (the recalibrated one if present)."""
    import json
    path = os.path.join(ROOT, "results", "brain_calibration_sleep.json")
    if os.path.exists(path):
        with open(path) as f:
            k = json.load(f)[0]["kw"].get("k_post", -1.0)
        if k >= 0:
            return float(k)
    return 0.8


def main():
    rows = []

    def check(name, ok, detail):
        rows.append((name, "pass" if ok else "FAIL", detail))
        print(("PASS " if ok else "FAIL ") + name + ": " + detail)

    # 1. neuron: no firing below threshold, rate rises with current, adaptation
    rates = {c: len(firing(c)) * 2 for c in (0.2, 0.4, 0.6, 0.8, 1.0)}
    t = firing(0.8, Receptors(ach=0.1))      # adaptation is measured with acetylcholine low, as in a slice
    isi = np.diff(t)
    check("N1 firing rises with input", rates[0.2] == 0 and all(np.diff(list(rates.values())[1:]) > 0),
          f"rates (Hz) at 0.2-1.0 nA: {list(rates.values())}")
    check("N2 spike-frequency adaptation", len(isi) > 3 and isi[-1] > 1.5 * isi[0],
          f"first interval {isi[0]:.1f} ms, last {isi[-1]:.1f} ms")

    # 2. acetylcholine (muscarinic) reduces adaptation -> more spikes; blocking receptors undoes it
    low = len(firing(0.6, Receptors(ach=0.1)))
    high = len(firing(0.6, Receptors(ach=1.0)))
    blocked = len(firing(0.6, Receptors(ach=1.0, muscarinic=0.1)))
    check("N3 acetylcholine raises excitability (M-current)", high > low and blocked < high,
          f"spikes in 0.5 s: low ACh {low}, normal ACh {high}, ACh with receptors blocked {blocked}")

    # 3. Mg block of NMDA (Jahr & Stevens 1990)
    B = lambda v: 1 / (1 + np.exp(-0.062 * v) * (1.0 / 3.57))   # noqa: E731
    check("R1 NMDA magnesium block", B(-70) < 0.06 and 0.3 < B(-30) < 0.45 and B(0) > 0.75,
          f"open fraction at -70/-30/0 mV: {B(-70):.3f} / {B(-30):.2f} / {B(0):.2f}")

    # 4. synaptic potentials
    a_peak, a_half = psp("ampa", w=1.0)
    n_peak, n_half = psp("nmda", w=1.0)
    check("R2 AMPA potential is fast", a_peak > 0 and a_half < 30,
          f"peak {a_peak:.2f} mV, half-width {a_half:.1f} ms")
    check("R3 NMDA potential is slow", n_half > 2 * a_half,
          f"NMDA half-width {n_half:.1f} ms vs AMPA {a_half:.1f} ms")
    g_peak, _ = psp("gaba", hold_mv=-55, w=2.0)
    g2_peak, _ = psp("gaba", hold_mv=-55, w=2.0, r=Receptors(gaba_a=2.0))
    check("R4 GABA-A inhibits; stronger GABA-A inhibits more", g_peak < 0 and g2_peak < g_peak,
          f"potential at -55 mV: normal {g_peak:.2f} mV, GABA-A x2 {g2_peak:.2f} mV")

    # 5. learning: needs pre AND post activity, and NMDA. Checked for the exact (clock) rule and
    #    for the fast (event) rule the circuit uses; the two must agree.
    res = {}
    for kind in ("clock", "event"):
        res[kind] = dict(paired=pairing(learn=kind), pre_only=pairing(post_spikes=False, learn=kind),
                         post_only=pairing(pre_spikes=False, learn=kind),
                         blocked=pairing(r=Receptors(nmda=0.0), learn=kind),
                         reverse=pairing(gap_ms=-10, learn=kind))
    for kind, tag in (("clock", "exact rule"), ("event", "fast rule")):
        x = res[kind]
        check(f"P1 pairing potentiates the synapse ({tag})", x["paired"] > 0.05, f"change {x['paired']:+.3f}")
        check(f"P2 one side alone does not potentiate ({tag})", x["pre_only"] <= 0.01 and x["post_only"] <= 0.01,
              f"pre only {x['pre_only']:+.3f}, post only {x['post_only']:+.3f}")
        check(f"P3 blocking NMDA prevents potentiation ({tag})", x["blocked"] <= 0.01, f"change {x['blocked']:+.3f}")
        check(f"P4 timing matters: post-before-pre depresses ({tag}; Bi & Poo 1998)",
              x["reverse"] < 0 < x["paired"],
              f"pre->post {x['paired']:+.3f}, post->pre {x['reverse']:+.3f} (emerges from the calcium rule)")
    same = all(np.sign(round(res["clock"][k], 2)) == np.sign(round(res["event"][k], 2)) for k in res["clock"])
    check("P5 fast rule agrees with exact rule on every protocol", same,
          "; ".join(f"{k}: {res['clock'][k]:+.2f} vs {res['event'][k]:+.2f}" for k in res["clock"]))

    # 6. burst-dependent learning at the circuit's setting (change log 2026-11-13, finding 4).
    #    In CA1/CA3 slices single pre/post spike pairs give little or no LTP; postsynaptic bursts
    #    are needed (Pike et al. 1999; Wittenberg & Wang 2006). The circuit lowers k_post so that
    #    one postsynaptic spike no longer reaches the potentiation threshold. Fast rule only: the
    #    exact rule has no k_post, so P5's agreement is checked at the default setting above.
    kp = circuit_k_post()
    b = {n: pairing(k_post=kp, burst=n) for n in (1, 2, 3)}
    check(f"P6 circuit setting (k_post {kp:.2f}): single spikes do not potentiate, bursts do",
          b[1] <= 0.01 and b[3] > 0.05 and b[1] < b[2] < b[3],
          f"1 spike {b[1]:+.3f}, 2 spikes {b[2]:+.3f}, 3-spike burst {b[3]:+.3f}")
    pre = pairing(k_post=kp, post_spikes=False)
    post = pairing(k_post=kp, pre_spikes=False, burst=3)
    blk = pairing(k_post=kp, burst=3, r=Receptors(nmda=0.0))
    rev = pairing(k_post=kp, burst=3, gap_ms=-30)
    check("P7 circuit setting: burst potentiation still needs both sides, NMDA, and pre-before-post",
          max(pre, post, blk, rev) <= 0.01,
          f"pre only {pre:+.3f}, post burst only {post:+.3f}, NMDA blocked {blk:+.3f}, burst before pre {rev:+.3f}")

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "brain_cells.md"), "w", encoding="utf-8") as f:
        f.write("# Virtual brain, week 1: building-block checks\n\n"
                "Each block on its own, compared with textbook physiology (not with any drug's "
                "memory effect). Produced by scripts/brain_cell_checks.py.\n\n"
                "| check | result | numbers |\n|---|---|---|\n")
        for r in rows:
            f.write(f"| {r[0]} | {r[1]} | {r[2]} |\n")


if __name__ == "__main__":
    main()
