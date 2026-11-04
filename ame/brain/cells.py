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
from brian2 import mV, ms, nS, pF, nA, second

b2.prefs.codegen.target = "numpy"        # runs everywhere; no compiler needed
b2.BrianLogger.log_level_error()


@dataclass
class Receptors:
    """How strongly each receptor works, 1.0 = normal brain. Drugs change only these."""
    ampa: float = 1.0
    nmda: float = 1.0
    gaba_a: float = 1.0
    ach: float = 1.0        # acetylcholine level acting on muscarinic receptors (awake ~1, deep sleep ~0.1)
    muscarinic: float = 1.0 # share of muscarinic receptors not blocked


MG_MM = 1.0                                   # extracellular magnesium, mM

NEURON_EQS = """
dv/dt = (gL*(EL - v) + gL*DeltaT*exp((v - VT)/DeltaT) - w_ad + I_syn + I_ext) / C : volt (unless refractory)
dw_ad/dt = (a_eff*(v - EL) - w_ad) / tau_w : amp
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
"""

PARAMS = dict(
    C=281 * pF, gL=30 * nS, EL=-70.6 * mV, VT=-50.4 * mV, DeltaT=2 * mV, tau_w=144 * ms,
    E_exc=0 * mV, E_inh=-75 * mV, tau_ampa=2 * ms, tau_nmda=100 * ms, tau_gaba=8 * ms, MG=MG_MM,
    tau_bap=15 * ms, bap_amp=60 * mV,
)
A_ADAPT, B_ADAPT = 4 * nS, 0.0805 * nA
ACH_ADAPT_CUT = 0.8          # full muscarinic activation removes 80% of adaptation (assumption, M-current)


def muscarinic_drive(r: Receptors) -> float:
    """Share of the acetylcholine signal that reaches muscarinic receptors."""
    return max(0.0, min(1.0, r.ach * r.muscarinic))


def neurons(n: int, r: Receptors, name: str = "neurongroup*") -> b2.NeuronGroup:
    g = b2.NeuronGroup(n, NEURON_EQS, threshold="v > -40*mV", reset="v = EL; w_ad += b_eff; u_bap += 1",
                       refractory=2 * ms, method="euler", namespace=dict(PARAMS), name=name)
    g.v = PARAMS["EL"]
    cut = 1.0 - ACH_ADAPT_CUT * muscarinic_drive(r)
    g.a_eff = A_ADAPT * cut
    g.b_eff = B_ADAPT * cut
    return g


# --- excitatory synapse with AMPA + NMDA and the calcium learning rule ---------------------
SYN_EQS = """
w : 1
dca/dt = -ca / tau_ca + k_nmda * s_nmda * B_dend_post * nmda_scale / ms : 1 (clock-driven)
ds_nmda/dt = -s_nmda / tau_nmda_s : 1 (clock-driven)
dw_plastic/dt = eta * (gamma_p * int(ca > theta_p) - gamma_d * int(ca > theta_d)) * plastic / second : 1 (clock-driven)
plastic : 1 (shared)
"""
SYN_PRE = """
g_ampa_post += clip(w + w_plastic, 0, w_max) * g_unit * ampa_scale * release
g_nmda_post += clip(w + w_plastic, 0, w_max) * g_unit * nmda_ratio * nmda_scale * release
s_nmda += 1
"""
SYN_POST = "ca += c_post"
LEARN = dict(tau_ca=20 * ms, tau_nmda_s=100 * ms, k_nmda=0.3, c_post=0.25,
             theta_d=0.35, theta_p=0.70, gamma_p=1.0, gamma_d=0.4, eta=2.0, w_max=3.0)


def excitatory(pre, post, r: Receptors, g_unit=1 * nS, nmda_ratio=0.3, release=1.0, name="synapses*", **conn):
    """AMPA+NMDA synapses with NMDA-calcium plasticity. `release` < 1 models presynaptic
    suppression (acetylcholine turns down recurrent release in CA3; Hasselmo 1999)."""
    ns = dict(LEARN, g_unit=g_unit, nmda_ratio=nmda_ratio, ampa_scale=r.ampa, nmda_scale=r.nmda,
              release=release, MG=MG_MM, bap_amp=PARAMS["bap_amp"])
    s = b2.Synapses(pre, post, SYN_EQS, on_pre=SYN_PRE, on_post=SYN_POST,
                    method="euler", namespace=ns, name=name)
    if conn:
        s.connect(**conn)
    s.plastic = 1.0
    return s


def inhibitory(pre, post, r: Receptors, g_unit=1 * nS, name="synapses*", **conn):
    """GABA-A synapses (fixed strength)."""
    s = b2.Synapses(pre, post, "w : 1", on_pre="g_gaba_post += w * g_unit * gaba_scale",
                    namespace=dict(g_unit=g_unit, gaba_scale=r.gaba_a), name=name)
    if conn:
        s.connect(**conn)
    return s


__all__ = ["Receptors", "neurons", "excitatory", "inhibitory", "muscarinic_drive",
           "PARAMS", "b2", "mV", "ms", "nS", "pF", "nA", "second"]
