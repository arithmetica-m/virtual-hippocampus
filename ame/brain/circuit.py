"""
The hippocampus circuit (spec section 5; week 2 = EC, DG and CA3).

    EC (input) ──► DG (sparse, strong inhibition) ──► CA3 (mossy fibres: few, strong)
       └──────────── direct path (learns) ───────────►  CA3 ⟲ (recurrent links, learn)

- A memory is a group of EC cells firing together.
- DG turns it into a sparse code (pattern separation), and its strong mossy-fibre synapses
  force a CA3 pattern while learning (Treves & Rolls 1992).
- CA3 cells that fire together strengthen their recurrent links, and the direct EC→CA3 links
  onto them, by the NMDA-calcium rule (cells.py). Nothing else learns.
- Acetylcholine sets the mode (Hasselmo 1999, 2006): high while learning, which turns down CA3
  recurrent release so old memories don't interfere; lower while recalling, so the recurrent
  links can complete a pattern from a partial cue. Blocking muscarinic receptors removes that
  suppression automatically, because release depends on the same muscarinic drive.

Drugs only change `Receptors`; `apply()` pushes them into every synapse and neuron.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from .cells import (Receptors, b2, excitatory, inhibitory, ms, muscarinic_drive, nS, neurons,
                    set_acetylcholine)

Hz = b2.Hz

ACH_RELEASE_CUT = 0.8      # full muscarinic drive cuts CA3 recurrent release by 80% (Hasselmo 1999: 50–90%)


@dataclass
class Layout:
    n_ec: int = 200
    n_dg: int = 600
    n_ca3: int = 400
    n_dg_inh: int = 60
    n_ca3_inh: int = 60
    p_ec_dg: float = 0.2
    p_dg_ca3: float = 0.05
    p_ec_ca3: float = 0.2
    p_rec: float = 0.1
    p_to_inh: float = 0.3
    p_from_inh: float = 0.5
    # synaptic strengths (nS per unit weight); calibrated without drugs (spec 7.1)
    g_ec_dg: float = 2.0
    g_dg_ca3: float = 12.0
    g_ec_ca3: float = 1.0
    g_rec: float = 1.0
    g_to_inh: float = 2.0
    g_ec_inh: float = 4.0
    g_to_inh_ca3: float = -1.0   # CA3 -> its interneurons; -1 means same as g_to_inh
    g_inh_dg: float = 4.0
    g_inh_ca3: float = 4.0
    w0_plastic: float = 0.2      # starting strength of learning synapses (EC -> CA3)
    w0_rec: float = 0.2          # starting strength of CA3 recurrent synapses
    eta_rec: float = 2.0         # learning speed of CA3 recurrent synapses (one-shot learning needs it high)
    eta_ec: float = 2.0          # learning speed of EC -> CA3 synapses
    b_ahp: float = 0.0           # slow fatigue current per spike (nA), acts when acetylcholine is low
    k_post: float = -1.0         # calcium per postsynaptic spike through open NMDA; -1 = default in cells.py
    rate_on: float = 40.0        # Hz, EC cells in the pattern
    rate_off: float = 1.0        # Hz, background
    theta_hz: float = 8.0        # awake theta rhythm (Buzsaki 2002)
    theta_depth: float = 0.0     # 0 = off, 1 = input fully modulated by theta
    learn_ms: float = 200.0
    rest_ms: float = 150.0
    test_ms: float = 200.0
    ach_learn: float = 1.0
    ach_recall: float = 0.3
    use_dg: bool = True
    # C2 control only (spec change log 2026-11-24). With use_dg False and dg_bypass > 0, CA3
    # gets mossy-like input straight from EC instead: same number of inputs per CA3 cell, same
    # facilitation, strength g_dg_ca3 x dg_bypass. CA3 is driven as strongly as with DG, but
    # without DG's re-coding step, so the comparison isolates pattern separation.
    dg_bypass: float = 0.0
    fixed_in: bool = False       # equal number of inputs per cell (homeostasis); removes hub cells
    # deep sleep (week 3): acetylcholine falls, so CA3 recurrent transmission is released from
    # suppression; dentate input is nearly absent and spontaneous activity seeds ripples
    ach_sleep: float = 0.05
    spont_hz: float = 20.0       # background excitation reaching each CA3 cell during sleep
    g_spont: float = 1.0
    # signal travel times (ms). CA3 recurrent collaterals are long and slow; the local loop
    # through interneurons is short and fast, so inhibition can catch a spreading burst.
    d_rec: float = 0.0           # CA3 -> CA3
    d_to_inh: float = 0.0        # principal cell -> its interneurons
    d_inh: float = 0.0           # interneuron -> principal cells
    d_mossy: float = 0.0         # DG -> CA3
    sleep_ec_hz: float = 0.1     # EC is near-silent during slow-wave sleep
    p_mossy_i: float = 0.0
    g_mossy_i: float = 4.0
    f_mossy: float = 1.0         # mossy-fibre facilitation per spike (Salin et al. 1996)
    # neocortex (week 3). 0 cells = no cortex. The cortex sees every experience directly (EC ->
    # cortex, fixed), is reactivated by the hippocampus through fast-learning "index" links
    # (CA3 -> cortex; Teyler & DiScenna 1986), and has its own recurrent links that learn slowly
    # (McClelland, McNaughton & O'Reilly 1995).
    n_ctx: int = 0
    n_ctx_inh: int = 60
    p_ec_ctx: float = 0.2
    p_idx: float = 0.1
    p_ctx_rec: float = 0.1
    g_ec_ctx: float = 6.0
    g_ec_ctxi: float = 1.5
    g_ctx_to_inh: float = 4.0
    g_inh_ctx: float = 20.0
    g_idx: float = 4.0
    g_ctx_rec: float = 6.0
    w0_idx: float = 0.03
    w0_ctx: float = 0.03
    eta_idx: float = 15.0        # hippocampus -> cortex index links learn in one shot, like the hippocampus
    eta_ctx: float = 1.0         # cortex -> cortex links learn slowly
    # In deep sleep the cortex is in an "up state" much of the time: its cells sit close to
    # threshold, and hippocampal ripples arrive during these windows (Sirota et al. 2003;
    # Staresina et al. 2015). Modelled as background excitation onto cortical cells in sleep.
    g_spont_ctx: float = 0.0
    # Acetylcholine gates hippocampal learning: muscarinic activation facilitates LTP (Huerta &
    # Lisman 1993), and in deep sleep, with acetylcholine low, the hippocampus replays without
    # re-encoding (Hasselmo 1999). ach_ltp is the share of hippocampal learning speed that needs
    # muscarinic drive (0 = no gating). The slow cortical links are not gated.
    ach_ltp: float = 0.0
    k_post_ctx: float = -1.0     # cortex -> cortex learning rule; -1 = same as k_post
    # NMDA share of cortical recurrent synapses. Clustered input onto neocortical pyramidal
    # dendrites triggers NMDA spikes/plateaus that turn one input volley into a burst (Schiller
    # et al. 2000; Major, Larkum & Schiller 2013). -1 = same as the rest of the circuit (0.3).
    nmda_ctx: float = -1.0


def _pairs(n_pre: int, n_post: int, p: float, rng: np.random.Generator, no_self: bool = False,
           fixed_in: bool = False):
    """Random connections with probability p, as index arrays. With fixed_in, every receiving
    cell gets exactly the same number of inputs (round(p * n_pre)), chosen at random: neurons
    regulate their total input (homeostatic scaling; Turrigiano 2008), and without this a few
    over-connected "hub" cells fire in every memory and make unrelated memories look alike."""
    if not fixed_in:
        m = rng.random((n_pre, n_post)) < p
        if no_self:
            np.fill_diagonal(m, False)
        i, j = np.nonzero(m)
        return i, j
    k = int(round(p * n_pre))
    if k <= 0:
        return np.array([], int), np.array([], int)
    I, J = [], []
    for post in range(n_post):
        pool = np.delete(np.arange(n_pre), post) if (no_self and post < n_pre) else n_pre
        I.append(rng.choice(pool, k, replace=False))
        J.append(np.full(k, post))
    return np.concatenate(I), np.concatenate(J)


class Hippocampus:
    """All cells live in ONE neuron population and all connections in five tables (fixed input,
    learning input, fixed internal, learning recurrent, inhibitory). The simulator's cost is mostly
    per object per time step, so this is several times faster than one object per pathway, and
    it changes nothing in the equations."""

    def __init__(self, layout: Layout = Layout(), receptors: Receptors = Receptors(), seed: int = 0):
        self.L, self.r = layout, replace(receptors)
        b2.start_scope()
        b2.seed(seed)
        np.random.seed(seed)
        rng = np.random.default_rng(seed)
        L, r = self.L, self.r
        o = {}
        n = 0
        ctx = L.n_ctx > 0
        for k, size in (("dg", L.n_dg), ("ca3", L.n_ca3), ("dg_i", L.n_dg_inh), ("ca3_i", L.n_ca3_inh),
                        ("ctx", L.n_ctx), ("ctx_i", L.n_ctx_inh if ctx else 0)):
            o[k] = (n, n + size)
            n += size
        self.off = o
        # the cortex is wired from its own random stream, so adding it leaves the wiring of the
        # hippocampus for a given seed exactly as it was
        rng_c = np.random.default_rng(seed + 100003)
        # EC input, modulated by the awake theta rhythm (~8 Hz): EC layer II cells fire locked to
        # theta, so input arrives in bursts. Mean rate is unchanged; depth 0 = no rhythm.
        self.ec = b2.NeuronGroup(L.n_ec, "rate : Hz\ntheta_depth : 1 (shared)",
                                 threshold="rand() < rate * (1 + theta_depth * cos(2 * pi * theta_hz * t)) * dt",
                                 namespace=dict(theta_hz=L.theta_hz * Hz), name="ec")
        self.ec.theta_depth = L.theta_depth
        self.cells = neurons(n, r, name="cells")
        self.dg, self.ca3 = self.cells[o["dg"][0]:o["dg"][1]], self.cells[o["ca3"][0]:o["ca3"][1]]
        self.dg_i, self.ca3_i = self.cells[o["dg_i"][0]:o["dg_i"][1]], self.cells[o["ca3_i"][0]:o["ca3_i"][1]]
        self.ctx = self.cells[o["ctx"][0]:o["ctx"][1]] if ctx else None
        inter = np.zeros(n, bool)
        for k in ("dg_i", "ca3_i", "ctx_i"):
            inter[o[k][0]:o[k][1]] = True
        self.cells.a_eff[np.flatnonzero(inter)] = 0 * nS                               # fast-spiking interneurons don't adapt
        self.cells.b_eff[np.flatnonzero(inter)] = 0 * b2.nA
        self.cells.b_ahp0[np.flatnonzero(~inter)] = L.b_ahp * b2.nA                   # principal cells only

        def build(paths, _unused=None, ctx_paths=()):
            """paths: (name, pre offset, n_pre, post area, p, g, facilitation) -> concatenated arrays.
            ctx_paths are added only when there is a cortex, and use the cortex's random stream."""
            I, J, G, F, tag = [], [], [], [], []
            todo = [(q, rng) for q in paths] + ([(q, rng_c) for q in ctx_paths] if ctx else [])
            for (name, pre0, npre, post, p, g, f), r_ in todo:
                i, j = _pairs(npre, o[post][1] - o[post][0], p, r_, no_self=(name in ("rec", "ctx_rec")),
                              fixed_in=L.fixed_in)
                I.append(i + pre0); J.append(j + o[post][0]); G.append(np.full(len(i), g))
                F.append(np.full(len(i), f)); tag += [name] * len(i)
            return np.concatenate(I), np.concatenate(J), np.concatenate(G), np.concatenate(F), np.array(tag)

        S, self.tags = {}, {}
        # 1. EC -> DG and DG interneurons (fixed; feedforward inhibition)
        i, j, g, f, t = build([("ec_dg", 0, L.n_ec, "dg", L.p_ec_dg, L.g_ec_dg, 0),
                               ("ec_dgi", 0, L.n_ec, "dg_i", L.p_to_inh, L.g_ec_inh, 0)], L.n_ec,
                              [("ec_ctx", 0, L.n_ec, "ctx", L.p_ec_ctx, L.g_ec_ctx, 0),
                               ("ec_ctxi", 0, L.n_ec, "ctx_i", L.p_to_inh, L.g_ec_ctxi, 0)])
        S["ec_fixed"] = excitatory(self.ec, self.cells, r, learn=False, name="ec_fixed", i=i, j=j)
        S["ec_fixed"].g_unit, S["ec_fixed"].f_inc = g * nS, f
        # 2. EC -> CA3 direct path (learns)
        i, j, g, f, t = build([("ec_ca3", 0, L.n_ec, "ca3", L.p_ec_ca3, L.g_ec_ca3, 0)], L.n_ec)
        S["ec_ca3"] = excitatory(self.ec, self.cells, r, learn="event", name="ec_ca3", i=i, j=j)
        S["ec_ca3"].g_unit = g * nS
        S["ec_ca3"].namespace["eta"] = L.eta_ec
        # 3. internal fixed excitation: DG -> its interneurons, DG -> CA3 (mossy, facilitating), CA3 -> its interneurons
        dg0, ca30 = o["dg"][0], o["ca3"][0]
        i, j, g, f, t = build([("dg_dgi", dg0, L.n_dg, "dg_i", L.p_to_inh, L.g_to_inh, 0),
                               ("mossy", dg0, L.n_dg, "ca3", L.p_dg_ca3, L.g_dg_ca3, L.f_mossy),
                               # mossy fibres contact ~10x more interneurons than pyramidal cells:
                               # strong feedforward inhibition that keeps CA3 codes sparse (Acsady et al. 1998)
                               ("mossy_i", dg0, L.n_dg, "ca3_i", L.p_mossy_i, L.g_mossy_i, L.f_mossy),
                               ("ca3_ca3i", ca30, L.n_ca3, "ca3_i", L.p_to_inh,
                                L.g_to_inh if L.g_to_inh_ca3 < 0 else L.g_to_inh_ca3, 0)], None,
                              [("ctx_ctxi", o["ctx"][0], L.n_ctx, "ctx_i", L.p_to_inh, L.g_ctx_to_inh, 0)])
        S["fixed"] = excitatory(self.cells, self.cells, r, learn=False, name="fixed", i=i, j=j)
        S["fixed"].g_unit, S["fixed"].f_inc = g * nS, f
        self.tags["fixed"] = t
        S["fixed"].delay = np.where(t == "mossy", L.d_mossy, L.d_to_inh) * ms
        # 4. CA3 recurrent (learns)
        i, j, g, f, t = build([("rec", ca30, L.n_ca3, "ca3", L.p_rec, L.g_rec, 0)], None)
        S["rec"] = excitatory(self.cells, self.cells, r, learn="event", name="rec", i=i, j=j)
        S["rec"].g_unit = g * nS
        S["rec"].namespace["eta"] = L.eta_rec
        if L.k_post >= 0:
            S["rec"].namespace["k_post"] = L.k_post
            S["ec_ca3"].namespace["k_post"] = L.k_post
        S["rec"].pre.delay = L.d_rec * ms
        # 4b. cortex: index links from the hippocampus (learn fast) and cortical recurrent links
        #     (learn slowly). Same NMDA-calcium rule as everywhere else; only the speed differs.
        self.learning = ["ec_ca3", "rec"]
        if ctx:
            for key, path, eta, w0 in (
                    ("idx", ("idx", ca30, L.n_ca3, "ctx", L.p_idx, L.g_idx, 0), L.eta_idx, L.w0_idx),
                    ("ctx_rec", ("ctx_rec", o["ctx"][0], L.n_ctx, "ctx", L.p_ctx_rec, L.g_ctx_rec, 0),
                     L.eta_ctx, L.w0_ctx)):
                i, j, g, f, t = build([], None, [path])
                S[key] = excitatory(self.cells, self.cells, r, learn="event", name=key, i=i, j=j)
                S[key].g_unit = g * nS
                S[key].namespace["eta"] = eta
                kp = L.k_post_ctx if (key == "ctx_rec" and L.k_post_ctx >= 0) else L.k_post
                if kp >= 0:
                    S[key].namespace["k_post"] = kp
                if key == "ctx_rec" and L.nmda_ctx >= 0:
                    S[key].namespace["nmda_ratio"] = L.nmda_ctx
                self.learning.append(key)
        # 5. inhibition
        i, j, g, f, t = build([("dgi_dg", o["dg_i"][0], L.n_dg_inh, "dg", L.p_from_inh, L.g_inh_dg, 0),
                               ("ca3i_ca3", o["ca3_i"][0], L.n_ca3_inh, "ca3", L.p_from_inh, L.g_inh_ca3, 0)], None,
                              [("ctxi_ctx", o["ctx_i"][0], L.n_ctx_inh, "ctx", L.p_from_inh, L.g_inh_ctx, 0)])
        S["inh"] = inhibitory(self.cells, self.cells, r, name="inh", i=i, j=j)
        S["inh"].g_unit = g * nS
        S["inh"].delay = L.d_inh * ms
        for k, s_ in S.items():
            s_.w = {"ec_ca3": L.w0_plastic, "rec": L.w0_rec, "idx": L.w0_idx, "ctx_rec": L.w0_ctx}.get(k, 1.0)
        if not L.use_dg:
            w = np.asarray(S["fixed"].w)
            w[self.tags["fixed"] == "mossy"] = 0.0
            S["fixed"].w = w
            if L.dg_bypass > 0:
                # own random stream, so the rest of the wiring is identical to the DG circuit
                k_in = L.p_dg_ca3 * L.n_dg                     # mossy inputs per CA3 cell
                i, j = _pairs(L.n_ec, L.n_ca3, min(1.0, k_in / L.n_ec),
                              np.random.default_rng(seed + 200003), fixed_in=True)
                S["bypass"] = excitatory(self.ec, self.cells, r, learn=False, name="bypass",
                                         i=i, j=j + o["ca3"][0])
                S["bypass"].g_unit = L.g_dg_ca3 * L.dg_bypass * nS
                S["bypass"].f_inc = L.f_mossy
                S["bypass"].w = 1.0
        self.S = S
        # Spontaneous background excitation onto CA3 only. Awake it is off; during deep sleep it
        # is the seed for sharp-wave ripples, which are generated inside CA3 by its own recurrent
        # collaterals, while dentate granule cells stay almost silent (Buzsaki 2015).
        self.spont = b2.PoissonGroup(L.n_ca3 + L.n_ctx, 0 * Hz, name="spont")
        S["spont"] = excitatory(self.spont, self.cells, r, learn=False, name="spont_syn",
                                i=np.arange(L.n_ca3 + L.n_ctx),
                                j=np.concatenate([np.arange(L.n_ca3) + o["ca3"][0],
                                                  np.arange(L.n_ctx) + o["ctx"][0]]))
        S["spont"].g_unit = np.concatenate([np.full(L.n_ca3, L.g_spont), np.full(L.n_ctx, L.g_spont_ctx)]) * nS
        S["spont"].w, S["spont"].f_inc = 1.0, 0.0
        self.spk = b2.SpikeMonitor(self.cells, name="spk")
        self.net = b2.Network(list(S.values()), self.spk, self.ec, self.cells, self.spont)
        self.ach = L.ach_learn
        self.can_learn = True        # False gives the no-learning control
        self.hpc_out = 1.0           # 0 = hippocampus disconnected from the cortex (lesion test, C5)
        self.sleep_tables = None     # None = every learning pathway stays plastic in sleep
        self.apply()

    # --- drugs and modes ---------------------------------------------------------------
    def apply(self, receptors: Receptors | None = None):
        """Push receptor strengths (a drug, or the mode's acetylcholine) into the circuit."""
        if receptors is not None:
            self.r = replace(receptors, ach=self.ach)
        r = replace(self.r, ach=self.ach * self.r.ach_gain)
        for k, s in self.S.items():
            if k == "inh":
                s.gaba_scale = r.gaba_a
            else:
                s.ampa_scale, s.nmda_scale = r.ampa, r.nmda
        self.S["rec"].release = 1.0 - ACH_RELEASE_CUT * muscarinic_drive(r)
        if self.ctx is not None:
            # acetylcholine suppresses cortical recurrent (feedback) transmission as it does in
            # CA3 (Hasselmo 2006); the hippocampal index pathway is not suppressed
            self.S["ctx_rec"].release = 1.0 - ACH_RELEASE_CUT * muscarinic_drive(r)
            self.S["idx"].release = self.hpc_out
        for g in (self.dg, self.ca3) + ((self.ctx,) if self.ctx is not None else ()):
            set_acetylcholine(g, r)

    def mode(self, ach: float, plastic: bool):
        self.ach = ach
        gate = (1.0 - self.L.ach_ltp) + self.L.ach_ltp * muscarinic_drive(replace(self.r, ach=ach * self.r.ach_gain))
        for k in self.learning:
            on = 1.0 if (plastic and self.can_learn) else 0.0
            self.S[k].plastic = on * (1.0 if k == "ctx_rec" else gate)
        self.apply()

    def disconnect_hippocampus(self, off: bool = True):
        """Cut the output of the hippocampus to the cortex (the lesion in test C5)."""
        self.hpc_out = 0.0 if off else 1.0
        self.apply()

    # --- running ------------------------------------------------------------------------
    def _present(self, ec_active: np.ndarray, dur_ms: float):
        rates = np.full(self.L.n_ec, self.L.rate_off)
        rates[ec_active] = self.L.rate_on
        self.ec.rate = rates * Hz
        t0 = float(self.net.t / ms)
        self.net.run(dur_ms * ms)
        return t0, t0 + dur_ms

    def _counts(self, area: str, t0: float, t1: float) -> np.ndarray:
        a0, a1 = self.off[area]
        t = np.asarray(self.spk.t / ms)
        i = np.asarray(self.spk.i)
        keep = (t >= t0) & (t < t1) & (i >= a0) & (i < a1)
        return np.bincount(i[keep] - a0, minlength=a1 - a0).astype(float)

    def rest(self, dur_ms: float | None = None):
        self._present(np.array([], int), dur_ms or self.L.rest_ms)

    def learn(self, pattern: np.ndarray) -> dict:
        """Show one experience once, in learning mode. Returns the DG and CA3 codes it produced."""
        self.mode(self.L.ach_learn, plastic=True)
        t0, t1 = self._present(pattern, self.L.learn_ms)
        codes = {"dg": self._counts("dg", t0, t1), "ca3": self._counts("ca3", t0, t1)}
        if self.ctx is not None:
            codes["ctx"] = self._counts("ctx", t0, t1)
        self.mode(self.L.ach_learn, plastic=False)
        self.rest()
        return codes

    def recall(self, cue: np.ndarray, plastic: bool = False, area: str = "ca3") -> np.ndarray:
        """Give a (partial) cue in recall mode; returns spike counts of `area` (CA3 or cortex).
        The counts of both areas from the same trial are kept in self.last."""
        self.mode(self.L.ach_recall, plastic=plastic)
        t0, t1 = self._present(cue, self.L.test_ms)
        self.last = {a: self._counts(a, t0, t1) for a in (("ca3", "ctx") if self.ctx is not None else ("ca3",))}
        self.rest()
        return self.last[area]

    def awake_gap(self, dur_ms: float, plastic: bool = False):
        """Quiet wakefulness: the same length of time as a sleep, but acetylcholine stays high and
        there is no spontaneous drive, so nothing is replayed (the control in test C4)."""
        self.mode(self.L.ach_learn, plastic=plastic)
        self._present(np.array([], int), dur_ms)

    # --- sleep ---------------------------------------------------------------------------
    def sleep(self, dur_ms: float, plastic: bool = False, spont_hz: float | None = None):
        """Deep sleep: acetylcholine falls, the dentate falls quiet, and spontaneous activity
        seeds population bursts inside CA3. Returns the spike times and cells of the burst."""
        self.mode(self.L.ach_sleep, plastic=plastic)
        if plastic and self.sleep_tables is not None:               # diagnostic: limit which links learn in sleep
            for k in self.learning:
                if k not in self.sleep_tables:
                    self.S[k].plastic = 0.0
        # spont_hz overrides the drive onto CA3 only (0 = ripples suppressed); the cortical
        # up-state drive stays on
        self.spont.rates = np.concatenate([
            np.full(self.L.n_ca3, self.L.spont_hz if spont_hz is None else spont_hz),
            np.full(self.L.n_ctx, self.L.spont_hz)]) * Hz
        rates = np.full(self.L.n_ec, self.L.sleep_ec_hz)
        self.ec.rate = rates * Hz
        t0 = float(self.net.t / ms)
        self.t_sleep = (t0, t0 + dur_ms)
        self.net.run(dur_ms * ms)
        self.spont.rates = 0 * Hz
        self.mode(self.L.ach_learn, plastic=False)
        a0, a1 = self.off["ca3"]
        t = np.asarray(self.spk.t / ms)
        i = np.asarray(self.spk.i)
        keep = (t >= t0) & (i >= a0) & (i < a1)
        return t[keep] - t0, i[keep] - a0

    def ripples(self, t: np.ndarray, i: np.ndarray, dur_ms: float, win: float = 20.0,
                k_sd: float = 3.0, min_cells: int = 10):
        """Find sharp-wave ripple events: short windows where many more CA3 cells than usual
        fire together. The threshold is the mean plus k_sd standard deviations of the whole
        night's activity, as ripples are detected in recordings. Returns one spike-count
        pattern per event."""
        edges = np.arange(0, dur_ms + win, win)
        counts = np.array([((t >= a) & (t < a + win)).sum() for a in edges[:-1]], float)
        thr = max(counts.mean() + k_sd * counts.std(), float(min_cells))
        out = []
        for k, a in enumerate(edges[:-1]):
            if counts[k] < thr:
                continue
            m = (t >= a) & (t < a + win)
            v = np.bincount(i[m], minlength=self.L.n_ca3).astype(float)
            if (v > 0).sum() >= min_cells:
                out.append((float(a), v))
        return out


def make_patterns(n: int, n_ec: int, k: int, rng: np.random.Generator) -> list[np.ndarray]:
    return [np.sort(rng.choice(n_ec, k, replace=False)) for _ in range(n)]


def similar_to(p: np.ndarray, n_ec: int, overlap: float, rng: np.random.Generator) -> np.ndarray:
    """A pattern sharing `overlap` of its cells with p (the rest swapped for others)."""
    keep = rng.choice(p, int(round(overlap * len(p))), replace=False)
    others = rng.choice(np.setdiff1d(np.arange(n_ec), p), len(p) - len(keep), replace=False)
    return np.sort(np.concatenate([keep, others]))


def corr(a: np.ndarray, b: np.ndarray) -> float:
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])
