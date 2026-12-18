# -*- coding: utf-8 -*-
"""d10_sweep.py —— 实验 10 阻抗曲线：两通道分压法（AWG → 1 kΩ → 转接盒 L/R → 耳机/校准电阻）

接线: AWG(内置) → 1 kΩ → [V2] → 转接盒 L 端子 → HD 800 S → 地
      CH1 探头 → V1（AWG 输出与 1 kΩ 之间）; CH2 探头 → V2（1 kΩ 与转接盒 L 之间）
     两个地夹 → 地
算法: H = V2/V1（复数）, Z = R·H/(1−H)（R = R1k-1 实测 993.83 Ω，12-16 重测，旧值 1003.73 作废）
用法: python meas\\d10_sweep.py --tag cal --r 993.83 --n 800
输出: experiment\\D10_{tag}.csv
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="cal")
    ap.add_argument("--r", type=float, default=993.83)
    ap.add_argument("--f1", type=float, default=20.0)
    ap.add_argument("--f2", type=float, default=40000.0)
    ap.add_argument("--n", type=int, default=800)
    ap.add_argument("--vpp", type=float, default=2.8)
    ap.add_argument("--settle", type=float, default=0.25)
    ap.add_argument("--ch1scal", type=float, default=0.5)
    ap.add_argument("--ch2scal", type=float, default=0.2)
    a = ap.parse_args()

    freqs = np.geomspace(a.f1, a.f2, a.n)
    c, idn = scope.connect(None, True)
    print("idn:", idn)
    for ch in ("CHAN1", "CHAN2"):
        c.write(":%s:COUP DC" % ch); c.write(":%s:PROB 1" % ch)
        c.write(":%s:BWL 20M" % ch); c.write(":%s:OFFS 0" % ch); c.write(":%s:DISP ON" % ch)
    c.write(":CHAN1:SCAL %g" % a.ch1scal); c.write(":CHAN2:SCAL %g" % a.ch2scal)
    if not scope.setup_afg(c, a.vpp):
        print("  AFG setup warning (retry once)")
        time.sleep(0.3)
        scope.setup_afg(c, a.vpp)
    c.write(":SOUR:OUTP:STAT ON")
    c.write(":RUN")

    out = os.path.join(EXP, "D10_%s.csv" % a.tag)
    fh = open(out, "w", encoding="utf-8")
    fh.write("f_Hz,V1_Vrms,V2_Vrms,phase_H_deg,Z_ohm,Z_phase_deg,Z_re,Z_im\n")
    t0 = time.time()
    for i, f in enumerate(freqs):
        c.write(":TIM:SCAL %.5g" % (0.35 / f))
        c.write(":SOUR:FREQ %.6g" % f)
        time.sleep(max(a.settle, 5.0 / f))
        t, y, _ = scope._wave_and_preamble(c, "CHAN1")
        t2, y2, _ = scope._wave_and_preamble(c, "CHAN2")
        a1, p1, _ = scope._sine_fit(np.asarray(t), np.asarray(y), f)
        a2, p2, _ = scope._sine_fit(np.asarray(t2), np.asarray(y2), f)
        H = (a2 / a1) * complex(math.cos(p2 - p1), math.sin(p2 - p1))
        Z = a.r * H / (1.0 - H)
        fh.write("%.4f,%.6g,%.6g,%.3f,%.4f,%.3f,%.4f,%.4f\n" %
                 (f, a1 / 2 ** 0.5, a2 / 2 ** 0.5, math.degrees(p2 - p1),
                  abs(Z), math.degrees(math.atan2(Z.imag, Z.real)), Z.real, Z.imag))
        if i % 50 == 0:
            fh.flush()
            print("  %2d/%d  f=%9.1f Hz  V1=%.4f V2=%.4f  |Z|=%8.1f Ω  ∠%+7.2f°   (%.0fs)" %
                  (i, a.n, f, a1 / 2 ** 0.5, a2 / 2 ** 0.5, abs(Z),
                   math.degrees(math.atan2(Z.imag, Z.real)), time.time() - t0))
            sys.stdout.flush()
    fh.close()
    print("D10 sweep DONE  n=%d  file=%s  (%.0fs)" % (a.n, out, time.time() - t0))
    c.write(":SOUR:OUTP:STAT OFF")
    c.write(":TIM:SCAL 0.001")
    c.close()


if __name__ == "__main__":
    main()

