# -*- coding: utf-8 -*-
"""a_zo.py — output impedance: two-wire 33 Ω method (Experiment 3) and four-wire method (Eq. 3-6), with a GUM uncertainty budget (Eqs. 3-7, 3-8).
DT4282 AC voltage: 60 mV range ±40 dgt (1 dgt = 0.001 mV), 600 mV range ±25 dgt (0.01 mV), 6 V range ±25 dgt (0.0001 V);
for a ratio of two readings on the same range the % rdg term cancels and only the digit term remains. Resistance: ±0.03 % rdg ±2 dgt (0.01 Ω)."""
import numpy as np
from common import *

# condition, channel, RL, V_open (V), V_L (V), 1 dgt (V), number of dgt, r_hot
FOURW = [
 ('L Low 1/2', 'L', R33_L, 18.410e-3, 16.596e-3, 1e-6, 40, R_HOT_L),
 ('L Mid 1/2', 'L', R33_L, 37.006e-3, 33.365e-3, 1e-6, 40, R_HOT_L),
 ('L High 1/2', 'L', R33_L, 74.03e-3, 66.747e-3, 1e-5, 25, R_HOT_L),   # the last digit of 66.747 does not match the 600 mV range resolution; see report
 ('R Low 1/2', 'R', R33_R, 18.263e-3, 16.442e-3, 1e-6, 40, R_HOT_R),
 ('R Mid 1/2', 'R', R33_R, 36.678e-3, 33.038e-3, 1e-6, 40, R_HOT_R),
 ('R High 1/2', 'R', R33_R, 73.35e-3, 66.03e-3, 1e-5, 25, R_HOT_R),
 ('R Low full', 'R', R33_R, 545.18e-3, 491.10e-3, 1e-5, 25, R_HOT_R),
 ('R Mid full', 'R', R33_R, 1.0852, 0.9770, 1e-4, 25, R_HOT_R),
 ('R High full', 'R', R33_R, 1.0853, 0.9770, 1e-4, 25, R_HOT_R)]
TWOW = [('L two-wire', R33_L, 10.686e-3, 9.640e-3, 0.255), ('R two-wire', R33_R, 10.639e-3, 9.585e-3, 0.274)]

def u_rl(R): return (0.0003*R + 0.02)/np.sqrt(3)

def run(R):
    rows = []
    for lab, ch, RL, Vo, VL, res, dg, rh in FOURW:
        z = RL*(Vo/VL - 1) - rh - R_GND
        ud = dg*res/np.sqrt(3)
        c_o, c_l = RL/VL, -RL*Vo/VL**2                     # Eq. 3-8
        u_v = np.hypot(c_o*ud, c_l*ud)
        u_RL = (Vo/VL - 1)*u_rl(RL)
        u_path = np.sqrt(2)*U_R_SMALL                     # one resistance measurement each for r_hot and r_g
        u_lead = 2*U_R_SMALL                              # both had the same 0.070 Ω lead resistance subtracted (fully correlated)
        uc = np.sqrt(u_v**2 + u_RL**2 + u_path**2 + u_lead**2)
        rows.append({'cond': lab, 'z': z, 'u_v': u_v, 'u_RL': u_RL, 'u_path': np.hypot(u_path, u_lead), 'uc': uc})
    Z = np.array([r['z'] for r in rows]); U = np.array([r['uc'] for r in rows]); Uv = np.array([r['u_v'] for r in rows])
    w = 1/Uv**2; zbar = float(np.sum(w*Z)/np.sum(w))
    chi2 = float(np.sum(((Z - zbar)/Uv)**2))
    u_sys = float(np.hypot(rows[0]['u_path'], np.median([r['u_RL'] for r in rows])))
    u_stat = float(1/np.sqrt(np.sum(w)))
    u_tot = float(np.hypot(u_sys, u_stat))
    two = []
    for lab, RL, Vo, VL, rc in TWOW:
        z = RL*(Vo/VL - 1) - rc; ud = 40e-6/np.sqrt(3)
        uc = np.sqrt((RL/VL*ud)**2 + (RL*Vo/VL**2*ud)**2 + ((Vo/VL-1)*u_rl(RL))**2 + (2*U_R_SMALL)**2)
        two.append({'cond': lab, 'z': z, 'uc': uc})
    R.put('zo', {'fourwire': rows, 'twowire': two, 'wmean': zbar, 'chi2': chi2, 'dof': len(Z)-1, 'sd': float(Z.std(ddof=1)),
                 'u_stat': u_stat, 'u_sys': u_sys, 'u_tot': u_tot})
    return rows, two

if __name__ == '__main__':
    R = Results(); rows, two = run(R)
    for r in rows: print('%-11s %.3f  u_v %.3f u_RL %.4f u_path %.4f uc %.3f' % (r['cond'], r['z'], r['u_v'], r['u_RL'], r['u_path'], r['uc']))
    for r in two: print(r)
    d = R.d['zo']; print('wmean %.3f chi2 %.2f/%d sd %.4f u_stat %.4f u_sys %.4f u_tot %.4f (k=2: %.3f)' % (d['wmean'], d['chi2'], d['dof'], d['sd'], d['u_stat'], d['u_sys'], d['u_tot'], 2*d['u_tot']))
