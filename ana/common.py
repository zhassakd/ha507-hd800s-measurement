# -*- coding: utf-8 -*-
"""common.py — shared constants, data loading, sine fit, impedance recomputation. Every analysis starts from the raw CSV files."""
import os, json
import numpy as np, pandas as pd

ROOT = os.environ.get('HIFI_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
EX = os.path.join(ROOT, 'experiment')
OUT = os.path.join(ROOT, 'ana', 'out'); os.makedirs(OUT, exist_ok=True)

# --- measured component values (Table 3-2; multimeter, 0.070 Ω lead resistance subtracted) ---
RS = 993.83                      # series resistor for impedance measurement
R300_L, R300_R = 303.73, 296.97  # single-ended dummy loads
R33_L, R33_R = 32.865, 32.694
RC_BOX = 0.255                   # breakout-box lead loop resistance (L)
R_HOT_L, R_HOT_R, R_GND = 0.138, 0.171, 0.044
# DT4282 resistance (600 Ω range): ±0.03 % rdg ±2 dgt (0.01 Ω) -> error limit about 0.02 Ω
U_R_SMALL = 0.02 / np.sqrt(3)

def ex(fn): return os.path.join(EX, fn)

def load_z(fn, rs=RS):
    """Recompute complex impedance from raw V1, V2 and phase (the acquisition script used 1003.73 Ω; here 993.83 Ω is always used)."""
    d = pd.read_csv(ex(fn))
    H = d.V2_Vrms / d.V1_Vrms * np.exp(1j * np.deg2rad(d.phase_H_deg))
    Z = rs * H / (1 - H)
    return d.f_Hz.values, Z.values

def z_interp(f0, Z0, f):
    re = np.interp(np.log(f), np.log(f0), Z0.real); im = np.interp(np.log(f), np.log(f0), Z0.imag)
    return re + 1j * im

def sine_fit(t, y, f):
    """y ≈ a cos(2πft) + b sin(2πft) + c; returns complex amplitude A (peak, cosine phase convention)."""
    w = 2 * np.pi * f * t
    M = np.c_[np.cos(w), np.sin(w), np.ones_like(t)]
    (a, b, c), *_ = np.linalg.lstsq(M, y, rcond=None)
    return a - 1j * b

class Results:
    def __init__(self): self.d = {}
    def put(self, key, val): self.d[key] = val
    def save(self):
        json.dump(self.d, open(os.path.join(OUT, 'results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
