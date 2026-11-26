"""
Building blocks of the virtual brain circuit (spec: docs/spec_virtual_brain.md, section 5.2).

- Neurons: adaptive exponential integrate-and-fire (AdEx; Brette & Gerstner 2005), the
  regular-spiking pyramidal parameters of Naud et al. 2008.
- Synapses: conductance-based, with real receptor types:
    AMPA    fast excitation             tau 2 ms,   reversal 0 mV
    NMDA    slow excitation, Mg block   tau 100 ms, reversal 0 mV, block of Jahr & Stevens 1990
    GABA-A  inhibition                  tau 8 ms,   reversal -75 mV
- Acetylcholine (muscarinic): reduces spike-frequency adaptation (the M-current;
  Madison & Nicoll 1984) and, in the circuit, suppresses recurrent glutamate release
  (Hasselmo 1999). Here only the adaptation part; the circuit adds the rest.
- Learning: a calcium rule (Shouval, Bear & Cooper 2002; Graupner & Brunel 2012). Calcium enters
  through open NMDA receptors (so it needs both a presynaptic spike and a depolarised
  postsynaptic cell) and through spikes of the postsynaptic cell. High calcium potentiates,
  moderate calcium depresses, low calcium does nothing.
  A point neuron resets its voltage right after a spike, so the dendrite's depolarisation by the
  back-propagating spike (which unblocks NMDA during learning; Magee & Johnston 1997) is kept as a
  separate decaying term, u_bap: up to 60 mV for ~15 ms after each spike.

A drug never touches these equations. It only changes the receptor scale factors held in a
`Receptors` object (section 6 of the spec), so its effect on memory must emerge.
"""
from __future__ import annotations

from dataclasses import dataclass

import brian2 as b2
import numpy as np
from brian2 import mV, ms, nS, pF, nA, second

b2.prefs.codegen.target = "auto"         # compiled (Cython) when a C compiler works, else plain numpy
b2.BrianLogger.log_level_error()


@dataclass
class Receptors:
    """How strongly each receptor works, 1.0 = normal brain. Drugs change only these."""
    ampa: float = 1.0
    nmda: float = 1.0
    gaba_a: float = 1.0
    ach: float = 1.0        # acetylcholine level acting on muscarinic receptors (awake ~1, deep sleep ~0.1)
    muscarinic: float = 1.0 # share of muscarinic receptors not blocked
    # Multiplier on the acetylcholine level set by the brain state. A cholinesterase inhibitor
    # slows acetylcholine breakdown, so the level rises at every state, awake or asleep.
    # 1.0 = no drug (added after the freeze, 2026-11-26: the level was otherwise overwritten by
    # the state, so these drugs had no route into the circuit; with 1.0 nothing changes).
    ach_gain: float = 1.0


MG_MM = 1.0                                   # extracellular magnesium, mM

NEURON_EQS = """
dv/dt = (gL*(EL - v) + gL*DeltaT*exp((v - VT)/DeltaT) - w_ad - z_ahp + I_syn + I_ext) / C : volt (unless refractory)
dw_ad/dt = (a_eff*(v - EL) - w_ad) / tau_w : amp
dz_ahp/dt = -z_ahp / tau_ahp : amp
I_syn = g_ampa*(E_exc - v) + g_nmda*B*(E_exc - v) + g_gaba*(E_inh - v) : amp
B = 1 / (1 + exp(-0.062*v/mV) * (MG/3.57)) : 1
du_bap/dt = -u_bap / tau_bap : 1
B_dend = 1 / (1 + exp(-0.062*(v + clip(u_bap, 0, 1)*bap_amp)/mV) * (MG/3.57)) : 1
dg_ampa/dt = -g_ampa / tau_ampa : siemens
dg_nmda/dt = -g_nmda / tau_nmda : siemens
dg_gaba/dt = -g_gaba / tau_gaba : siemens
I_ext : amp
a_eff : siemens
b_eff : amp
b_ahp : amp
b_ahp0 : amp
"""

PARAMS = dict(
    C=281 * pF, gL=30 * nS, EL=-70.6 * mV, VT=-50.4 * mV, DeltaT=2 * mV, tau_w=144 * ms,
    E_exc=0 * mV, E_inh=-75 * mV, tau_ampa=2 * ms, tau_nmda=100 * ms, tau_gaba=8 * ms, MG=MG_MM,
    tau_bap=15 * ms, bap_amp=60 * mV, tau_ahp=1500 * ms,
)
A_ADAPT, B_ADAPT = 4 * nS, 0.0805 * nA
ACH_ADAPT_CUT = 0.8          # full muscarinic activation removes 80% of adaptation (assumption, M-current)
# Slow afterhyperpolarisation (sAHP): each spike adds a hyperpolarising current that lasts 1-2 s
# (Lancaster & Adams 1986), so a group of cells that has just burst stays quiet for a while.
# Muscarinic activation abolishes it (Cole & Nicoll 1984), so it is off when awake and
# attentive, and at full strength in deep sleep. b_ahp0 = 0 switches it off.
ACH_AHP_CUT = 1.0


def muscarinic_drive(r: Receptors) -> float:
    """Share of the acetylcholine signal that reaches muscarinic receptors."""
    return max(0.0, min(1.0, r.ach * r.muscarinic))


def neurons(n: int, r: Receptors, name: str = "neurongroup*") -> b2.NeuronGroup:
    g = b2.NeuronGroup(n, NEURON_EQS, threshold="v > -40*mV", reset="v = EL; w_ad += b_eff; z_ahp += b_ahp; u_bap += 1",
                       refractory=2 * ms, method="euler", namespace=dict(PARAMS), name=name)
    g.v = PARAMS["EL"]
    set_acetylcholine(g, r)
    return g


# --- synapses ---------------------------------------------------------------------------
# Receptor strengths and presynaptic release are *shared variables*, so a drug (or acetylcholine
# changing between awake and sleep) can turn them up or down during a run without rebuilding.
SYN_EQS = """
w : 1
g_unit : siemens
dca/dt = -ca / tau_ca + k_nmda * s_nmda * B_dend_post * nmda_scale / ms : 1 (clock-driven)
ds_nmda/dt = -s_nmda / tau_nmda_s : 1 (clock-driven)
dw_plastic/dt = eta * (gamma_p * int(ca > theta_p) - gamma_d * int(ca > theta_d)) * plastic / second : 1 (clock-driven)
plastic : 1 (shared)
ampa_scale : 1 (shared)
nmda_scale : 1 (shared)
release : 1 (shared)
"""
FIXED_EQS = """
w : 1
g_unit : siemens
w_plastic : 1
f_inc : 1
fac : 1
t_lastf : second
ampa_scale : 1 (shared)
nmda_scale : 1 (shared)
release : 1 (shared)
"""
SYN_PRE = """
g_ampa_post += clip(w + w_plastic, 0, w_max) * g_unit * ampa_scale * release
g_nmda_post += clip(w + w_plastic, 0, w_max) * g_unit * nmda_ratio * nmda_scale * release
"""
# Fixed synapses may facilitate (short-term): each spike raises the next spike's release, and the
# extra release fades over tau_fac. Mossy fibres (DG -> CA3) facilitate several-fold even at low
# rates (Salin, Scanziani, Malenka & Nicoll 1996), which is why a few DG spikes can make a CA3
# cell burst. f_inc = 0 means no facilitation.
FIXED_PRE = """
fac = 1 + (fac - 1) * exp(-(t - t_lastf) / tau_fac)
t_lastf = t
g_ampa_post += clip(w, 0, w_max) * g_unit * ampa_scale * release * fac
g_nmda_post += clip(w, 0, w_max) * g_unit * nmda_ratio * nmda_scale * release * fac
fac = clip(fac + f_inc, 1, f_max)
"""
FACIL = dict(tau_fac=1 * second, f_max=6.0)
SYN_POST = "ca += c_post"
LEARN = dict(tau_ca=20 * ms, tau_nmda_s=100 * ms, k_nmda=0.3, c_post=0.25,
             theta_d=0.35, theta_p=0.70, gamma_p=1.0, gamma_d=0.4, eta=2.0, w_max=3.0)

# --- the same calcium rule, computed only at spikes (fast version) -------------------------
# Between spikes calcium just decays exponentially, so the time it spends above each threshold
# can be computed exactly: tau * ln(ca / theta), capped at the gap. Calcium jumps at spikes:
#   presynaptic spike: NMDA opens, calcium enters in proportion to the dendrite's Mg unblock now;
#   postsynaptic spike: the back-propagating spike unblocks NMDA channels still open from
#   earlier presynaptic spikes (s_nmda), plus voltage-gated calcium (c_post).
# This replaces a continuous integral with its value at events. The clock version above is kept
# as the reference; scripts/brain_cell_checks.py checks the two agree on the learning protocols.
EVENT_EQS = """
w : 1
g_unit : siemens
ca : 1
s_nmda : 1
w_plastic : 1
t_last : second
plastic : 1 (shared)
ampa_scale : 1 (shared)
nmda_scale : 1 (shared)
release : 1 (shared)
"""
EVENT_CATCH_UP = """
gap = t - t_last
w_plastic += eta * (gamma_p * clip(tau_ca * log(clip(ca / theta_p, 1e-12, 1e12)), 0*ms, gap) - gamma_d * clip(tau_ca * log(clip(ca / theta_d, 1e-12, 1e12)), 0*ms, gap)) * plastic / second
ca = ca * exp(-gap / tau_ca)
s_nmda = s_nmda * exp(-gap / tau_nmda_s)
t_last = t
"""
EVENT_PRE = EVENT_CATCH_UP + "ca += k_pre * B_dend_post * nmda_scale\ns_nmda += 1\n" + SYN_PRE
EVENT_POST = EVENT_CATCH_UP + "ca += c_post + k_post * s_nmda * B_spike * nmda_scale\n"
EVENT = dict(k_pre=1.5, k_post=2.5, B_spike=1 / (1 + np.exp(0.062 * 10) * (MG_MM / 3.57)))  # Mg unblock at ~-10 mV


def excitatory(pre, post, r: Receptors, g_unit=1 * nS, nmda_ratio=0.3, release=1.0, learn="event",
               name="synapses*", f_inc=0.0, **conn):
    """AMPA+NMDA synapses. learn="event" (fast) or "clock" (reference) change them by the
    NMDA-calcium rule; learn=False keeps them fixed. `release` < 1 models presynaptic
    suppression (acetylcholine turns down recurrent release in CA3; Hasselmo 1999)."""
    ns = dict(LEARN, **EVENT, **FACIL, nmda_ratio=nmda_ratio, MG=MG_MM, bap_amp=PARAMS["bap_amp"])
    if learn is True or learn == "clock":
        s = b2.Synapses(pre, post, SYN_EQS, on_pre=SYN_PRE + "s_nmda += 1\n", on_post=SYN_POST,
                        method="euler", namespace=ns, name=name)
    elif learn == "event":
        s = b2.Synapses(pre, post, EVENT_EQS, on_pre=EVENT_PRE, on_post=EVENT_POST,
                        namespace=ns, name=name)
    else:
        s = b2.Synapses(pre, post, FIXED_EQS, on_pre=FIXED_PRE, namespace=ns, name=name)
    if conn:
        s.connect(**conn)
    if learn:
        s.plastic = 1.0
    else:
        s.fac, s.f_inc = 1.0, f_inc
    s.g_unit = g_unit
    s.ampa_scale, s.nmda_scale, s.release = r.ampa, r.nmda, release
    return s


def inhibitory(pre, post, r: Receptors, g_unit=1 * nS, name="synapses*", **conn):
    """GABA-A synapses (fixed strength)."""
    s = b2.Synapses(pre, post, "w : 1\ng_unit : siemens\ngaba_scale : 1 (shared)",
                    on_pre="g_gaba_post += w * g_unit * gaba_scale", name=name)
    if conn:
        s.connect(**conn)
    s.g_unit = g_unit
    s.gaba_scale = r.gaba_a
    return s


def set_acetylcholine(group, r: Receptors):
    """Muscarinic effect on a neuron group: less adaptation when acetylcholine acts."""
    cut = 1.0 - ACH_ADAPT_CUT * muscarinic_drive(r)
    group.a_eff = A_ADAPT * cut
    group.b_eff = B_ADAPT * cut
    group.b_ahp = group.b_ahp0[:] * (1.0 - ACH_AHP_CUT * muscarinic_drive(r))


__all__ = ["Receptors", "neurons", "excitatory", "inhibitory", "muscarinic_drive", "set_acetylcholine",
           "PARAMS", "b2", "mV", "ms", "nS", "pF", "nA", "second"]
