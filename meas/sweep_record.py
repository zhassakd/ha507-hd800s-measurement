# -*- coding: utf-8 -*-
"""sweep_record.py —— 连续录波形帧（12→14 V 扫描）：每 ~0.3 s 一帧 CH1 波形 + 指标

不报警、不自动停声；只记录：
  D4_sweep_frames.csv    每帧：frame, t_s, rms, peak, crest, res_pct, h2, h3, flat_frac, flat_run
  D4_sweep_waveforms.npz 每帧 1000 点波形（t 与 v 数组）
最长 240 s（或 Ctrl+C）。
"""
import warnings
warnings.filterwarnings("ignore")
import csv
import os
import time

import numpy as np
import pyvisa

RES = "USB0::6833::1100::DHO9SXXXXXXXXX::0::INSTR"
EXP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiment")
MAXDUR = 240.0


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
    R = float((v - M @ c).std())
    res_pct = R / S * 100 if S > 0 else float("nan")
    w = np.hanning(n)
    X = np.abs(np.fft.rfft(y * w))
    f = np.fft.rfftfreq(n, d=dt)
    A1 = X[(f > 900) & (f < 1100)].max()
    def hb(h):
        m = (f > h * 1000 - 80) & (f < h * 1000 + 80)
        return 20 * np.log10(max(X[m].max(), 1e-12) / max(A1, 1e-12))
    ys = np.convolve(y, np.ones(3) / 3.0, mode="same")
    Ps = float(np.abs(ys).max())
    thr = 0.985 * Ps
    runs = []
    run = 0
    for val in (np.abs(ys) > thr):
        if val:
            run += 1
        else:
            if run:
                runs.append(run)
            run = 0
    if run:
        runs.append(run)
    return dict(S=S, P=P, crest=crest, A=A, res_pct=res_pct, h2=hb(2), h3=hb(3),
                flat_frac=float((np.abs(ys) > thr).mean()), flat_run=(max(runs) if runs else 0))


def main():
    rm = pyvisa.ResourceManager("@py")
    inst = rm.open_resource(RES)
    inst.timeout = 5000
    for c in (":TIM:SCAL 0.001", ":TRIG:EDGE:SOUR CHAN1", ":TRIG:EDGE:LEV 0", ":TRIG:SWE AUTO"):
        inst.write(c)
    csvp = os.path.join(EXP, "D4_sweep_frames.csv")
    f = open(csvp, "w", newline="", encoding="utf-8")
    w = csv.writer(f)
    w.writerow(["frame", "t_s", "rms_V", "peak_V", "crest", "res_pct", "h2_dBc", "h3_dBc", "flat_frac", "flat_run"])
    f.flush()
    frames = []
    times = []
    t0 = time.time()
    i = 0
    print("SWEEP RECORDER STARTED", flush=True)
    while time.time() - t0 < MAXDUR:
        try:
            inst.write(":WAV:SOUR CHAN1")
            inst.write(":WAV:MODE NORM")
            inst.write(":WAV:FORM ASCii")
            pre = [float(x) for x in inst.query(":WAV:PRE?").split(",")]
            s = inst.query(":WAV:DATA?")
            v = np.array([float(x) for x in s.replace("\n", "").split(",") if x.strip()])
            dt = pre[4]
        except Exception as e:
            print("read err", str(e)[:60], flush=True)
            time.sleep(0.3)
            continue
        if len(v) < 500:
            time.sleep(0.2)
            continue
        m = analyze(v, dt)
        tt = time.time() - t0
        frames.append(v.copy())
        times.append(tt)
        w.writerow([i, "%.2f" % tt, "%.4f" % m["S"], "%.4f" % m["P"], "%.3f" % m["crest"],
                    "%.2f" % m["res_pct"], "%.1f" % m["h2"], "%.1f" % m["h3"],
                    "%.3f" % m["flat_frac"], m["flat_run"]])
        f.flush()
        print("%3d %6.2f  rms=%7.3f  crest=%.3f  res=%5.2f%%  h2=%5.1f  h3=%6.1f  flat=%.3f/%d" % (
            i, tt, m["S"], m["crest"], m["res_pct"], m["h2"], m["h3"], m["flat_frac"], m["flat_run"]), flush=True)
        i += 1
        time.sleep(0.12)
    np.savez(os.path.join(EXP, "D4_sweep_waveforms.npz"), t=np.array(times), v=np.array(frames))
    print("SWEEP RECORDER ENDED frames=%d elapsed=%.1fs" % (len(frames), time.time() - t0), flush=True)
    f.close()


if __name__ == "__main__":
    main()
