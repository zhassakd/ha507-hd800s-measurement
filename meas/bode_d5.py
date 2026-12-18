# -*- coding: utf-8 -*-
"""bode_d5.py —— 实验 5 频响（D5）：内置 AWG 手动逐点扫频，CH1 测 300 Ω 负载输出

接线（没有 BNC 三通，仅一根 RCA）:
    AWG(内置) → RCA → HA-507 RCA 输入（先 L）
    CH1 探头（1×）→ 300 Ω 负载两端（位置 1），地夹 → 位置 3
    VRDS-701 的 XLR 拔掉；HA-507 输入选择 = RCA；增益 High；音量 = 最大（约 14.8 dB）

用法:
    python meas\\bode_d5.py L --vpp 1.0
    python meas\\bode_d5.py R --vpp 1.0

输出:
    experiment\\D5_L.csv   (f_Hz, vout_vrms, gain_nom_dB, rel_1k_dB)
    experiment\\D5_L_summary.txt
    experiment\\D5_bode_1k.png / D5_bode_20k.png（截屏）

说明:
    · 没有 CH1 作源参考 → 输入电压取 AWG 标称幅度：1.0 Vpp = 0.3536 Vrms。
      gain_nom = 20 lg(Vout / 0.3536 V)（含音量档位；High、满音量约 14.8 dB）。
      rel_1k = 相对 1 kHz 的偏差 —— 这个不受源幅度误差影响，是频响的主要结果。
    · 每点用「屏幕波形 1000 点 + 该频率正弦最小二乘拟合」求 RMS；
      时基 0.35/f（屏幕 10 格 ≈ 3.5 个周期）。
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
CH = "CHAN1"


def build_freqs(n):
    freqs = list(np.geomspace(20.0, 20000.0, n))
    for a in ANCHORS:
        i = int(np.argmin(np.abs(np.array(freqs) - a)))
        freqs[i] = a
    return sorted(set(round(f, 1) for f in freqs))


def measure(c, f, settle=0.25):
    """在频率 f 测 CH1（负载端）输出 RMS（V）。"""
    c.write(":TIM:SCAL %.5g" % (0.35 / f))
    c.write(":SOUR:FREQ %.6g" % f)
    time.sleep(max(settle, 5.0 / f))
    t, y, _ = scope._wave_and_preamble(c, CH)
    a, p, dc = scope._sine_fit(t, y, f)
    return a / math.sqrt(2), dc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("side", choices=["L", "R"])
    ap.add_argument("--vpp", type=float, default=1.0, help="AWG 标称幅度 Vpp（输入按此折算）")
    ap.add_argument("--n", type=int, default=41)
    ap.add_argument("--repeat", type=int, default=1, help="每点重复测几次取平均（默认 1）")
    ap.add_argument("--settle", type=float, default=0.25)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    freqs = build_freqs(a.n)
    if a.dry:
        print(len(freqs), [round(x, 1) for x in freqs])
        return

    vin_nom = a.vpp / 2.0 / math.sqrt(2.0)     # Vpp → Vrms（正弦，标称）
    c, idn = scope.connect(None, True)
    print("已连接:", idn)
    print("标称输入 Vin = %.4f Vrms (AWG %.2f Vpp)" % (vin_nom, a.vpp))
    rows = []
    try:
        scope.setup_channels(c, bw20=True)      # DC 耦合、1×、20 MHz 带宽
        c.write(":CHAN1:DISP ON")
        c.write(":CHAN2:DISP OFF")              # 只用 CH1 测输出
        c.write(":CHAN1:SCAL 1"); c.write(":CHAN1:OFFS 0")
        if not scope.setup_afg(c, a.vpp):
            raise SystemExit("内置信号源不可用")
        print("  f/Hz       Vout/Vrms    gain/dB   spread/dB")
        for f in freqs:
            vs = [measure(c, f, a.settle)[0] for _ in range(a.repeat)]
            v = float(np.mean(vs))
            sp = (20 * math.log10(max(vs) / min(vs))) if len(vs) > 1 and min(vs) > 0 else 0.0
            g = 20 * math.log10(v / vin_nom) if v > 0 else float("nan")
            rows.append((f, v, g, sp))
            print("  %8.1f    %9.5f   %8.3f   %7.4f" % (f, v, g, sp))
            sys.stdout.flush()

        reps = []
        for k in range(3):
            v, dc = measure(c, 1000.0, 0.4)
            reps.append(v)
            print("  rep %d @1 kHz: %.5f Vrms  (%.3f dB)" % (k + 1, v, 20 * math.log10(v / vin_nom)))

        g1k = float(np.median([r[2] for r in rows if abs(r[0] - 1000.0) < 1e-6]))
        out = os.path.join(EXP, "D5_%s.csv" % a.side)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("f_Hz,vout_vrms,gain_nom_dB,rel_1k_dB,repeat_range_dB\n")
            for f, v, g, sp in rows:
                fh.write("%.1f,%.6g,%.4f,%.4f,%.4f\n" % (f, v, g, g - g1k, sp))
        print("已保存:", out)

        summ = os.path.join(EXP, "D5_%s_summary.txt" % a.side)
        with open(summ, "w", encoding="utf-8") as fh:
            fh.write("D5 频响 · 单端 %s（AWG %.2f Vpp 标称 → %.4f Vrms；High；音量最大；300 Ω 假负载；DC 耦合）\n"
                     % (a.side, a.vpp, vin_nom))
            fh.write("增益 = 20 lg(Vout / %.4f V)（含音量位置，High 满音量约 14.8 dB）\n" % vin_nom)
            fh.write("点数 %d（20 Hz–20 kHz），每点重复 %d 次取平均；spread = 该点重复测的极差（dB）\n" % (len(rows), a.repeat))
            fh.write("%-8s %12s %12s %8s\n" % ("f/Hz", "Vout/Vrms", "gain/dB", "rel1k/dB"))
            for f, v, g, sp in rows:
                if f in ANCHORS:
                    fh.write("%-8.0f %12.5f %12.3f %8.3f\n" % (f, v, g, g - g1k))
            fh.write("各点重复极差：中位 %.4f dB，最大 %.4f dB\n" %
                     (float(np.median([r[3] for r in rows])), float(np.max([r[3] for r in rows]))))
            fh.write("1 kHz 重复性（连测 3 次，Vrms）: %s；极差 %.3f dB\n" %
                     (", ".join("%.5f" % x for x in reps), 20 * math.log10(max(reps) / min(reps))))
            fh.write("1 kHz 增益（中位）: %.3f dB\n" % g1k)
        print("已保存:", summ)

        # 截屏：1 kHz 与 20 kHz
        for f, name in ((1000.0, "D5_bode_1k.png"), (20000.0, "D5_bode_20k.png")):
            c.write(":TIM:SCAL %.5g" % (0.35 / f))
            c.write(":SOUR:FREQ %.6g" % f)
            time.sleep(max(0.3, 5.0 / f))
            try:
                scope.cmd_shot(c, os.path.join(EXP, name))
                print("截屏:", name)
            except Exception as e:
                print("截屏失败:", e)
    finally:
        try:
            c.write(":SOUR:OUTP:STAT OFF")
            c.write(":TIM:SCAL 0.001")
        except Exception:
            pass
        c.close()


if __name__ == "__main__":
    main()
