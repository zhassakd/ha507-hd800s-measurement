# -*- coding: utf-8 -*-
"""xtalk_s3.py —— S3 串扰：单声道驱动（另一声道数字静音），测被驱动声道 & 另一声道的电压

接线：VRDS-701 → XLR → HA-507（输入 XLR）；L / R 各自负载（300 Ω，或 L=33 Ω）；
      CH1 探头（×1）→ L 输出端；CH2 探头（×1）→ R 输出端。
设置：两个通道都 AC 耦合、PROB 1、20 MHz 带宽；时基 20 ms/div（10 kpts @ 50 kSa/s，0.2 s/帧，Δf 5 Hz）；
      驱动声道量程 0.5 V/div；被驱动（受害）声道 1 mV/div（若削顶自动换大量程）。
方法：每频点播 xtalk_{drive}_{f}.wav（−20 dBFS，只有该声道有正弦）→ 32 帧：
      每帧 :RUN → 0.25 s → :STOP → 读 CH1、CH2 的 RAW 10 kpts → 在已知频率正弦拟合（复数）
      → 32 帧复数平均取幅度 → V_drv、V_x（Vrms）→ 串扰 = 20lg(V_x/V_drv)。
用法：
  python meas\\xtalk_s3.py --tag 300 --drive L --freqs 100 1000 10000
  python meas\\xtalk_s3.py --tag 300 --drive R ...
  python meas\\xtalk_s3.py --tag 33  --drive L ...
  python meas\\xtalk_s3.py --tag noise --drive none ...
输出：experiment\\D11_crosstalk.csv（append）
"""
import os
import sys
import time
import math
import argparse
import subprocess

import numpy as np
import pyvisa

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scope  # noqa: E402

EXP = os.path.join(os.path.dirname(HERE), "experiment")
WAV = os.path.join(EXP, "wav")
FOOBAR = os.environ.get("FOOBAR_EXE", r"C:\path\to\foobar2000.exe")   # set FOOBAR_EXE to your foobar2000.exe
RES = "USB0::6833::1100::DHO9SXXXXXXXXX::0::INSTR"
NPTS = 10000
SCALES = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]


def read_raw(inst, ch):
    inst.write(":WAV:SOUR %s" % ch)
    inst.write(":WAV:MODE RAW")
    inst.write(":WAV:FORM WORD")
    inst.write(":WAV:STAR 1")
    inst.write(":WAV:STOP %d" % NPTS)
    pre = [float(x) for x in inst.query(":WAV:PRE?").split(",")]
    d = inst.query_binary_values(":WAV:DATA?", datatype="H", is_big_endian=False, container=np.array)
    v = (d.astype(float) - pre[8] - pre[9]) * pre[7]
    return v, pre[4]


def fit_complex(y, xinc, f):
    t = np.arange(len(y)) * xinc
    a, ph, dc = scope._sine_fit(t, y, f)
    return a * complex(math.cos(ph), math.sin(ph))   # 复数幅度（峰值）


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--drive", choices=["L", "R", "none"], default="L")
    ap.add_argument("--freqs", type=float, nargs="*", default=[100.0, 1000.0, 10000.0])
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--loadL", default="300")
    ap.add_argument("--loadR", default="300")
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    rm = pyvisa.ResourceManager("@py")
    inst = rm.open_resource(RES)
    inst.timeout = 30000
    print("IDN:", inst.query("*IDN?").strip())

    drive_ch = "CHAN1" if a.drive == "L" else ("CHAN2" if a.drive == "R" else None)
    victim_ch = "CHAN2" if a.drive == "L" else "CHAN1"
    # scales: 驱动 0.5 V/div；受害 1 mV/div
    sc = {"CHAN1": 0.5, "CHAN2": 0.5}
    if a.drive == "L":
        sc["CHAN2"] = 0.001
    elif a.drive == "R":
        sc["CHAN1"] = 0.001
    elif a.drive == "none":
        sc["CHAN1"] = 0.001; sc["CHAN2"] = 0.001

    def apply_scales():
        for ch in ("CHAN1", "CHAN2"):
            inst.write(":%s:DISP ON" % ch); inst.write(":%s:COUP AC" % ch)
            inst.write(":%s:PROB 1" % ch); inst.write(":%s:BWL 20M" % ch)
            inst.write(":%s:OFFS 0" % ch); inst.write(":%s:SCAL %g" % (ch, sc[ch]))
        inst.write(":TIM:SCAL 0.02"); inst.write(":TIM:OFFS 0")
        inst.write(":TRIG:SWE AUTO"); inst.write(":ACQ:TYPE NORM")

    apply_scales()
    time.sleep(1.5)

    out = os.path.join(EXP, "D11_crosstalk.csv")
    newf = (not os.path.exists(out)) or os.path.getsize(out) == 0
    fh = open(out, "a", encoding="utf-8")
    if newf:
        fh.write("cond,loadL,loadR,drive,f_Hz,V_drv_Vrms,V_x_Vrms,xtalk_dB,n_frames,sc_drv_Vdiv,sc_x_Vdiv\n")

    for f in a.freqs:
        if a.drive != "none":
            tagf = "100" if f == 100 else ("1k" if f == 1000 else "10k")
            wav = os.path.join(WAV, "xtalk_%s_%s.wav" % (a.drive, tagf))
            subprocess.run([FOOBAR, "/play", wav], check=False)
            time.sleep(2.0)
        # --- acquire n frames ---
        A1 = []; A2 = []
        sc_try = 0
        while True:
            A1 = []; A2 = []
            for i in range(a.n):
                inst.write(":RUN"); time.sleep(0.25)
                inst.write(":STOP"); time.sleep(0.05)
                v1, xinc = read_raw(inst, "CHAN1")
                v2, _ = read_raw(inst, "CHAN2")
                z1 = fit_complex(v1, xinc, f); z2 = fit_complex(v2, xinc, f)
                A1.append(z1); A2.append(z2)
            # clip check on victim
            vch = victim_ch
            vv = np.array(A1 if vch == "CHAN1" else A2)
            amp = float(np.mean(np.abs(vv)))
            lim = 3.5 * sc[vch]
            if amp > lim and sc[vch] < 1.0 and sc_try < 4:
                nxt = [s for s in SCALES if s > sc[vch] and amp / 1.414 < 3.5 * s]
                if nxt:
                    print("  victim %s amp %.4g V (peak) 超量程 → 量程 %.3g → %.3g V/div" % (vch, amp, sc[vch], nxt[0]))
                    sc[vch] = nxt[0]; sc_try += 1
                    apply_scales(); time.sleep(1.0)
                    continue
            break
        # 每帧的拟合相位是随机的（截段起点任意）→ 只能平均幅度，不能复数平均
        v1r = float(np.mean(np.abs(A1))) / math.sqrt(2.0)
        v2r = float(np.mean(np.abs(A2))) / math.sqrt(2.0)
        if a.drive == "L":
            vdrv, vx = v1r, v2r
        elif a.drive == "R":
            vdrv, vx = v2r, v1r
        else:
            vdrv = float("nan"); vx = v2r
        xt = 20 * math.log10(vx / vdrv) if (vdrv > 0 and vx > 0) else float("nan")
        sd1 = float(np.std(np.abs(A1)) / math.sqrt(2)); sd2 = float(np.std(np.abs(A2)) / math.sqrt(2))
        print("tag=%-5s drive=%-4s f=%6.0f Hz | CH1 %.5g Vrms  CH2 %.6g Vrms | Vdrv %.5g  Vx %.6g  xtalk %+.2f dB | sd(CH1) %.3g sd(CH2) %.3g | sc %g/%g" %
              (a.tag, a.drive, f, v1r, v2r, vdrv, vx, xt, sd1, sd2, sc["CHAN1"], sc["CHAN2"]))
        fh.write("%s,%s,%s,%s,%.0f,%.6g,%.6g,%.3f,%d,%g,%g\n" %
                 (a.tag, a.loadL, a.loadR, a.drive, f, vdrv, vx, xt, a.n, sc["CHAN1"], sc["CHAN2"]))
        fh.flush()
    fh.close()
    print("saved:", out)
    inst.close()


if __name__ == "__main__":
    main()

