# -*- coding: utf-8 -*-
"""noise_d8.py —— 实验 8 底噪与电源线（D8）：同 D0 的 FFT 设置，测 HA-507 输出端噪声

设置：CH1（探头接 300 Ω 负载端）：AC 耦合、1 mV/div、20 MHz 带宽限制、探头 1×、偏置 0
     时基 20 ms/div（MAIN 模式）→ 屏幕 0.2 s；采集 10 kpts @ 50 kSa/s；Δf = 5 Hz
采集：n 段 RAW（10 kpts/段，0.2 s），每段 :RUN → 等 0.3 s → :STOP → 读 RAW（WORD 16-bit）
分析：去直流 → 每段 Hann 窗 FFT → 功率谱平均 → 50/100/150 Hz 幅度（RMS）
     时域宽带 RMS（0–25 kHz）；示波器 VRMS 测量（AC、20 MHz 带宽）
输出：D0_noise_floor_CH2.csv / .png

用法：python meas/noise_floor.py --n 64 --ch CHAN2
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=64)
    ap.add_argument("--ch", default="CHAN1")
    ap.add_argument("--tag", default="D8_A")
    ap.add_argument("--scal", default="0.001")
    args = ap.parse_args()
    ch = args.ch.upper()
    short = ch.replace("CHAN", "CH")
    tag = args.tag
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
    print("%s: %s %s, %.3g V/div, BWL %s, PROB %s | TIM %.3g s/div, %s | SRAT %.4g, MDEP %.0f" % (
        ch, inst.query(":%s:COUP?" % ch).strip(), "", float(inst.query(":%s:SCAL?" % ch)),
        inst.query(":%s:BWL?" % ch).strip(), inst.query(":%s:PROB?" % ch).strip(),
        float(inst.query(":TIM:SCAL?")), inst.query(":TIM:MODE?").strip(), srat, md))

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

    # 示波器测量（宽带 Vrms，20 MHz BW）
    inst.write(":RUN")
    time.sleep(1.5)
    inst.write(":MEASure:CLEar")
    time.sleep(0.5)
    for item in ("VRMS", "VPP"):
        inst.write(":MEAS:ITEM %s,%s" % (item, ch))
        time.sleep(0.4)
    time.sleep(1.5)
    vr = []
    for _ in range(8):
        try:
            vr.append(float(inst.query(":MEAS:ITEM? VRMS,%s" % ch)))
        except Exception:
            pass
        time.sleep(0.3)
    v_scope = float(np.mean(vr)) if vr else float("nan")
    try:
        vpp = float(inst.query(":MEAS:ITEM? VPP,%s" % ch))
    except Exception:
        vpp = float("nan")

    print("\n=== 结果（%s，探头 1× 短接）===" % ch)
    print("50 Hz  : %7.2f µV (RMS)" % (amp_at(50) * 1e6))
    print("100 Hz : %7.2f µV (RMS)" % (amp_at(100) * 1e6))
    print("150 Hz : %7.2f µV (RMS)" % (amp_at(150) * 1e6))
    print("FFT 10–1000 Hz 积分 RMS : %7.2f µV" % (rms_band * 1e6))
    print("时域 RMS（0–25 kHz）     : %7.2f µV（段间 %.1f–%.1f µV）" % (rms_time * 1e6, rms_i.min() * 1e6, rms_i.max() * 1e6))
    print("示波器 VRMS（AC, 20 MHz BW）: %7.2f µV" % (v_scope * 1e6))
    print("示波器 VPP : %7.2f µV" % (vpp * 1e6))

    os.makedirs(EXP, exist_ok=True)
    csvp = os.path.join(EXP, tag + ".csv")
    with open(csvp, "w", encoding="utf-8") as f:
        f.write("f_Hz,rms_uV\n")
        for fr, v in zip(freqs, rms_spec):
            if fr <= 1000:
                f.write("%.3f,%.4f\n" % (fr, v * 1e6))
    png = inst.query_binary_values(":DISP:DATA? PNG", datatype="B", container=bytes)
    shotp = os.path.join(EXP, tag + ".png")
    open(shotp, "wb").write(png)
    print("已存:", csvp, "|", shotp)
    print("SUMMARY: n=%d fs=%.0f df=%.1f rec=%.3f | a50=%.2f a100=%.2f a150=%.2f rms_time=%.2f rms_scope=%.2f rms_10_1k=%.2f | ch=%s" % (
        args.n, fs, df, n * xinc, amp_at(50) * 1e6, amp_at(100) * 1e6, amp_at(150) * 1e6,
        rms_time * 1e6, v_scope * 1e6, rms_band * 1e6, ch))
    inst.close()


if __name__ == "__main__":
    main()


