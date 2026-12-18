# -*- coding: utf-8 -*-
"""a_sq.py — square-wave response (Experiment 6, follow-up S1): rise time, detection of flattened peaks, maximum slope (3- and 7-point sliding linear regression),
second-order step-response fit excluding clipped samples (Eqs. 2-12, 2-13), slew rate and linear prediction (Eq. 2-14)."""
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from common import *

def step2(t, t0, zeta, fn):
    wn = 2*np.pi*fn; wd = wn*np.sqrt(1 - zeta**2); tau = np.clip(t - t0, 0, None)
    y = 1 - np.exp(-zeta*wn*tau)*(np.cos(wd*tau) + zeta/np.sqrt(1 - zeta**2)*np.sin(wd*tau))
    return np.where(t >= t0, y, 0.0)

def analyse(t, v):
    dt = np.median(np.diff(t))
    # first rising edge: where the signal crosses the midpoint from the lower plateau
    mid = (np.percentile(v, 95) + np.percentile(v, 5))/2
    up = np.where((v[:-1] < mid) & (v[1:] >= mid))[0]
    i0 = up[0]
    pre = v[max(0, i0-150):i0-20]; lo = np.median(pre)
    post = v[i0+120:i0+400]; hi = np.median(post)
    seg = slice(max(0, i0-50), i0+300); ts, ys = t[seg], v[seg]
    y = (ys - lo)/(hi - lo)
    vmax = ys.max(); nclip = int(np.sum(np.isclose(ys, vmax, atol=1e-9)))
    i10 = np.where(y >= 0.1)[0][0]; i90 = np.where(y >= 0.9)[0][0]
    tr = (ts[i90] - ts[i10])*1e6
    os_read = (ys.max() - hi)/(hi - lo)*100
    def lreg(L):   # maximum slope by sliding-window linear regression, window of L points (L = 3 is 40 ns)
        best = 0
        for k in range(L//2, len(ts) - L//2):
            idx = np.arange(k - L//2, k + L//2 + 1); best = max(best, np.polyfit(ts[idx], ys[idx], 1)[0])
        return best/1e6
    d_raw = lreg(3); d_sm = lreg(7)
    ok = ~np.isclose(ys, vmax, atol=1e-9) if nclip > 2 else np.ones_like(ys, bool)
    t50 = ts[np.where(y >= 0.5)[0][0]]
    p = least_squares(lambda p: (step2(ts, p[0], p[1], p[2]) - y)[ok], [t50 - 0.1e-6, 0.3, 1.5e6],
                      bounds=([t50 - 1e-6, 0.05, 0.3e6], [t50, 0.95, 5e6]), x_scale=[1e-7, 0.1, 1e6]).x
    rms = float(np.sqrt(np.mean((step2(ts, *p) - y)[ok]**2)))
    zeta, fn = p[1], p[2]
    Mp = np.exp(-np.pi*zeta/np.sqrt(1 - zeta**2))*100
    A = hi - lo
    lin = A*2*np.pi*fn*np.exp(-zeta*np.arccos(zeta)/np.sqrt(1 - zeta**2))/1e6
    return {'Vpp': float(A), 'tr_us': float(tr), 'os_read': float(os_read), 'n_clip': nclip, 'slope_L3': float(d_raw),
            'slope_L7': float(d_sm), 'zeta': float(zeta), 'fn_MHz': float(fn/1e6), 'Mp_pct': float(Mp), 'fit_rms': rms,
            'lin_slope': float(lin)}

def run(R):
    out = {}
    w = pd.read_csv(ex('D6b_x10.csv'))
    for vin in sorted(w.vpp_in.unique()):
        s = w[w.vpp_in == vin]; out[f'x10_{vin}'] = analyse(s.t_s.values, s.V.values)
    s = pd.read_csv(ex('D6b_x1.csv')); out['x1_0.2'] = analyse(s.t_s.values, s.V.values) if 'vpp_in' not in s else analyse(s[s.vpp_in == 0.2].t_s.values, s[s.vpp_in == 0.2].V.values)
    s = pd.read_csv(ex('D6_wave_1k_0p2.csv')); out['d6_0.2'] = analyse(s.t_s.values, s.V.values)
    s = pd.read_csv(ex('D6_wave_1k.csv')); out['d6_1.0'] = analyse(s.t_s.values, s.V.values)
    # effect of the 20 MHz bandwidth limit (single pole) on the 1.6 MHz resonance and rise time
    fb = 20e6
    out['bwl'] = {'tr_bwl_ns': 0.35/fb*1e9, 'gain_at_1p6MHz_dB': float(-10*np.log10(1 + (1.6e6/fb)**2)),
                  'tr_corr_us': float(np.sqrt(out['x10_0.2']['tr_us']**2 - (0.35/fb*1e6)**2))}
    z0, f0 = out['x10_0.2']['zeta'], out['x10_0.2']['fn_MHz']*1e6
    k = 2*np.pi*f0*np.exp(-z0*np.arccos(z0)/np.sqrt(1 - z0**2))/1e6
    for key in list(out):
        if 'Vpp' in out[key]: out[key]['lin_ref'] = float(out[key]['Vpp']*k)   # linear prediction from the 0.2 Vpp fit
    R.put('sq', out); return out

if __name__ == '__main__':
    R = Results(); o = run(R)
    for k, v in o.items(): print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()})
