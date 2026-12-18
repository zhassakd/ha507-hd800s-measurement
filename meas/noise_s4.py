# -*- coding: utf-8 -*-
"""noise_s4.py —— S4 160 Hz 干扰来源：每一步一组噪声频谱（同 D8 设置）

设置：CH（AC 耦合、1 mV/div、20 MHz 带宽、探头 1×、偏置 0）；20 ms/div；10 kpts @ 50 kSa/s；Δf = 5 Hz
采集：n 段 RAW（10 kpts/段，0.2 s），每段 :RUN → 等 1.0 s → :STOP → 读 RAW（WORD 16-bit）
分析：去直流 → Hann 窗 FFT → 功率谱平均 → 50/100/150/160/320/480/640/800 Hz 幅度；10–1000 Hz 积分
输出：experiment\\D8b_step{n}.csv（f_Hz, rms_uV）；并 append 到 D8b_runs.txt
用法：python meas\\noise_s4.py --tag D8b_step1 --ch CHAN2 --n 64
"""
import argparse
import os
import time
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pyvisa

RES = "USB0::6833::1100::DHO9SXXXXXXXXX::0::INSTR"
EXP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiment")

FREQS = [50, 100, 150, 160, 320, 480, 640, 800]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=64)
    ap.add_argument("--ch", default="CHAN2")
    ap.add_argument("--tag", default="D8b_step1")
    ap.add_argument("--scal", default="0.001")
    ap.add_argument("--note", default="")
    args = ap.parse_args()
    ch = args.ch.upper()
    npts = 10000

    rm = pyvisa.ResourceManager("@py")
    inst = rm.open_resource(RES)
    inst.timeout = 30000
    print("IDN:", inst.query("*IDN?").strip())
    for c in (":%s:DISP ON" % ch, ":%s:COUP AC" % ch, ":%s:PROB 1" % ch, ":%s:BWL 20M" % ch,
              ":%s:SCAL %s" % (ch, args.scal), ":%s:OFFS 0" % ch,
              ":TIM:SCAL 0.02", ":TIM:OFFS 0", ":TRIG:SWE AUTO", ":ACQ:TYPE NORM"):
        inst.write(c)
    time.sleep(2.0)
    srat = float(inst.query(":ACQ:SRAT?").split()[0])
    md = float(inst.query(":ACQ:MDEP?").split()[0])
    print("%s: COUP %s, %.3g V/div, BWL %s, PROB %s | TIM %.3g s/div SRAT %.4g MDEP %.0f" % (
        ch, inst.query(":%s:COUP?" % ch).strip(), float(inst.query(":%s:SCAL?" % ch)),
        inst.query(":%s:BWL?" % ch).strip(), inst.query(":%s:PROB?" % ch).strip(),
        float(inst.query(":TIM:SCAL?")), srat, md))

    recs = []
    t0 = time.time()
    for i in range(args.n):
        inst.write(":RUN")
        time.sleep(1.0)
        inst.write(":STOP")
        time.sleep(0.10)
        inst.write(":WAV:SOUR %s" % ch)
        inst.write(":WAV:MODE RAW")
        inst.write(":WAV:FORM WORD")
        inst.write(":WAV:STAR 1")
        inst.write(":WAV:STOP %d" % npts)
        pre = [float(x) for x in inst.query(":WAV:PRE?").split(",")]
        d = inst.query_binary_values(":WAV:DATA?", datatype="H", is_big_endian=False, container=np.array)
        v = (d.astype(float) - pre[8] - pre[9]) * pre[7]
        recs.append(v)
    xinc = pre[4]
    n = min(len(r) for r in recs)
    X = np.array([r[:n] for r in recs])
    fs = 1.0 / xinc
    df = fs / n
    print("采集 %d 段，用时 %.1f s；每段 %d 点，dt=%.4g s，记录 %.3f s，fs=%.1f Hz，df=%.2f Hz" % (
        args.n, time.time() - t0, n, xinc, n * xinc, fs, df))

    Y = X - X.mean(axis=1, keepdims=True)
    rms_i = np.sqrt((Y ** 2).mean(axis=1))
    rms_time = float(np.sqrt((rms_i ** 2).mean()))

    w = np.hanning(n)
    S = np.zeros(n // 2 + 1)
    for y in Y:
        Xk = np.fft.rfft(y * w)
        A = 2.0 * np.abs(Xk) / w.sum()
        S += (A ** 2) / 2.0
    S /= len(Y)
    rms_spec = np.sqrt(S)
    freqs = np.fft.rfftfreq(n, d=xinc)

    def amp_at(f0, tol=8.0):
        m = (freqs >= f0 - tol) & (freqs <= f0 + tol)
        return float(rms_spec[m].max())

    band = (freqs > 10) & (freqs <= 1000)
    rms_band = float(np.sqrt((rms_spec[band] ** 2).sum()))

    os.makedirs(EXP, exist_ok=True)
    csvp = os.path.join(EXP, args.tag + ".csv")
    with open(csvp, "w", encoding="utf-8") as f:
        f.write("f_Hz,rms_uV\n")
        for fr, v in zip(freqs, rms_spec):
            if fr <= 1000:
                f.write("%.3f,%.4f\n" % (fr, v * 1e6))

    vals = {f0: amp_at(f0) * 1e6 for f0 in FREQS}
    print("\n=== %s ===  %s" % (args.tag, args.note))
    print("  ".join("%d: %.2f µV" % (f0, vals[f0]) for f0 in FREQS))
    print("10–1000 Hz 积分 RMS: %.2f µV | 时域 RMS: %.2f µV (段间 %.1f–%.1f)" % (rms_band * 1e6, rms_time * 1e6, rms_i.min() * 1e6, rms_i.max() * 1e6))

    runp = os.path.join(EXP, "D8b_runs.txt")
    with open(runp, "a", encoding="utf-8") as f:
        f.write("%s\t%s\t%s\tn=%d\tdf=%.1f\t%s\t%s\n" % (
            args.tag, time.strftime("%Y-%m-%d %H:%M"), args.note,
            args.n, df,
            " ".join("%d=%.2f" % (f0, vals[f0]) for f0 in FREQS),
            "band10_1k=%.2f" % (rms_band * 1e6)))
    print("saved:", csvp, "|", runp)
    inst.close()


if __name__ == "__main__":
    main()
