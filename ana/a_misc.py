# -*- coding: utf-8 -*-
"""a_misc.py — frequency response and source correction (Experiment 5, follow-up S2, Eq. 4-1), channel balance (Experiment 9),
and low-frequency comparison with public ear-simulator responses (Eq. 2-11)."""
import os, numpy as np, pandas as pd
from scipy import stats
from scipy.optimize import minimize_scalar
from common import *

def fr(R):
    L = pd.read_csv(ex('D5_L.csv')); Rr = pd.read_csv(ex('D5_R.csv')); A = pd.read_csv(ex('D5b_awg.csv'))
    out = {}
    for n, d in (('L', L), ('R', Rr)):
        a = np.interp(np.log(d.f_Hz), np.log(A.f_Hz), A.rel_1k_dB); r = d.rel_1k_dB - a
        out[n] = {'raw': [float(d.rel_1k_dB.min()), float(d.rel_1k_dB.max())], 'resid': [float(r.min()), float(r.max())],
                  'resid_sd': float(r.std()), 'slope_per_dec': float(np.polyfit(np.log10(d.f_Hz), r, 1)[0]),
                  'rep_med': float(d.repeat_range_dB.median()), 'rep_max': float(d.repeat_range_dB.max())}
    out['awg'] = {str(f): float(np.interp(np.log(f), np.log(A.f_Hz), A.rel_1k_dB)) for f in (5000, 10000, 20000)}
    lr = 20*np.log10(L.vout_vrms/Rr.vout_vrms); out['LR_gain'] = [float(np.median(lr)), float(lr.min()), float(lr.max())]
    R.put('fr', out); return out

def bal(R):
    d = pd.read_csv(ex('D9_sweep3_LR.csv'))
    d = d[(d.scale1 == d.scale2) & (d.vl > 0.005) & (d.vr > 0.005)].copy()
    d['r'] = 20*np.log10(d.vl/d.vr); d = d[abs(d.r) < 0.3]
    s = stats.linregress(np.log10(d.vl), d.r)
    bins = [(0.005, 0.05), (0.05, 0.3), (0.3, 2), (2, 12)]
    seg = [{'lo': a, 'hi': b, 'n': int(((d.vl > a) & (d.vl <= b)).sum()), 'mean': float(d.r[(d.vl > a) & (d.vl <= b)].mean()),
            'sd': float(d.r[(d.vl > a) & (d.vl <= b)].std())} for a, b in bins]
    # allow a gain offset per vertical range, then estimate a common slope (removes oscilloscope range errors)
    sc = sorted(d.scale1.unique()); x = np.log10(d.vl.values); y = d.r.values
    D = np.column_stack([(d.scale1.values == v).astype(float) for v in sc])
    X = np.column_stack([x, D]); b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X@b
    cov = (e@e/(len(y) - X.shape[1]))*np.linalg.inv(X.T@X)
    b0 = np.linalg.lstsq(D, y, rcond=None)[0]; e0 = y - D@b0
    X1 = np.column_stack([x, np.ones_like(x)]); e1 = y - X1@np.linalg.lstsq(X1, y, rcond=None)[0]
    tval = b[0]/np.sqrt(cov[0, 0]); pval = 2*stats.t.sf(abs(tval), len(y) - X.shape[1])
    byscale = [{'scale': float(v), 'n': int((d.scale1 == v).sum()), 'vmin': float(d.vl[d.scale1 == v].min()),
                'vmax': float(d.vl[d.scale1 == v].max()), 'mean': float(d.r[d.scale1 == v].mean()),
                'sd': float(d.r[d.scale1 == v].std())} for v in sc]
    scal = {'slope': float(b[0]), 'slope_se': float(np.sqrt(cov[0, 0])), 'p': float(pval), 'rss_both': float(e@e),
            'rss_scale_only': float(e0@e0), 'rss_slope_only': float(e1@e1), 'rss_total': float(((y - y.mean())**2).sum()),
            'byscale': byscale}
    src = 20*np.log10(197.83/196.44)
    d[['vl', 'r', 'scale1']].to_csv(os.path.join(OUT, 'd9_clean.csv'), index=False)
    R.put('bal', {'n': len(d), 'slope': float(s.slope), 'slope_se': float(s.stderr), 'p': float(s.pvalue), 'mean': float(d.r.mean()),
                  'sd': float(d.r.std()), 'src': float(src), 'amp_mean': float(d.r.mean() - src), 'seg': seg, 'scale_model': scal})
    return R.d['bal']

EXT = [('oratory1990 (GRAS 43AG)', 'oratory1990 HD 800 S.csv'), ('RTINGS (B&K 5128)', 'rtings 5128 HD 800 S.csv'),
       ('Innerfidelity', 'Innerfidelity HD 800 S.csv'), ('Innerfidelity (01067)', 'Innerfidelity HD 800 S 01067.csv'),
       ('Innerfidelity (01070)', 'Innerfidelity HD 800 S 01070.csv'), ('HypetheSonics', 'HypetheSonics HD 800 S.csv'),
       ('kr0mka', 'kr0mka HD 800 S.csv')]

def ext(R, lr2, zo=3.39):
    """lr2: dict of HD 800 S (L) LR2 parameters from a_z."""
    f = np.geomspace(20, 1000, 200)
    p = lr2; Mms = 3e-4
    w = 2*np.pi*f; ws = 2*np.pi*p['fs']; Cms = 1/(ws**2*Mms); Rms = ws*Mms/p['Qms']; Bl = np.sqrt(ws*Mms*p['Re']/p['Qes'])
    Zm = Rms + 1j*(w*Mms - 1/(w*Cms)); ZL = 1j*w*p['Le']*p['R2']/(p['R2'] + 1j*w*p['Le'])
    v = Bl/(p['Re'] + ZL + Bl**2/Zm + zo)/Zm
    data = {}
    for lab, fn in EXT:
        d = pd.read_csv(os.path.join(ROOT, 'ext_fr', fn)); y = np.interp(np.log(f), np.log(d.frequency), d.raw); data[lab] = y - y.mean()
    main = [EXT[0][0], EXT[1][0], EXT[2][0]]
    avg = np.mean([data[k] for k in main], axis=0)
    mdl = lambda fc: (lambda m: m - m.mean())(20*np.log10(np.abs(v*(1 + 1j*f/fc))))
    r = minimize_scalar(lambda fc: np.sqrt(np.mean((mdl(fc) - avg)**2)), bounds=(50, 3000), method='bounded'); fc = r.x
    per = {k: {'rms': float(np.sqrt(np.mean((y - mdl(fc))**2))), 'max': float(np.max(np.abs(y - mdl(fc))))} for k, y in data.items()}
    # fit f_c to each data set separately
    per_fit = {}
    for k, y in data.items():
        rr = minimize_scalar(lambda fc: np.sqrt(np.mean((mdl(fc) - y)**2)), bounds=(50, 3000), method='bounded')
        per_fit[k] = {'fc': float(rr.x), 'rms': float(rr.fun)}
    vel = (lambda m: m - m.mean())(20*np.log10(np.abs(v))); acc = (lambda m: m - m.mean())(20*np.log10(np.abs(v*f)))
    out = {'fc': float(fc), 'rms_avg': float(r.fun), 'per': per, 'per_fit': per_fit,
           'rms_vel': float(np.sqrt(np.mean((vel - avg)**2))), 'rms_acc': float(np.sqrt(np.mean((acc - avg)**2)))}
    np.save(os.path.join(OUT, 'ext_curves.npy'), {'f': f, 'data': data, 'model': mdl(fc), 'vel': vel, 'acc': acc}, allow_pickle=True)
    R.put('ext', out); return out

if __name__ == '__main__':
    R = Results(); print(fr(R)); print(bal(R))
