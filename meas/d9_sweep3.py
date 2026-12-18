# -*- coding: utf-8 -*-
"""d9_sweep3.py —— D9：每帧先 :STOP 冻结同一帧，再同时读 CH1(L)/CH2(R) → 真正的同帧比值

（上一版 d9_sweep2.py 是 RUN 状态下先后读两通道，快速拧音量时两通道有 ~0.1 s 时间差 → 比值失真）
用法: python meas\\d9_sweep3.py --dur 150
输出: experiment\\D9_sweep3_LR.csv  (t_s, vl, vr, ratio_dB, scale1, scale2)
"""
import os
import sys
import time
import math
import argparse

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scope  # noqa: E402

EXP = os.path.join(os.path.dirname(HERE), "experiment")
SCALES = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]
VMAX = 10.86
TARGETS = [VMAX * 10 ** (-20 / 20), VMAX * 10 ** (-40 / 20), VMAX * 10 ** (-60 / 20)]


def pick_scale(peak):
    for s in SCALES:
        if peak <= 3.5 * s:
            return s
    return SCALES[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dur", type=float, default=150.0)
    a = ap.parse_args()

    c, idn = scope.connect(None, True)
    print("idn:", idn)
    for ch in ("CHAN1", "CHAN2"):
        c.write(":%s:COUP AC" % ch); c.write(":%s:BWL 20M" % ch); c.write(":%s:OFFS 0" % ch)
        c.write(":%s:DISP ON" % ch); c.write(":%s:SCAL 5" % ch); c.write(":%s:PROB 1" % ch)
    c.write(":TIM:SCAL 0.001")
    time.sleep(0.5)

    out = os.path.join(EXP, "D9_sweep3_LR.csv")
    fh = open(out, "w", encoding="utf-8")
    fh.write("t_s,vl,vr,ratio_dB,scale1,scale2\n"); fh.flush()
    t0 = time.time()
    prev_vl = None
    cur1 = cur2 = 5.0
    n = 0
    print("REC START(simul STOP-frame)  dur=%.0fs" % a.dur)
    while time.time() - t0 < a.dur:
        c.write(":RUN"); time.sleep(0.05)
        c.write(":STOP"); time.sleep(0.05)
        t, y, _ = scope._wave_and_preamble(c, "CHAN1")
        t2, y2, _ = scope._wave_and_preamble(c, "CHAN2")
        a1, _, _ = scope._sine_fit(np.asarray(t), np.asarray(y), 1000.0)
        a2, _, _ = scope._sine_fit(np.asarray(t2), np.asarray(y2), 1000.0)
        v1 = a1 / math.sqrt(2.0); v2 = a2 / math.sqrt(2.0)

        chg = False
        if not (0.8 * cur1 <= a1 <= 3.5 * cur1):
            s_new = pick_scale(a1)
            if s_new != cur1:
                c.write(":CHAN1:SCAL %g" % s_new); cur1 = s_new; chg = True
        if not (0.8 * cur2 <= a2 <= 3.5 * cur2):
            s_new = pick_scale(a2)
            if s_new != cur2:
                c.write(":CHAN2:SCAL %g" % s_new); cur2 = s_new; chg = True
        if chg:
            c.write(":RUN"); time.sleep(0.15); continue

        ts = time.time() - t0
        ratio = 20 * math.log10(v1 / v2) if v1 > 0 and v2 > 0 else float("nan")
        fh.write("%.3f,%.6g,%.6g,%.4f,%.3g,%.3g\n" % (ts, v1, v2, ratio, cur1, cur2)); fh.flush()
        n += 1
        for j, T in enumerate(TARGETS):
            if prev_vl is not None and prev_vl > T >= v1:
                print("EVENT t=%.2f  L→%.4g V (%.0f dB)  VL=%.5g  VR=%.5g  ratio=%+.3f dB  sc=%g/%g" %
                      (ts, T, -20 * (j + 1), v1, v2, ratio, cur1, cur2))
                np.save(os.path.join(EXP, "D9c_snap_%ddB.npy" % (20 * (j + 1))),
                        np.column_stack([np.asarray(y), np.asarray(y2)]))
        prev_vl = v1
        if n % 20 == 0:
            print("  t=%5.1f  VL=%9.5g  VR=%9.5g  ratio=%+.3f dB  sc=%g/%g" % (ts, v1, v2, ratio, cur1, cur2))
            sys.stdout.flush()
    fh.close()
    print("REC DONE n=%d file=%s" % (n, out))


if __name__ == "__main__":
    main()
