# -*- coding: utf-8 -*-
"""run_all.py — re-run the whole analysis from raw data and draw every data figure.
Usage: python ana/run_all.py   (from the repository root; needs experiment/ and ext_fr/)
Output: ana/out/results.json and ana/out/*.png"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import *
import a_z, a_zo, a_xt, a_d7, a_d4, a_sq, a_noise, a_misc

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.grid': True, 'grid.alpha': .3, 'axes.unicode_minus': False})
C1, C2, C3, C4 = '#2a6fb0', '#c4522a', '#3a8f5a', '#7a5aa8'
P = lambda n: os.path.join(OUT, n)
ZO = 3.39
def logx(ax, ticks=(20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000)):
    ax.set_xticks(ticks); ax.set_xticklabels([('%gk' % (t/1000)) if t >= 1000 else str(t) for t in ticks]); ax.minorticks_off()

R = Results()
print('z ...'); Zr = a_z.run(R)
print('zo ...'); a_zo.run(R)
print('xt ...'); a_xt.run(R)
print('d7 ...'); a_d7.run(R)
print('d4 ...'); a_d4.run(R)
print('sq ...'); a_sq.run(R)
print('noise ...'); a_noise.run(R)
print('fr/bal/ext ...'); a_misc.fr(R); a_misc.bal(R); a_misc.ext(R, Zr['HD_L']['fits']['LR2']['p'], ZO)
R.save()
d = R.d

# ---- figure: clipping THD ----
L = np.load(P('d4_L.npy')); Rr = np.load(P('d4_R.npy'))
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for arr, c, lab in ((L, C1, 'L'), (Rr, C2, 'R')):
    a = arr[arr[:, 0] > 11.5]; ax.semilogy(a[:, 0], a[:, 1], '.', ms=2, color=c, alpha=.5, label=f'{lab} (per frame)')
ax.axhline(1, color='k', lw=.8, ls='--'); ax.set_xlabel('Output voltage / V rms'); ax.set_ylabel('THD (H2–H9) / %'); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(P('g_thd.png'), dpi=200); plt.close(fig)

# ---- figure: impedance models ----
fig, axs = plt.subplots(2, 2, figsize=(7.4, 4.8), gridspec_kw={'height_ratios': [3, 1.4]}, sharex='col')
for j, (key, fn, hd, title) in enumerate((('HD_L', 'D10_L.csv', True, 'HD 800 S (L)'), ('MV1_L', 'D10_MV1_L.csv', False, 'MDR-MV1 (L)'))):
    f0, Z0 = load_z(fn); m = f0 <= 20000; f, Z = f0[m], Z0[m]
    a = axs[0, j]; b = axs[1, j]
    a.loglog(f, abs(Z), color='0.55', lw=2.5, label='Measured')
    for mdl, c, ls in (('LR2', C1, '-'), ('LR2+A', C2, '--'), ('Leach+A', C3, ':')):
        p = list(Zr[key]['fits'][mdl]['p'].values()); zm = a_z.MODELS[mdl][1](f, p)
        a.loglog(f, abs(zm), color=c, ls=ls, lw=1.1, label=mdl); b.semilogx(f, 100*(abs(zm)/abs(Z) - 1), color=c, ls=ls, lw=1)
    t = [300, 400, 500, 600, 800] if hd else [20, 25, 30, 40]
    a.set_yticks(t); a.set_yticklabels(map(str, t)); a.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a.set_title(title); a.set_ylabel('|Z| / Ω'); a.legend(fontsize=7); b.set_ylabel('Error / %'); b.set_xlabel('Frequency / Hz'); logx(b, (20, 100, 1000, 10000))
fig.tight_layout(); fig.savefig(P('g_zfit.png'), dpi=200); plt.close(fig)

# ---- figure: impedance of both headphones ----
fig, ax = plt.subplots(2, 1, figsize=(6.4, 4.6), sharex=True)
for fn, c, lab in (('D10_L.csv', C1, 'HD 800 S L'), ('D10_R.csv', C3, 'HD 800 S R'), ('D10_MV1_L.csv', C2, 'MDR-MV1 L'), ('D10_MV1_R.csv', C4, 'MDR-MV1 R')):
    f, Z = load_z(fn); ax[0].loglog(f, abs(Z), color=c, lw=1, label=lab); ax[1].semilogx(f, np.angle(Z, deg=True), color=c, lw=1)
ax[0].set_ylabel('|Z| / Ω'); ax[0].legend(fontsize=7, ncol=2); ax[0].set_yticks([20, 30, 50, 100, 200, 300, 500, 800]); ax[0].set_yticklabels(['20', '30', '50', '100', '200', '300', '500', '800']); ax[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax[1].set_ylabel('Phase / °'); ax[1].set_xlabel('Frequency / Hz'); logx(ax[1], (20, 100, 1000, 10000))
fig.tight_layout(); fig.savefig(P('g_z.png'), dpi=200); plt.close(fig)

# ---- figure: Experiment 7 ----
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2))
for a, (nm, fn) in zip(axs, (('HD', 'D10_L.csv'), ('MV1', 'D10_MV1_L.csv'))):
    r = d['d7'][nm]; f0, Z0 = load_z(fn); ff = np.geomspace(20, 1250, 200); Zf = z_interp(f0, Z0, ff)
    a.semilogx(a_d7.FB, r['dev'], 'o', ms=4, color=C1, label='Measured (17 frequencies)')
    a.semilogx(ff, a_d7.model(ZO, 0, Zf), 'k-', lw=1.2, label=f'Eq. (2-9), $Z_{{out}}$ = {ZO} Ω')
    a.semilogx(ff, a_d7.model(r['fixed']['zo'], 0, Zf), '--', color=C2, lw=1.2, label='Best fit %.2f Ω' % r['fixed']['zo'])
    if nm == 'MV1':
        s = r['series']; a.semilogx(ff, a_d7.model(ZO, s['g'], Zf, a_d7.RC_BOX, s['rser']), ':', color=C3, lw=1.4,
                                    label='%.2f Ω + series %.1f Ω' % (ZO, s['rser']))
    a.set_title('HD 800 S' if nm == 'HD' else 'MDR-MV1'); a.set_xlabel('Frequency / Hz'); a.set_ylabel('Voltage relative to 300 Ω / dB'); a.legend(fontsize=6.5); logx(a, (20, 50, 100, 200, 500, 1000))
fig.tight_layout(); fig.savefig(P('g_d7.png'), dpi=200); plt.close(fig)

# ---- figure: all output-impedance values ----
zo = d['zo']; items = [(x['cond'] + ' (−40 dBFS)', x['z'], x['uc'], C3) for x in zo['twowire']]
items += [('Four-wire ' + x['cond'], x['z'], x['uc'], C1) for x in zo['fourwire']]
h, m = d['d7']['HD'], d['d7']['MV1']
items += [('Exp. 7 inverse, HD 800 S', h['fixed']['zo'], (h['fixed']['ci'][1] - h['fixed']['ci'][0])/4, C2),
          ('Same, level drift allowed', h['free_g']['zo'], (h['free_g']['ci'][1] - h['free_g']['ci'][0])/4, C2),
          ('Exp. 7 inverse, MDR-MV1', m['fixed']['zo'], (m['fixed']['ci'][1] - m['fixed']['ci'][0])/4, C2)]
fig, ax = plt.subplots(figsize=(6.4, 4.4)); y = np.arange(len(items))[::-1]
for yi, (l, z, u, c) in zip(y, items): ax.errorbar(z, yi, xerr=2*u, fmt='o', color=c, ms=4, capsize=2)
zt, ut = zo['wmean'], 2*zo['u_tot']
ax.axvspan(zt - ut, zt + ut, color=C1, alpha=.12); ax.axvline(zt, color=C1, lw=.8)
ax.set_yticks(y); ax.set_yticklabels([i[0] for i in items], fontsize=7.5); ax.set_xlabel('$Z_{out}$ / Ω (error bars k = 2)'); ax.set_xlim(2.0, 3.8)
fig.tight_layout(); fig.savefig(P('g_zo.png'), dpi=200); plt.close(fig)

# ---- figure: crosstalk ----
xt = d['xt']; fig, ax = plt.subplots(figsize=(6.4, 3.6)); ff = np.geomspace(20, 20000, 300)
for load, c in (('300/300', C1), ('33/300', C2)):
    for dr, mk in (('L', 'o'), ('R', 's')):
        s = [x for x in xt['rows'] if x['load'] == load and x['drive'] == dr]
        if s: ax.semilogx([x['f'] for x in s], [x['xt_dB'] for x in s], mk, color=c, mfc=c if dr == 'L' else 'none', ms=6, label=f'Measured {load} Ω, drive {dr}')
    Rd = a_xt.R300_L if load == '300/300' else a_xt.R33_L
    ax.semilogx(ff, 20*np.log10(abs(xt['Rg'] + 2j*np.pi*ff*xt['Lg_uH']*1e-6)/Rd), ':', color=c, lw=1)
for fn, c, lab in (('D10_L.csv', C3, 'HD 800 S (estimate, Eqs. 2-4, 2-5)'), ('D10_MV1_L.csv', C4, 'MDR-MV1 (estimate, Eqs. 2-4, 2-5)')):
    f0, Z0 = load_z(fn); mm = f0 <= 20000
    ax.semilogx(f0[mm], a_xt.predict(Z0[mm], f0[mm], xt['Rg'], xt['Lg_uH']*1e-6), color=c, lw=1.4, label=lab)
ax.set_ylim(-75, -30); ax.set_xlabel('Frequency / Hz'); ax.set_ylabel('Crosstalk / dB'); logx(ax, (20, 100, 1000, 10000, 20000)); ax.legend(fontsize=7, ncol=2, loc='upper left')
fig.tight_layout(); fig.savefig(P('g_xt.png'), dpi=200); plt.close(fig)

# ---- figure: S4 noise ----
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for fn, c, lab in (('D8b_step1.csv', C2, '1 baseline (160 Hz refresh)'), ('D8b_step3.csv', C4, '3 refresh 60 Hz'), ('D8b_step2.csv', C3, '2 USB unplugged'), ('D8b_step6.csv', '0.5', '6 XLR unplugged')):
    f, a = a_noise.spec(fn); mm = (f >= 20) & (f <= 1000); ax.semilogy(f[mm], a[mm], color=c, lw=1, label=lab)
fb = np.linspace(40, 1000, 300); ax.semilogy(fb, [10**((a_noise.thr(x) - 102)/20)*1e6 for x in fb], 'k--', lw=1.1, label='Hearing-threshold voltage on HD 800 S (102 dB SPL/V)')
ax.set_xlim(20, 1000); ax.set_ylim(5, 300); ax.set_xlabel('Frequency / Hz'); ax.set_ylabel('Line amplitude / µV rms'); ax.legend(fontsize=7, ncol=2)
fig.tight_layout(); fig.savefig(P('g_s4.png'), dpi=200); plt.close(fig)

# ---- figure: square wave ----
w = pd.read_csv(ex('D6b_x10.csv')); w1 = pd.read_csv(ex('D6b_x1.csv'))
fig, ax = plt.subplots(figsize=(6.6, 3.6))
def norm(t, v):
    mid = (np.percentile(v, 95) + np.percentile(v, 5))/2; i0 = np.where((v[:-1] < mid) & (v[1:] >= mid))[0][0]
    lo = np.median(v[i0-150:i0-20]); hi = np.median(v[i0+120:i0+400]); y = (v - lo)/(hi - lo)
    return (t - t[i0])*1e6, y
for (vin, c) in zip((0.2, 0.5, 1.0, 2.0), (C1, C3, C2, C4)):
    s = w[w.vpp_in == vin]; tt, y = norm(s.t_s.values, s.V.values); ax.plot(tt, y, color=c, lw=1, label=f'×10, input {vin} Vpp')
s = w1[w1.vpp_in == 0.2] if 'vpp_in' in w1 else w1; tt, y = norm(s.t_s.values, s.V.values); ax.plot(tt, y, 'k:', lw=1, label='×1, input 0.2 Vpp')
q = d['sq']['x10_0.2']; tm = np.linspace(-0.5, 2.5, 400)
ym = a_sq.step2(tm*1e-6, 0, q['zeta'], q['fn_MHz']*1e6); t50 = tm[np.where(ym >= 0.5)[0][0]]
ax.plot(tm - t50, ym, color='k', lw=1.6, alpha=.6, label='Second-order model ζ = %.2f, fn = %.2f MHz' % (q['zeta'], q['fn_MHz']))
ax.set_xlim(-0.5, 2.5); ax.set_xlabel('Time from 50 % crossing / µs'); ax.set_ylabel('Normalised amplitude'); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(P('g_sq.png'), dpi=200); plt.close(fig)

# ---- figure: frequency-response correction ----
L5 = pd.read_csv(ex('D5_L.csv')); R5 = pd.read_csv(ex('D5_R.csv')); A5 = pd.read_csv(ex('D5b_awg.csv'))
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.semilogx(A5.f_Hz, A5.rel_1k_dB, color='0.4', lw=1.4, label='AWG alone (S2)')
ax.semilogx(L5.f_Hz, L5.rel_1k_dB, color=C1, lw=1, label='Experiment 5 measured (L)')
for dd, c, lab in ((L5, C2, 'AWG removed (L)'), (R5, C3, 'AWG removed (R)')):
    ax.semilogx(dd.f_Hz, dd.rel_1k_dB - np.interp(np.log(dd.f_Hz), np.log(A5.f_Hz), A5.rel_1k_dB), color=c, lw=1, label=lab)
ax.set_xlabel('Frequency / Hz'); ax.set_ylabel('Relative to 1 kHz / dB'); logx(ax, (20, 100, 1000, 10000, 20000)); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(P('g_fr.png'), dpi=200); plt.close(fig)

# ---- figure: channel balance ----
b = pd.read_csv(P('d9_clean.csv')); bb = d['bal']
fig, ax = plt.subplots(figsize=(6.4, 3.4))
cm = plt.get_cmap('viridis'); scs = sorted(b.scale1.unique()); sm = bb['scale_model']
for i, v in enumerate(scs):
    q = b[b.scale1 == v]; ax.semilogx(q.vl, q.r, '.', ms=4, color=cm(i/(len(scs)-1)), label='%g V/div' % v)
    ax.hlines(q.r.mean(), q.vl.min(), q.vl.max(), color=cm(i/(len(scs)-1)), lw=1.6)
ax.axhline(bb['src'], color='k', ls='--', lw=.9, label='VRDS-701 own L−R (%+.3f dB)' % bb['src'])
xx = np.geomspace(b.vl.min(), b.vl.max(), 50); s = np.polyfit(np.log10(b.vl), b.r, 1)
ax.semilogx(xx, np.polyval(s, np.log10(xx)), color=C2, lw=1, ls=':', label='Regression ignoring ranges, %.4f dB/decade' % bb['slope'])
ax.set_xlabel('L output voltage / V'); ax.set_ylabel('20 log$_{10}$(V$_L$/V$_R$) / dB'); ax.legend(fontsize=6, ncol=3)
fig.tight_layout(); fig.savefig(P('g_bal.png'), dpi=200); plt.close(fig)

# ---- figure: public acoustic data ----
e = np.load(P('ext_curves.npy'), allow_pickle=True).item(); ex_ = d['ext']
fig, ax = plt.subplots(figsize=(6.8, 3.8)); cols = [C1, C2, C3, C4, '#8c564b', '#e377c2', '#7f7f7f']
for c, (k, y) in zip(cols, e['data'].items()): ax.semilogx(e['f'], y, color=c, lw=.9, alpha=.8, label=k)
ax.semilogx(e['f'], e['model'], 'k', lw=2.2, label='Model: LR2 parameters × acoustic load (Eq. 2-11, $f_c$ = %.0f Hz)' % ex_['fc'])
ax.semilogx(e['f'], e['vel'], 'k--', lw=1, label='Model: pure velocity'); ax.semilogx(e['f'], e['acc'], 'k:', lw=1.2, label='Model: free-field acceleration')
ax.set_xlim(20, 1000); ax.set_ylim(-20, 10); logx(ax, (20, 30, 50, 100, 200, 300, 500, 1000))
ax.set_xlabel('Frequency / Hz'); ax.set_ylabel('Relative SPL / dB (20 Hz–1 kHz mean = 0)'); ax.legend(fontsize=6.5, loc='lower right')
fig.tight_layout(); fig.savefig(P('g_ext.png'), dpi=200); plt.close(fig)

# ---- figure: waveform at the clipping alarm ----
cw = pd.read_csv(ex('D4_clip_wave.csv')); m = cw.t_s <= 3e-3; t, v = cw.t_s[m].values, cw.V[m].values
A = sine_fit(t, v, 1000.0)
fit = np.real(A*np.exp(2j*np.pi*1000*t))
fig, ax = plt.subplots(figsize=(6.4, 2.8))
ax.plot(t*1e3, v, color=C1, lw=1.2, label='Measured (L, total %.1f V rms)' % np.sqrt(np.mean(cw.V.values**2)))
ax.plot(t*1e3, fit, '--', color='0.45', lw=1, label='Fundamental fit (%.1f V rms)' % (abs(A)/np.sqrt(2)))
ax.set_xlabel('Time / ms'); ax.set_ylabel('Output voltage / V'); ax.set_ylim(-26, 26); ax.legend(fontsize=7, ncol=2, loc='upper right')
fig.tight_layout(); fig.savefig(P('g_clipwave.png'), dpi=200); plt.close(fig)
print('done')
