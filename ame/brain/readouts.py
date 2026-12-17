"""
Measurements that do NOT need the answer key (spec change log 2026-12-17).

The point of the readout bench is one distinction:

  * a **proxy** is anything computable from the circuit's activity alone, without knowing which
    pattern was stored. Everything in this file is a proxy.
  * **ground truth** (completeness, correct retrieval, confusion between similar memories) needs
    the stored code to compute, and lives in ame/brain/measure.py.

Nothing here is claimed to correspond to fMRI, EEG, MEG or LFP. These are measurements internal
to the model; the only property that matters for the bench is that an experimenter who did not
know what was stored could still compute them.

Band power needs several cycles to mean anything, so it is only computed on windows of at least
500 ms (`BAND_MIN_MS`); on shorter windows those fields are None.
"""
from __future__ import annotations

import numpy as np
from brian2 import ms as _MS

BAND_MIN_MS = 500.0
THETA = (4.0, 12.0)
GAMMA = (25.0, 100.0)
BIN_MS = 1.0


def _rates(counts: np.ndarray, dur_ms: float) -> np.ndarray:
    return np.asarray(counts, float) / (dur_ms / 1000.0)


def population_sparseness(hz: np.ndarray) -> float:
    """Treves-Rolls sparseness of a population's rates: (mean r)^2 / mean(r^2).
    Near 0 = a few cells carry the activity; near 1 = everyone fires equally."""
    hz = np.asarray(hz, float)
    d = float(np.mean(hz ** 2))
    return float(np.mean(hz) ** 2 / d) if d > 0 else 0.0


def band_power(t_ms: np.ndarray, dur_ms: float, n_cells: int) -> dict:
    """Share of the population-rate power in the theta and gamma bands.
    The signal is the spike count of the whole population in 1 ms bins, mean removed."""
    if dur_ms < BAND_MIN_MS:
        return dict(theta=None, gamma=None, theta_gamma=None)
    from scipy.signal import welch
    edges = np.arange(0.0, dur_ms + BIN_MS, BIN_MS)
    x = np.histogram(t_ms, bins=edges)[0].astype(float) / max(1, n_cells)
    nper = min(len(x), 1024)
    f, p = welch(x - x.mean(), fs=1000.0 / BIN_MS, nperseg=nper)
    total = float(np.trapezoid(p, f))
    if total <= 0:
        return dict(theta=0.0, gamma=0.0, theta_gamma=0.0)
    def share(lo, hi):
        m = (f >= lo) & (f < hi)
        return float(np.trapezoid(p[m], f[m]) / total)
    th, ga = share(*THETA), share(*GAMMA)
    return dict(theta=th, gamma=ga, theta_gamma=float(th / ga) if ga > 0 else 0.0)


def window(h, t0: float, t1: float) -> dict:
    """Every proxy, for the simulated window [t0, t1) in ms.

    rate_*      mean firing rate of a population (Hz)
    active_ca3  share of CA3 cells that fired at least once
    sparse_ca3  population sparseness of the CA3 rates
    cv_ca3      spread of rates across CA3 cells (SD / mean)
    sync_ca3    synchrony: variance of the population count in 5 ms bins, divided by its mean
    theta/gamma share of population-rate power in each band (None on short windows)
    """
    dur = t1 - t0
    out = {}
    for area in ("dg", "ca3", "dg_i", "ca3_i"):
        out["rate_" + area] = float(_rates(h._counts(area, t0, t1), dur).mean())
    hz = _rates(h._counts("ca3", t0, t1), dur)
    out["active_ca3"] = float((hz > 0).mean())
    out["sparse_ca3"] = population_sparseness(hz)
    out["cv_ca3"] = float(hz.std() / hz.mean()) if hz.mean() > 0 else 0.0
    a0, a1 = h.off["ca3"]
    t = np.asarray(h.spk.t / _MS)
    i = np.asarray(h.spk.i)
    keep = (t >= t0) & (t < t1) & (i >= a0) & (i < a1)
    tt = t[keep] - t0
    c5 = np.histogram(tt, bins=np.arange(0.0, dur + 5.0, 5.0))[0].astype(float)
    out["sync_ca3"] = float(c5.var() / c5.mean()) if c5.mean() > 0 else 0.0
    out.update({"pow_" + k: v for k, v in band_power(tt, dur, a1 - a0).items()})
    return out


NAMES = ("rate_dg", "rate_ca3", "rate_dg_i", "rate_ca3_i", "active_ca3", "sparse_ca3",
         "cv_ca3", "sync_ca3", "pow_theta", "pow_gamma", "pow_theta_gamma")
