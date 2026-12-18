# -*- coding: utf-8 -*-
"""monitor_clip.py —— 实验 4 实时监控：CH1 波形持续读取，检测削顶（flat-top）并报警

每 ~0.3 s 读一次 CH1 屏幕波形（1000 点 / 10 ms，1 kHz 正弦 10 个周期）：
  - rms、peak、crest = peak/rms、正弦拟合残差 res_pct = R/S*100、
  - 顶部平坦度 flat_frac（|y|>0.985·peak 的样本占比）、最长连续平台点数 flat_run
  - 2/3 次谐波 dBc
  - 同时读示波器 VRMS / VPP 测量值
每 25 s 重放一次 sine_1k_0dB.wav（文件 30 s，保证连续有信号）。
检测到削顶 → 存 D4_clip.png / D4_clip_wave.csv，打印 "CLIPPING" 并退出。
日志：experiment/D4_scan_track.csv（逐次记录）
"""
import warnings
warnings.filterwarnings("ignore")
import csv
import os
import subprocess
import time

import numpy as np
import pyvisa

RES = "USB0::6833::1100::DHO9SXXXXXXXXX::0::INSTR"
EXP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiment")
WAV = os.path.join(EXP, "wav", "sine_1k_0dB_loop600.wav")
FB = os.environ.get("FOOBAR_EXE", r"C:\path\to\foobar2000.exe")   # set FOOBAR_EXE to your foobar2000.exe
MAXDUR = 1800.0   # 总时长上限 s
SIGMA = 0.25     # 10 V/div 时示波器本底噪声估计 (V rms)


def read_wave(inst):
    inst.write(":WAV:SOUR CHAN1")
    inst.write(":WAV:MODE NORM")
    inst.write(":WAV:FORM ASCii")
    pre = [float(x) for x in inst.query(":WAV:PRE?").split(",")]
    s = inst.query(":WAV:DATA?")
    v = np.array([float(x) for x in s.replace("\n", "").split(",") if x.strip()])
    return v, pre[4]


def analyze(v, dt):
    n = len(v)
    t = np.arange(n) * dt
    y = v - v.mean()
    S = float(np.sqrt((y ** 2).mean()))
    P = float(np.abs(y).max())
    crest = P / S if S > 0 else float("nan")
    M = np.column_stack([np.sin(2 * np.pi * 1000 * t), np.cos(2 * np.pi * 1000 * t), np.ones(n)])
    c, *_ = np.linalg.lstsq(M, v, rcond=None)
    A = float(np.hypot(c[0], c[1]))
    res = v - M @ c
    R = float(res.std())
    res_pct = R / S * 100 if S > 0 else float("nan")
    # 平滑后看顶部平台
    k = np.ones(3) / 3.0
    ys = np.convolve(y, k, mode="same")
    Ps = float(np.abs(ys).max())
    thr = 0.985 * Ps
    flat_frac = float((np.abs(ys) > thr).mean())
    runs = []
    run = 0
    for val in np.abs(ys) > thr:
        if val:
            run += 1
        else:
            if run:
                runs.append(run)
            run = 0
    if run:
        runs.append(run)
    flat_run = max(runs) if runs else 0
    # 谐波
    w = np.hanning(n)
    X = np.abs(np.fft.rfft(y * w))
    f = np.fft.rfftfreq(n, d=dt)
    A1 = X[(f > 900) & (f < 1100)].max()
    def hb(h):
        m = (f > h * 1000 - 80) & (f < h * 1000 + 80)
        return 20 * np.log10(max(X[m].max(), 1e-12) / max(A1, 1e-12))
    return dict(S=S, P=P, crest=crest, A=A, R=R, res_pct=res_pct, flat_frac=flat_frac,
                flat_run=flat_run, h2=hb(2), h3=hb(3))


def main():
    rm = pyvisa.ResourceManager("@py")
    inst = rm.open_resource(RES)
    inst.timeout = 5000
    # 确保 2 V/div / 1 ms/div / CH1 触发已设（若用户没动过）
    for c in (":TIM:SCAL 0.001", ":TRIG:EDGE:SOUR CHAN1", ":TRIG:EDGE:LEV 0", ":TRIG:SWE AUTO"):
        inst.write(c)
    t0 = time.time()
    last_play = t0 - 100
    logp = os.path.join(EXP, "D4_scan_track.csv")
    f = open(logp, "w", newline="", encoding="utf-8")
    w = csv.writer(f)
    w.writerow(["time", "elapsed_s", "rms_V", "peak_V", "crest", "res_pct", "flat_frac", "flat_run", "h2_dBc", "h3_dBc", "vrms_meas", "vpp_meas", "clipflag"])
    f.flush()
    prevS = 0.0
    streak = 0
    warm = 3
    print("MONITOR STARTED", flush=True)
    while time.time() - t0 < MAXDUR:
        now = time.time()
        try:
            v, dt = read_wave(inst)
        except Exception as e:
            print("read err", str(e)[:60], flush=True)
            time.sleep(0.5)
            continue
        if len(v) < 500:
            time.sleep(0.3)
            continue
        m = analyze(v, dt)
        try:
            vr = float(inst.query(":MEAS:ITEM? VRMS,CHAN1"))
            vp = float(inst.query(":MEAS:ITEM? VPP,CHAN1"))
        except Exception:
            vr = vp = float("nan")
        S = m["S"]
        cond = False
        if S > 0.8 and warm <= 0:
            clean_res = SIGMA / S * 100.0
            if m["res_pct"] > max(7.0, 2.0 * clean_res):
                cond = True
            if m["flat_frac"] > 0.22 and m["flat_run"] >= 8:
                cond = True
            if m["crest"] < 1.30:
                cond = True
        if cond:
            streak += 1
        else:
            streak = 0
        clip = streak >= 2
        if warm > 0:
            warm -= 1
        clk = time.strftime("%H:%M:%S")
        row = [clk, "%.1f" % (now - t0), "%.4f" % S, "%.4f" % m["P"], "%.3f" % m["crest"],
               "%.2f" % m["res_pct"], "%.3f" % m["flat_frac"], m["flat_run"], "%.1f" % m["h2"], "%.1f" % m["h3"],
               "%.4f" % vr, "%.4f" % vp, "CLIP" if clip else ""]
        w.writerow(row)
        f.flush()
        print(" ".join(str(x) for x in row), flush=True)
        if clip:
            try:
                np.savetxt(os.path.join(EXP, "D4_clip_wave.csv"), np.column_stack([np.arange(len(v)) * dt, v]),
                           delimiter=",", header="t_s,V", comments="", fmt="%.6e")
                png = inst.query_binary_values(":DISP:DATA? PNG", datatype="B", container=bytes)
                open(os.path.join(EXP, "D4_clip.png"), "wb").write(png)
            except Exception as e:
                print("save err", str(e)[:80], flush=True)
            print("CLIPPING DETECTED at %s  rms=%.3f V peak=%.3f V crest=%.3f res=%.2f%% flat_frac=%.3f flat_run=%d h2=%.1f h3=%.1f" % (
                clk, S, m["P"], m["crest"], m["res_pct"], m["flat_frac"], m["flat_run"], m["h2"], m["h3"]), flush=True)
            try:
                subprocess.run([FB, "/stop"], timeout=5)
                print("AUTO-STOP PLAYBACK SENT", flush=True)
            except Exception:
                pass
            break
        time.sleep(0.25)
    print("MONITOR ENDED elapsed=%.1fs" % (time.time() - t0), flush=True)
    f.close()


if __name__ == "__main__":
    main()





