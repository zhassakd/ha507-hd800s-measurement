# -*- coding: utf-8 -*-
"""a_d4.py — clipping sweep: recompute THD (harmonics 2–9, Eq. 3-3) and crest factor from per-frame waveforms (1000 points, 10 µs),
find the voltage at THD = 1 %, and analyse the source of the high-frequency sawtooth in the alarm waveform (D4_clip_wave.csv)."""
import numpy as np, pandas as pd
from common import *

def thd_frame(t, v, f0=1000.0):
    A1 = abs(sine_fit(t, v, f0))
    h = [abs(sine_fit(t, v, k*f0)) for k in range(2, 10)]
    return np.sqrt(np.sum(np.square(h)))/A1, A1/np.sqrt(2)

def sweep(fn):
    z = np.load(ex(fn)); t = z['t'] if z['t'].ndim == 1 and len(z['t']) == z['v'].shape[1] else np.arange(z['v'].shape[1])*1e-5
    out = []
    for v in z['v']:
        v = v - v.mean(); th, a1 = thd_frame(t, v)
        out.append((np.sqrt(np.mean(v**2)), th*100, np.max(np.abs(v))/np.sqrt(np.mean(v**2))))
    return np.array(out)

def v_at(arr, thd_target=1.0):
    a = arr[arr[:, 0] > 11.5]; a = a[np.argsort(a[:, 0])]; vb = np.round(a[:, 0]*20)/20
    vs = np.unique(vb); med = np.array([np.median(a[vb == x, 1]) for x in vs])
    i = np.where(med >= thd_target)[0][0]
    x0, x1, y0, y1 = vs[i-1], vs[i], np.log(med[i-1]), np.log(med[i])
    return float(x0 + (np.log(thd_target) - y0)/(y1 - y0)*(x1 - x0)), vs, med

def run(R):
    L = np.r_[sweep('D4_sweep2_12p2-12p9_waveforms.npz'), sweep('D4_sweep1_12p6-14p8_waveforms.npz')]
    Rr = sweep('D4_sweepR_11-14p1_waveforms.npz')
    vL, vsL, mL = v_at(L); vR, vsR, mR = v_at(Rr)
    np.save(os.path.join(OUT, 'd4_L.npy'), L); np.save(os.path.join(OUT, 'd4_R.npy'), Rr)
    # spectrum of the alarm waveform: look for non-harmonic components
    d = pd.read_csv(ex('D4_clip_wave.csv')); t = d.iloc[:, 0].values; v = d.iloc[:, 1].values
    n = len(v); dt = np.median(np.diff(t)); w = np.hanning(n)
    A = 2*np.abs(np.fft.rfft((v - v.mean())*w))/w.sum(); f = np.fft.rfftfreq(n, dt)
    hi = f > 40000; pk = f[hi][np.argmax(A[hi])]
    R.put('d4', {'v1pct_L': vL, 'v1pct_R': vR, 'fs_clip': float(1/dt), 'hf_peak_Hz': float(pk), 'hf_peak_V': float(A[hi].max()),
                 'thd_L_at': {str(x): float(y) for x, y in zip(vsL, mL) if 12.0 <= x <= 13.1},
                 'thd_R_at': {str(x): float(y) for x, y in zip(vsR, mR) if 12.0 <= x <= 13.1}})
    return R.d['d4']

if __name__ == '__main__':
    R = Results(); print(run(R))
