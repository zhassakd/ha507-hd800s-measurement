# -*- coding: utf-8 -*-
"""a_noise.py — noise spectra (Experiments 0, 8, follow-up S4). Each bin in the CSV is a Hann-windowed, amplitude-normalised tone rms (µV).
· Tones: read the exact bin (5 Hz resolution), not the maximum within ±5 Hz (that would pick up leakage of the 160 Hz peak at 155 Hz into 150 Hz).
· Wideband integral: summing an amplitude-normalised spectrum overestimates flat-noise power; divide by the Hann ENBW of 1.5 bins.
· Audibility: Eq. 2-17, HD 800 S sensitivity 102 dB SPL/V (rated) and 105.5 dB SPL/V (third-party measurement).
· Alias estimate: at 50 kSa/s with 20 MHz analog bandwidth, MHz-range wideband pickup folds into 0–25 kHz."""
import numpy as np, pandas as pd
from common import *

ENBW = 1.5
ISO_F = np.array([20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000])
ISO_T = np.array([78.5, 68.7, 59.5, 51.1, 44.0, 37.5, 31.5, 26.5, 22.1, 17.9, 14.4, 11.4, 8.6, 6.2, 4.4, 3.0, 2.2, 2.4])
thr = lambda f: float(np.interp(np.log(f), np.log(ISO_F), ISO_T))

def spec(fn): d = pd.read_csv(ex(fn)); return d.f_Hz.values, d.rms_uV.values
def at(f, a, f0): return float(a[np.argmin(abs(f - f0))])
def band(f, a, lo=10, hi=1000):
    m = (f > lo) & (f <= hi); return float(np.sqrt(np.sum(a[m]**2)/ENBW))
def floor_med(f, a, lo=200, hi=1000):
    m = (f > lo) & (f <= hi); return float(np.median(a[m]))

STEPS = [('1 baseline', 'D8b_step1.csv'), ('2 USB unplugged', 'D8b_step2.csv'), ('3 refresh 60 Hz', 'D8b_step3.csv'),
         ('4 VRDS-701 off', 'D8b_step5.csv'), ('5 scope moved 2 m', 'D8b_step4_far2m.csv'), ('6 XLR unplugged', 'D8b_step6.csv'),
         ('(repeat baseline)', 'D8b_step3_at160Hz_unintended.csv')]
TONES = [50, 150, 160, 320, 480, 640, 800, 835]

def run(R):
    out = {'s4': [], 'd8': [], 'd0': {}}
    for lab, fn in STEPS:
        f, a = spec(fn)
        row = {'step': lab, **{str(t): at(f, a, t) for t in TONES}, 'band': band(f, a), 'band_noenbw': band(f, a)*np.sqrt(ENBW),
               'floor': floor_med(f, a)}
        out['s4'].append(row)
    f, a = spec('D8b_step3.csv'); out['s4_60'] = {str(t): at(f, a, t) for t in (60, 120, 180, 240, 300, 360, 420)}
    # spike at 830–850 Hz
    f, a = spec('D8b_step6.csv'); m = (f > 700) & (f < 1000); out['spike'] = {'f': float(f[m][np.argmax(a[m])]), 'uV': float(a[m].max())}
    out['spike_all'] = {lab: float(at(*spec(fn), out['spike']['f'])) for lab, fn in STEPS[:6]}
    for lab, fn in (('A', 'D8_A.csv'), ('B', 'D8_B.csv'), ('A+XLR', 'D8_A_XLR.csv')):
        f, a = spec(fn); out['d8'].append({'state': lab, **{str(t): at(f, a, t) for t in (50, 100, 150, 160)}, 'band': band(f, a)})
    for ch, fn in (('CH1', 'D0_noise_floor_CH1_final.csv'), ('CH2', 'D0_noise_floor_CH2_final.csv')):
        f, a = spec(fn); out['d0'][ch] = {'floor': floor_med(f, a), '50': at(f, a, 50)}
    # mean rms per 5 Hz bin when 1.6 mV wideband (20 MHz) folds evenly into 0–25 kHz
    # rectangular window: 1600/√(25000/5) ≈ 22.6 µV per bin; for a tone-normalised Hann spectrum multiply by √ENBW
    out['alias_est_uV_per_bin_rect'] = float(1600/np.sqrt(25000/5))
    out['alias_est_uV_per_bin'] = float(1600/np.sqrt(25000/5)*np.sqrt(ENBW))
    aud = []
    s1 = out['s4'][0]
    for t in (160, 320, 480, 640, 800):
        v = s1[str(t)]; spl = 102 + 20*np.log10(v*1e-6)
        aud.append({'f': t, 'uV': v, 'spl102': spl, 'thr': thr(t), 'margin102': spl - thr(t), 'margin105': spl + 3.5 - thr(t)})
    out['aud'] = aud
    R.put('noise', out); return out

if __name__ == '__main__':
    R = Results(); o = run(R)
    for r in o['s4']: print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
    print('60 series', {k: round(v, 1) for k, v in o['s4_60'].items()})
    print('spike', o['spike'], {k: round(v, 1) for k, v in o['spike_all'].items()})
    for r in o['d8']: print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
    print('d0', o['d0'], 'alias est', round(o['alias_est_uV_per_bin'], 1))
    for r in o['aud']: print({k: round(v, 1) for k, v in r.items()})
