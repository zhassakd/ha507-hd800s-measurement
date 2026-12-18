# -*- coding: utf-8 -*-
"""a_xt.py — crosstalk (follow-up S3): drive current from the measured load resistance, sleeve voltage corrected for the victim-side divider,
|V_g| = |V_x|·(R_x + Z_hot)/R_x, |Z_g| = |V_g|/|I_drv|; then fit |Z_g|² = R_g² + (2πf L_g)² (Eq. 2-5)."""
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from common import *

Z_HOT = 3.39 - 0.23      # estimate of the hot-side impedance (Ω), used only for the small victim-side correction

def run(R):
    d = pd.read_csv(ex('D11_crosstalk.csv'))
    d = d[d.drive.isin(['L', 'R'])].copy()
    def rl(row, side):
        load = row.loadL if side == 'L' else row.loadR
        if int(load) == 300: return R300_L if side == 'L' else R300_R
        return R33_L if side == 'L' else R33_R
    rows = []
    for _, r in d.iterrows():
        Rd = rl(r, r.drive); Rx = rl(r, 'R' if r.drive == 'L' else 'L')
        I = r.V_drv_Vrms/Rd; Vg = r.V_x_Vrms*(Rx + Z_HOT)/Rx
        rows.append({'load': f'{int(r.loadL)}/{int(r.loadR)}', 'drive': r.drive, 'f': float(r.f_Hz), 'Vdrv': float(r.V_drv_Vrms),
                     'Vx_mV': float(r.V_x_Vrms*1e3), 'xt_dB': float(r.xtalk_dB), 'I_mA': float(I*1e3), 'Zg': float(Vg/I),
                     'Zg_nominal': float(r.V_x_Vrms/(r.V_drv_Vrms/float(300 if int(r.loadL if r.drive=='L' else r.loadR)==300 else 33)))})
    f = np.array([x['f'] for x in rows]); zg = np.array([x['Zg'] for x in rows])
    p = least_squares(lambda p: np.hypot(p[0], 2*np.pi*f*p[1]) - zg, [0.23, 5e-6]).x
    res = zg - np.hypot(p[0], 2*np.pi*f*p[1])
    # preliminary runs (low drive level)
    pre = []
    for fn in ('D11_crosstalk_attempt1_lowdrive.csv', 'D11_crosstalk_attempt2_lowdrive.csv'):
        x = pd.read_csv(ex(fn)); pre += [{'f': float(a.f_Hz), 'Vdrv': float(a.V_drv_Vrms), 'xt_dB': float(a.xtalk_dB)} for _, a in x.iterrows()]
    R.put('xt', {'rows': rows, 'Rg': float(p[0]), 'Lg_uH': float(p[1]*1e6), 'fit_rms': float(np.sqrt(np.mean(res**2))), 'pre': pre})
    return rows, p

def predict(Zhp, f, Rg, Lg):
    return 20*np.log10(np.abs((Rg + 1j*2*np.pi*f*Lg)/Zhp))

if __name__ == '__main__':
    R = Results(); rows, p = run(R)
    for x in rows: print(x)
    print('Rg %.4f Lg %.2f uH rms %.4f' % (p[0], p[1]*1e6, R.d['xt']['fit_rms']))
    fH, ZH = load_z('D10_L.csv'); fM, ZM = load_z('D10_MV1_L.csv')
    for nm, f0, Z0 in (('HD', fH, ZH), ('MV1', fM, ZM)):
        print(nm, [round(float(predict(z_interp(f0, Z0, np.array([ff]))[0], ff, *p)), 1) for ff in (100, 1000, 10000)])
