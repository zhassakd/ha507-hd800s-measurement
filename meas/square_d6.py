# -*- coding: utf-8 -*-
"""square_d6.py —— 实验 6 方波响应（D6）

接线同 D5：AWG(内置, BNC→RCA) → HA-507 RCA 输入；CH1 探头（1×）→ 300 Ω 负载两端；
输入选择 RCA、VRDS XLR 拔掉；增益 High、音量最大（同 D5）；AWG 1 Vpp。

用法：
    python meas\\square_d6.py            # 1 kHz + 10 kHz
    python meas\\square_d6.py --f 1000

输出：experiment\\D6_summary.txt；D6_square_1k.png / D6_square_10k.png；D6_wave_1k.csv / _10k.csv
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


def analyze(t, y):
    """从一帧方波（屏幕 1000 点，边沿在屏幕中央）提取幅度、tr(10–90%)、过冲、振铃周期。"""
    y = np.asarray(y, float)
    n = len(y)
    pre = y[: n // 2 - 30]
    post = y[n // 2 + 30 :]
    lo = float(np.median(pre))
    hi = float(np.median(post))
    if hi < lo:                      # 下降沿 → 翻过来当上升沿处理
        lo, hi = hi, lo
        s = (hi - y) / (hi - lo)
    else:
        s = (y - lo) / (hi - lo)
    # 0.1 / 0.9 交点（线性插值）
    def cross(level):
        idx = np.where((s[:-1] < level) & (s[1:] >= level))[0]
        if len(idx) == 0:
            return None
        i = idx[np.argmin(np.abs(np.arange(len(idx)) - 0))] if False else idx[0]
        # 取最靠近屏幕中央的上升穿越
        i = idx[np.argmin(np.abs(idx - n // 2))]
        x0, x1 = s[i], s[i + 1]
        if x1 == x0:
            return float(t[i])
        return float(t[i] + (level - x0) / (x1 - x0) * (t[i + 1] - t[i]))

    t10 = cross(0.10); t50 = cross(0.50); t90 = cross(0.90)
    tr = (t90 - t10) if (t10 is not None and t90 is not None) else float("nan")
    # 过冲：90% 之后的最高点
    i90 = int(np.argmin(np.abs(t - t90))) if t90 is not None else n // 2
    seg = s[i90:]
    os_pct = (float(np.max(seg)) - 1.0) * 100.0
    # 振铃：过冲之后 >1.0 的局部峰
    pk = []
    for i in range(1, len(seg) - 1):
        if seg[i] > 1.0 and seg[i] >= seg[i - 1] and seg[i] > seg[i + 1]:
            pk.append(t[i90 + i])
    ring = float(np.mean(np.diff(pk)) * 1e6) if len(pk) >= 2 else float("nan")
    return dict(lo=lo, hi=hi, amp=hi - lo, t10=t10, t50=t50, t90=t90, tr=tr,
                os_pct=os_pct, ring_us=ring, npeaks=len(pk))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--f", type=float, nargs="*", default=[1000.0, 10000.0])
    ap.add_argument("--vpp", type=float, default=1.0)
    ap.add_argument("--tbase", type=float, default=2e-6)
    a = ap.parse_args()

    c, idn = scope.connect(None, True)
    print("已连接:", idn)
    lines = []
    try:
        scope.setup_channels(c, bw20=True)       # DC、1×、20 MHz 带宽
        c.write(":CHAN1:DISP ON"); c.write(":CHAN2:DISP OFF")
        c.write(":CHAN1:SCAL 1"); c.write(":CHAN1:OFFS 0")
        # AFG 方波
        c.write(":SOUR:FUNC SQU"); c.write(":SOUR:VOLT:AMPL %g" % a.vpp)
        c.write(":SOUR:VOLT:OFFS 0"); c.write(":SOUR:OUTP:STAT ON")
        print("AFG:", c.query(":SOUR:FUNC?").strip(), c.query(":SOUR:VOLT:AMPL?").strip(), c.query(":SYST:ERR?").strip())
        # 触发：CH1 上升沿 0 V
        for cmd in (":TRIG:MODE EDGE", ":TRIG:EDGE:SOUR CHAN1", ":TRIG:EDGE:SLOPE POS", ":TRIG:EDGE:LEV 0", ":TRIG:SWE AUTO"):
            c.write(cmd)
        c.write(":RUN")

        for f in a.f:
            c.write(":SOUR:FREQ %.6g" % f)
            c.write(":TIM:SCAL %.5g" % a.tbase)
            time.sleep(0.6)
            t, y, _ = scope._wave_and_preamble(c, "CHAN1")
            t = np.asarray(t); y = np.asarray(y)
            r = analyze(t, y)
            print("f=%g  Vlow=%.3f V  Vhigh=%.3f V  amp=%.3f V  tr=%.3f us  overshoot=%.2f%%  ring=%.2f us (n=%d)" %
                  (f, r["lo"], r["hi"], r["amp"], r["tr"] * 1e6, r["os_pct"], r["ring_us"], r["npeaks"]))
            print("   bandwidth=0.35/tr: %.1f kHz" % (0.35 / r["tr"] / 1e3 if r["tr"] > 0 else float("nan")))
            tag = "1k" if f < 5000 else "10k"
            wpath = os.path.join(EXP, "D6_wave_%s.csv" % tag)
            with open(wpath, "w", encoding="utf-8") as fh:
                fh.write("t_s,V\n")
                for x, v in zip(t, y):
                    fh.write("%.9g,%.5f\n" % (x, v))
            shot = os.path.join(EXP, "D6_square_%s.png" % tag)
            try:
                scope.cmd_shot(c, shot); print("  shot:", shot)
            except Exception as e:
                print("  shot fail", e)
            lines.append((f, r))
    finally:
        try:
            c.write(":SOUR:OUTP:STAT OFF")
            c.write(":TIM:SCAL 0.001")
        except Exception:
            pass
        c.close()

    with open(os.path.join(EXP, "D6_summary.txt"), "w", encoding="utf-8") as fh:
        fh.write("D6 方波响应（AWG %.2f Vpp 方波；High；音量最大；300 Ω；CH1 探头 1×；DC；20 MHz 带宽；时基 %.1f µs/div）\n" % (a.vpp, a.tbase * 1e6))
        for f, r in lines:
            fh.write("f=%g Hz: 低 %.3f V / 高 %.3f V（幅度 %.3f V）| tr(10–90%%) %.3f µs | 过冲 %.2f %% | 振铃周期 %.2f µs | 0.35/tr = %.1f kHz\n" %
                     (f, r["lo"], r["hi"], r["amp"], r["tr"] * 1e6, r["os_pct"], r["ring_us"], 0.35 / r["tr"] / 1e3 if r["tr"] > 0 else float("nan")))
    print("已保存:", os.path.join(EXP, "D6_summary.txt"))


if __name__ == "__main__":
    main()
