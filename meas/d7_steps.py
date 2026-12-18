# -*- coding: utf-8 -*-
"""d7_steps.py —— 实验 7 真实负载对比：连续记录 steps_third_oct.wav 整段（372 s）

用法: python meas\\d7_steps.py --tag 300 --dur 420
输出: experiment\\D7_{tag}.csv   (t_s, f_dom_Hz, vrms)
说明: CH1（L 输出）AC 耦合、20 MHz 带宽、20 ms/div（200 ms 窗，1000 点 → df 5 Hz）；
      每 ~0.3 s 读一帧 → FFT 找主频 → 该频率正弦拟合 → Vrms。
      事后用 d7_analyze.py 按时间表取 50/100/125/200/1000 Hz 的平均读数。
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
    ap.add_argument("--tag", default="300")
    ap.add_argument("--dur", type=float, default=420.0)
    a = ap.parse_args()

    c, idn = scope.connect(None, True)
    print("idn:", idn)
    c.write(":CHAN1:COUP AC"); c.write(":CHAN1:BWL 20M"); c.write(":CHAN1:OFFS 0")
    c.write(":CHAN1:DISP ON"); c.write(":CHAN1:PROB 1")
    c.write(":CHAN1:SCAL 0.1"); c.write(":TIM:SCAL 0.02"); c.write(":RUN")
    time.sleep(0.3)

    out = os.path.join(EXP, "D7_%s.csv" % a.tag)
    fh = open(out, "w", encoding="utf-8")
    fh.write("t_s,f_dom_Hz,vrms\n"); fh.flush()
    t0 = time.time()
    n = 0
    print("D7 REC START tag=%s dur=%.0fs  (CH1 L, 0.1 V/div, 20 ms/div)" % (a.tag, a.dur))
    while time.time() - t0 < a.dur:
        t, y, _ = scope._wave_and_preamble(c, "CHAN1")
        t = np.asarray(t); y = np.asarray(y, float)
        nn = len(y)
        if nn < 100:
            continue
        dt = float(t[1] - t[0])
        w = np.hanning(nn)
        A = np.abs(np.fft.rfft((y - y.mean()) * w))
        f = np.fft.rfftfreq(nn, dt)
        m = f >= 10
        if not m.any():
            continue
        fdom = float(f[m][A[m].argmax()])
        a1, p1, dc = scope._sine_fit(t, y, fdom)
        vr = a1 / math.sqrt(2.0)
        ts = time.time() - t0
        fh.write("%.3f,%.2f,%.6g\n" % (ts, fdom, vr))
        n += 1
        if n % 40 == 0:
            print("  t=%6.1f  f=%6.1f Hz  Vrms=%.5f  n=%d" % (ts, fdom, vr, n))
            sys.stdout.flush()
    fh.close()
    print("D7 REC DONE n=%d file=%s" % (n, out))


if __name__ == "__main__":
    main()
