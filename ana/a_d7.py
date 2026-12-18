# -*- coding: utf-8 -*-
"""a_d7.py — full-band inverse fit of Experiment 7 (Eq. 2-9).
For each 1/3-octave step, take frames with the correct dominant frequency, trim 10 % at each end, use the median;
the bootstrap resamples per-frame readings and randomly perturbs the headphone impedance by the Experiment 10 calibration (±0.08 % magnitude, 0.57° phase)."""
import numpy as np, pandas as pd
from scipy.optimize import least_squares, brentq
from common import *

BANDS = [20, 25, 40, 50, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250]
FB = np.array(BANDS, float)

def levels(fn, lo=0.05, hi=0.2):
    d = pd.read_csv(ex(fn)); out = {}
    for b in BANDS:
        v = np.sort(d[(d.f_dom_Hz == b) & (d.vrms > lo) & (d.vrms < hi)].vrms.values)
        n = len(v); out[b] = v[int(n*.1):max(int(n*.9), 1)]
    return out

def dev_meas(LX, L3, rng=None):
    out = []
    for b in BANDS:
        a, c = LX[b], L3[b]
        if rng is not None: a = rng.choice(a, len(a)); c = rng.choice(c, len(c))
        out.append(20*np.log10(np.median(a)/np.median(c)))
    return np.array(out)

def model(zo, g, Z, rc=RC_BOX, rser=0.0):
    zsp = Z - rc + rser
    return 20*np.log10(np.abs(zsp/(zsp + zo))) - 20*np.log10(R300_L/(R300_L + zo + rc)) + g

def fit(dm, Z, free_g=False, rc=RC_BOX):
    if free_g: return least_squares(lambda p: model(p[0], p[1], Z, rc) - dm, [3, 0]).x
    return np.r_[least_squares(lambda p: model(p[0], 0, Z, rc) - dm, [3]).x, 0]

def run(R, nb=300):
    L3 = levels('D7_300.csv'); rng = np.random.default_rng(1); res = {}
    for name, fn, zf in (('HD', 'D7_HP2.csv', 'D10_L.csv'), ('MV1', 'D7_SONY.csv', 'D10_MV1_L.csv')):
        LX = levels(fn); f0, Z0 = load_z(zf); Z = z_interp(f0, Z0, FB); dm = dev_meas(LX, L3)
        r = {'dev': dm.tolist(), 'absZ': np.abs(Z).tolist()}
        for fg in (False, True):
            p = fit(dm, Z, fg)
            bs = []
            for _ in range(nb):
                Zb = Z*(1 + 0.0008*rng.standard_normal())*np.exp(1j*np.deg2rad(0.57)*rng.standard_normal())
                bs.append(fit(dev_meas(LX, L3, rng), Zb, fg)[0])
            r['free_g' if fg else 'fixed'] = {'zo': float(p[0]), 'g': float(p[1]), 'ci': list(map(float, np.percentile(bs, [2.5, 97.5])))}
        r['rc_sens'] = [float(fit(dm, Z, False, rc)[0]) for rc in (RC_BOX - 0.05, RC_BOX + 0.05)]
        r['le800'] = float(least_squares(lambda p: model(p[0], 0, Z[:15]) - dm[:15], [3]).x[0])
        res34 = dm - model(3.39, 0, Z); r['res339'] = [float(res34.mean()), float(res34.std())]
        # swing from peak to 1 kHz
        i1k = BANDS.index(1000); ipk = int(np.argmax(np.abs(dm - dm[i1k])))
        sw = lambda m: float(m[ipk] - m[i1k])
        r['swing'] = {'meas': sw(dm), 'zo339': sw(model(3.39, 0, Z)), 'zofit': sw(model(r['fixed']['zo'], 0, Z)), 'f_peak': BANDS[ipk]}
        # Z_out fixed at 3.39 Ω, plus two parameters: series resistance r_ser and level g
        q = least_squares(lambda p: model(3.39, p[1], Z, RC_BOX, p[0]) - dm, [1, 0]).x
        m2 = model(3.39, q[1], Z, RC_BOX, q[0])
        r['series'] = {'rser': float(q[0]), 'g': float(q[1]), 'rms': float(np.sqrt(np.mean((dm - m2)**2))), 'swing': sw(m2)}
        # same, but g fixed at 0 (r_ser is the only parameter)
        q0 = least_squares(lambda p: model(3.39, 0, Z, RC_BOX, p[0]) - dm, [1]).x
        m3 = model(3.39, 0, Z, RC_BOX, q0[0]); i1 = BANDS.index(1000)
        r['series_g0'] = {'rser': float(q0[0]), 'rms': float(np.sqrt(np.mean((dm - m3)**2))), 'swing': sw(m3),
                          'd1k_model': float(m3[i1]), 'd1k_meas': float(dm[i1])}
        r['rms_fixed'] = float(np.sqrt(np.mean((dm - model(r['fixed']['zo'], 0, Z))**2)))
        res[name] = r
    R.put('d7', res); return res

if __name__ == '__main__':
    R = Results(); res = run(R)
    for k, v in res.items():
        print(k, {a: v[a] for a in ('fixed', 'free_g', 'rc_sens', 'le800', 'res339', 'swing', 'series', 'series_g0', 'rms_fixed')})
