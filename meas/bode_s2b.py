# -*- coding: utf-8 -*-
"""bode_s2b.py —— S2 做法 B：AWG 自身频响（RCA 从 HA-507 拔下，CH1 ×1 探头直测 AWG 输出）

接线：示波器 AFG（1 Vpp 正弦）→ BNC→RCA 线 → RCA 插头空着；
      CH1 探头（×1）红钩夹 RCA 插头芯线、地夹夹外壳。
      121 点 20 Hz–20 kHz（同 D5 的频点表）。
输出：experiment\\D5b_awg.csv（f_Hz, vin_vrms, rel_1k_dB）
      experiment\\D5b_summary.txt（AWG 曲线 + 与 D5_L/R 的对照和扣除后的残差）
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
ANCHORS = [20.0, 50.0, 100.0, 1000.0, 5000.0, 10000.0, 20000.0]


def build_freqs(n):
    freqs = list(np.geomspace(20.0, 20000.0, n))
    for a in ANCHORS:
        i = int(np.argmin(np.abs(np.array(freqs) - a)))
        freqs[i] = a
    return sorted(set(round(f, 1) for f in freqs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vpp", type=float, default=1.0)
    ap.add_argument("--n", type=int, default=121)
    ap.add_argument("--settle", type=float, default=0.25)
    ap.add_argument("--ch", default="CHAN1")
    a = ap.parse_args()

    freqs = build_freqs(a.n)
    c, idn = scope.connect(None, True)
    print("已连接:", idn)
    c.write(":%s:DISP ON" % a.ch); c.write(":%s:COUP DC" % a.ch); c.write(":%s:PROB 1" % a.ch)
    c.write(":%s:BWL 20M" % a.ch); c.write(":%s:OFFS 0" % a.ch); c.write(":%s:SCAL 0.2" % a.ch)
    c.write(":TIM:OFFS 0")
    if not scope.setup_afg(c, a.vpp):
        raise SystemExit("内置信号源不可用")
    c.write(":SOUR:FREQ 1000"); c.write(":RUN"); time.sleep(1.0)

    rows = []
    print("  f/Hz      Vin/Vrms")
    for f in freqs:
        c.write(":TIM:SCAL %.5g" % (0.35 / f))
        c.write(":SOUR:FREQ %.6g" % f)
        time.sleep(max(a.settle, 5.0 / f))
        t, y, _ = scope._wave_and_preamble(c, a.ch)
        amp, p, dc = scope._sine_fit(np.asarray(t), np.asarray(y), f)
        rows.append((f, amp / math.sqrt(2.0)))
        print("  %8.1f   %9.5f" % (f, amp / math.sqrt(2.0)))
        sys.stdout.flush()

    v1k = [r[1] for r in rows if abs(r[0] - 1000.0) < 1e-6][0]
    out = os.path.join(EXP, "D5b_awg.csv")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("f_Hz,vin_vrms,rel_1k_dB\n")
        for f, v in rows:
            fh.write("%.1f,%.6g,%.4f\n" % (f, v, 20 * math.log10(v / v1k)))
    print("已保存:", out)

    # ---- summary + 与 D5 对照 ----
    def relmap(fn):
        d = {}
        p = os.path.join(EXP, fn)
        if os.path.exists(p):
            for line in open(p, encoding="utf-8").read().splitlines()[1:]:
                c0 = line.split(",")
                if len(c0) >= 5:
                    d[round(float(c0[0]), 1)] = float(c0[3])   # rel_1k_dB
        return d

    d5L = relmap("D5_L.csv"); d5R = relmap("D5_R.csv")
    awg = {round(f, 1): 20 * math.log10(v / v1k) for f, v in rows}
    sp = os.path.join(EXP, "D5b_summary.txt")
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write("S2 信号源自身频响 · 做法 B（近似）  %s\n" % time.strftime("%Y-%m-%d %H:%M"))
        fh.write("接线：AFG %.2f Vpp 正弦 → BNC→RCA 线（RCA 从 HA-507 拔下，空置）；\n" % a.vpp)
        fh.write("      CH1 探头 ×1 红钩夹 RCA 插头芯线、地夹夹外壳；121 点 20 Hz–20 kHz；DC、20 MHz。\n")
        fh.write("局限：AWG 现在接 1 MΩ 探头（≈开路）；接 HA-507 输入时负载不同 → 只能近似。\n\n")
        fh.write("AWG 自身：1 kHz %.5f Vrms（= %.4f Vpp 的 0.707）\n" % (v1k, a.vpp))
        fh.write(" f/Hz      Vin/Vrms    AWG rel/dB    D5_L rel/dB   D5_R rel/dB   | 扣源后(L) 扣源后(R)\n")
        for f0 in ANCHORS:
            k = round(f0, 1)
            fh.write("%7.0f  %9.5f  %+8.3f     %+8.3f     %+8.3f     |  %+7.3f   %+7.3f\n" %
                     (f0, [v for ff, v in rows if abs(ff - f0) < 1e-6][0], awg[k],
                      d5L.get(k, float("nan")), d5R.get(k, float("nan")),
                      d5L.get(k, float("nan")) - awg[k], d5R.get(k, float("nan")) - awg[k]))
        fh.write("\n全频段：AWG rel 的 min %.3f / max %.3f dB；D5_L rel 范围 %.3f..%.3f；D5_R %.3f..%.3f\n" % (
            min(awg.values()), max(awg.values()), min(d5L.values()), max(d5L.values()),
            min(d5R.values()), max(d5R.values())))
        # 全 121 点扣源后的残差
        for nm, d in (("L", d5L), ("R", d5R)):
            ks = sorted(set(d) & set(awg))
            if ks:
                res = [d[k] - awg[k] for k in ks]
                fh.write("D5_%s − AWG：121 点残差 min %.3f, max %.3f；20k %.3f dB；10k %.3f dB\n" % (
                    nm, min(res), max(res), d[20000.0] - awg[20000.0], d[10000.0] - awg[10000.0]))
    print("已保存:", sp)
    c.write(":SOUR:OUTP:STAT OFF"); c.write(":TIM:SCAL 0.001")
    c.close()


if __name__ == "__main__":
    main()
