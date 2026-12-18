# -*- coding: utf-8 -*-
"""a_z.py — headphone impedance: recompute Z from raw voltages (R_s = 993.83 Ω) and compare four lumped-parameter models.
  LR2         : Ze = Re + jωLe·R2/(R2 + jωLe)                    (Eq. 2-6)
  LR2+A       : acoustic resistance Ra ∥ acoustic mass Ma in series with the mechanical branch (Eq. 2-8)
  Leach       : Ze = Re + K(jω)^n(semi-inductance / fractional-order model [9])
  Leach+A     : Leach inductance + acoustic branch
Fit target: sum of squared residuals of ln|Z| and arg Z (20 Hz–20 kHz).
Information criteria use the effective sample size n_eff = n(1−ρ1)/(1+ρ1) (ρ1 = lag-1 autocorrelation of the LR2 residuals, shared by all models);
parameter standard deviations use a block bootstrap (block length 40 points, 200 resamples) to keep the correlation of residuals in frequency."""
import numpy as np
from scipy.optimize import least_squares
from common import *

M = 3.0e-4   # fixed Mms (kg); only affects the absolute values of Bl and Cms

def mech(f, fs, Qms, Qes, Re, ra=None, ma=None):
    w = 2*np.pi*f; ws = 2*np.pi*fs
    Cms = 1/(ws**2*M); Rms = ws*M/Qms; Bl2 = ws*M*Re/Qes
    Zm = Rms + 1j*(w*M - 1/(w*Cms))
    if ra is not None:
        Ra = ra*ws*M; Ma = ma*M
        Zm = Zm + Ra*1j*w*Ma/(Ra + 1j*w*Ma)
    return Bl2/Zm

MODELS = {
 'LR2':     (['Re','Le','R2','fs','Qms','Qes'],
             lambda f,p: p[0] + 1j*2*np.pi*f*p[1]*p[2]/(p[2]+1j*2*np.pi*f*p[1]) + mech(f,p[3],p[4],p[5],p[0])),
 'LR2+A':   (['Re','Le','R2','fs','Qms','Qes','ra','ma'],
             lambda f,p: p[0] + 1j*2*np.pi*f*p[1]*p[2]/(p[2]+1j*2*np.pi*f*p[1]) + mech(f,p[3],p[4],p[5],p[0],p[6],p[7])),
 'Leach':   (['Re','K','n','fs','Qms','Qes'],
             lambda f,p: p[0] + p[1]*(1j*2*np.pi*f)**p[2] + mech(f,p[3],p[4],p[5],p[0])),
 'Leach+A': (['Re','K','n','fs','Qms','Qes','ra','ma'],
             lambda f,p: p[0] + p[1]*(1j*2*np.pi*f)**p[2] + mech(f,p[3],p[4],p[5],p[0],p[6],p[7])),
}

def bounds(model, hd):
    if hd:
        b = {'Re':(200,500),'Le':(1e-5,2e-2),'R2':(10,1e5),'K':(1e-4,100),'n':(0.3,1.0),'fs':(50,300),'Qms':(0.1,20),'Qes':(0.05,50),'ra':(1e-3,1e3),'ma':(1e-3,1e3)}
        p0 = {'Re':340,'Le':1.6e-3,'R2':350,'K':0.3,'n':0.6,'fs':120,'Qms':0.7,'Qes':0.5,'ra':1,'ma':1}
    else:
        b = {'Re':(10,60),'Le':(1e-7,5e-3),'R2':(1,1e5),'K':(1e-6,10),'n':(0.3,1.0),'fs':(20,300),'Qms':(0.05,20),'Qes':(0.05,50),'ra':(1e-3,1e3),'ma':(1e-3,1e3)}
        p0 = {'Re':26,'Le':6e-5,'R2':50,'K':0.01,'n':0.6,'fs':65,'Qms':0.8,'Qes':1.8,'ra':1,'ma':1}
    names = MODELS[model][0]
    return [p0[k] for k in names], [b[k][0] for k in names], [b[k][1] for k in names]

def resid(model, p, f, Z):
    z = MODELS[model][1](f, p)
    return np.r_[np.log(abs(z)) - np.log(abs(Z)), np.angle(z) - np.angle(Z)]

def fit(model, f, Z, hd, p0=None):
    q0, lo, hi = bounds(model, hd)
    if p0 is not None: q0 = list(p0)
    best = None
    for k in (1.0, 0.5, 2.0):
        s = np.clip(np.array(q0, float)*np.r_[1, k, np.ones(len(q0)-2)], np.array(lo)*1.0001, np.array(hi)*0.9999)
        r = least_squares(lambda p: resid(model, p, f, Z), s, bounds=(lo, hi), x_scale=np.abs(s), max_nfev=20000, xtol=1e-12, ftol=1e-12)
        if best is None or r.cost < best.cost: best = r
    return best

def neff(res):
    out = 0
    for part in (res[:len(res)//2], res[len(res)//2:]):
        rho = np.corrcoef(part[:-1], part[1:])[0, 1]
        out += len(part)*(1-rho)/(1+rho)
    return out

def block_boot(model, f, Z, r, hd, nb=200, L=40, seed=0):
    rng = np.random.default_rng(seed); m = len(f)
    zf = MODELS[model][1](f, r.x); res = r.fun
    out = []
    for _ in range(nb):
        idx = np.concatenate([np.arange(s, s+L) for s in rng.integers(0, m-L, m//L+1)])[:m]
        Zb = np.exp(np.log(abs(zf)) + res[:m][idx]) * np.exp(1j*(np.angle(zf) + res[m:][idx]))
        out.append(fit(model, f, Zb, hd, r.x).x)
    return np.array(out)

def run(R, boot=True):
    sets = [('HD_L','D10_L.csv',True), ('HD_R','D10_R.csv',True), ('MV1_L','D10_MV1_L.csv',False), ('MV1_R','D10_MV1_R.csv',False)]
    # calibration
    f, Zc = load_z('D10_cal.csv')
    R.put('z_cal', {'median': float(np.median(abs(Zc))), 'sd': float(np.std(abs(Zc))), 'phase_sd_deg': float(np.std(np.angle(Zc, deg=True))),
                    'rel_err_pct': float(100*(np.median(abs(Zc))/R300_L-1))})
    res_all = {}
    for name, fn, hd in sets:
        f0, Z0 = load_z(fn)
        m = f0 <= 20000; f, Z = f0[m], Z0[m]
        d = {'peak': [float(abs(Z0).max()), float(f0[abs(Z0).argmax()])],
             'z1k': [float(abs(z_interp(f0, Z0, np.array([1000.]))[0])), float(np.angle(z_interp(f0, Z0, np.array([1000.]))[0], deg=True))]}
        lo_ = (f0 > 300)
        d['trough'] = [float(abs(Z0[lo_]).min()), float(f0[lo_][abs(Z0[lo_]).argmin()])]
        fits = {}; ne = None
        for model in MODELS:
            r = fit(model, f, Z, hd)
            n = len(r.fun); rss = float(np.sum(r.fun**2)); k = len(r.x)
            if ne is None: ne = neff(r.fun)      # effective sample size from the LR2 residuals, shared by all models
            e = abs(MODELS[model][1](f, r.x))/abs(Z) - 1
            fits[model] = {'p': dict(zip(MODELS[model][0], map(float, r.x))), 'rms': float(np.sqrt(rss/n)),
                           'err_pct': [float(100*e.min()), float(100*e.max())], 'n': n, 'n_eff': float(ne),
                           'aic_eff': float(ne*np.log(rss/n) + 2*k), 'bic_eff': float(ne*np.log(rss/n) + k*np.log(ne)),
                           'aic_naive': float(n*np.log(rss/n) + 2*k)}
            if boot and model == 'LR2':
                bs = block_boot(model, f, Z, r, hd)
                fits[model]['sd'] = dict(zip(MODELS[model][0], map(float, bs.std(axis=0))))
            if model in ('LR2', 'Leach'):
                w = 2*np.pi*d['trough'][1]      # each channel at its own impedance minimum (HD L 2261 Hz, R 1942 Hz)
                if model == 'LR2':
                    Re, Le, R2 = r.x[:3]; ze = 1j*w*Le*R2/(R2+1j*w*Le)
                else:
                    ze = r.x[1]*(1j*w)**r.x[2]
                fits[model]['Re_ind_trough'] = float(ze.real)
        d['fits'] = fits
        res_all[name] = d
    R.put('z', res_all)
    return res_all

if __name__ == '__main__':
    R = Results(); out = run(R); R.save()
    for k, v in out.items():
        print(k, 'peak', np.round(v['peak'], 1), 'z1k', np.round(v['z1k'], 2))
        for m, fx in v['fits'].items():
            print('  %-8s rms %.4f err %+.1f..%+.1f n_eff %.0f AICeff %.0f' % (m, fx['rms'], *fx['err_pct'], fx['n_eff'], fx['aic_eff']),
                  {a: round(b, 4) for a, b in fx['p'].items()})
