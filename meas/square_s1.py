# -*- coding: utf-8 -*-
"""square_s1.py —— S1 方波响应复测（探头 ×10 / ×1；0.2/0.5/1.0/2.0 Vpp）

接线：AWG（内置，方波）→ BNC→RCA → HA-507 RCA 输入（R）；输入选 RCA；XLR 拔；
      High；音量最大；300 Ω 假负载接 R；CH1 → R 输出端（探头地夹短 / 接地针）。
用法：
    python meas\\square_s1.py --tag x10 --probe 10 --vpps 0.2 0.5 1.0 2.0
    python meas\\square_s1.py --tag src --probe 10 --vpps 0.2 0.5 1.0 2.0   （源检查：RCA 从 HA-507 拔下，探头直接测 AWG）
    python meas\\square_s1.py --tag x1  --probe 1  --vpps 0.2               （对照）
输出：experiment\\D6b_{tag}.csv（每档一帧完整波形：vpp_in,t_s,V）
     experiment\\D6b_{tag}_res.txt（每档结果：Vpp, tr, 过冲, 振铃, 最大斜率, 音量/量程…）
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
from square_d6 import analyze  # noqa: E402

EXP = os.path.join(os.path.dirname(HERE), "experiment")

SCALES = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]


def pick_scale(vpp_in):
    """输出约 5.5×输入；峰值 ≤ 3 div → scale ≈ vpp_in（V/div）"""
    pk = 5.5 * vpp_in / 2.0
    for s in SCALES:
        if pk <= 3.0 * s:
            return s
    return SCALES[-1]


def slew(t, y, t10, t90, amp):
    """上升沿最大斜率 (V/µs)：在 t10→t90 区间，对 3 点平滑后的波形做中心差分取最大。"""
    y = np.asarray(y, float)
    ys = np.convolve(y, np.ones(3) / 3.0, mode="same")
    dt = float(t[1] - t[0])
    valid = (t >= t10) & (t <= t90)
    if valid.sum() < 3 or dt <= 0:
        return float("nan"), float("nan")
    dy = np.gradient(ys, dt)
    mx = float(np.max(dy[valid])) / 1e6
    avg = 0.8 * amp / (t90 - t10) / 1e6 if t90 > t10 else float("nan")
    return mx, avg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="x10")
    ap.add_argument("--probe", type=int, default=10)
    ap.add_argument("--vpps", type=float, nargs="*", default=[0.2, 0.5, 1.0, 2.0])
    ap.add_argument("--f", type=float, default=1000.0)
    ap.add_argument("--tbase", type=float, default=2e-6)
    ap.add_argument("--ch", default="CHAN1")
    a = ap.parse_args()
    CH = a.ch
    OTHER = "CHAN2" if CH == "CHAN1" else "CHAN1"

    c, idn = scope.connect(None, True)
    print("已连接:", idn)
    c.write(":%s:DISP ON" % CH); c.write(":%s:DISP OFF" % OTHER)
    c.write(":%s:COUP DC" % CH); c.write(":%s:BWL 20M" % CH); c.write(":%s:OFFS 0" % CH)
    c.write(":%s:PROB %d" % (CH, a.probe))
    c.write(":%s:SCAL 1" % CH)
    print("PROB:", c.query(":%s:PROB?" % CH).strip(), "SCAL:", c.query(":%s:SCAL?" % CH).strip(), "| ERR:", c.query(":SYST:ERR?").strip())

    # AFG 方波
    c.write(":SOUR:FUNC SQU"); c.write(":SOUR:VOLT:AMPL %g" % a.vpps[0])
    c.write(":SOUR:VOLT:OFFS 0"); c.write(":SOUR:FREQ %.6g" % a.f)
    c.write(":SOUR:OUTP:STAT ON")
    time.sleep(0.3)
    print("AFG:", c.query(":SOUR:FUNC?").strip(), c.query(":SOUR:VOLT:AMPL?").strip(), c.query(":SYST:ERR?").strip())
    for cmd in (":TRIG:MODE EDGE", ":TRIG:EDGE:SOUR %s" % CH, ":TRIG:EDGE:SLOPE POS", ":TRIG:EDGE:LEV 0", ":TRIG:SWE AUTO"):
        c.write(cmd)
    c.write(":RUN")

    cpath = os.path.join(EXP, "D6b_%s.csv" % a.tag)
    fh = open(cpath, "w", encoding="utf-8")
    fh.write("vpp_in,t_s,V\n")
    res = []
    try:
        for vpp in a.vpps:
            sc = pick_scale(vpp)
            c.write(":%s:SCAL %g" % (CH, sc))
            c.write(":TIM:SCAL %.6g" % a.tbase)
            c.write(":TIM:OFFS 0")
            c.write(":SOUR:FREQ %.6g" % a.f)
            c.write(":SOUR:VOLT:AMPL %g" % vpp)
            time.sleep(0.7)
            t, y, _ = scope._wave_and_preamble(c, CH)
            t = np.asarray(t); y = np.asarray(y, float)
            r = analyze(t, y)
            r["slope_max"], r["slope_avg"] = slew(t, y, r["t10"], r["t90"], r["amp"])
            r["vpp_in"] = vpp; r["scale"] = sc
            for x, v in zip(t, y):
                fh.write("%g,%.9g,%.6f\n" % (vpp, x, v))
            fh.flush()
            res.append(r)
            print("in %.2f Vpp | scale %.2g V/div | out Vpp %.3f | Vlow %.3f Vhigh %.3f | tr %.4f µs | os %.2f %% | ring %.2f µs (np=%d) | slew max %.2f avg %.2f V/µs" %
                  (vpp, sc, r["amp"], r["lo"], r["hi"], r["tr"] * 1e6, r["os_pct"], r["ring_us"], r["npeaks"],
                   r["slope_max"], r["slope_avg"]))
            try:
                scope.cmd_shot(c, os.path.join(EXP, "D6b_%s_%gVpp.png" % (a.tag, vpp)))
            except Exception as e:
                print("  shot fail", e)
        np.save(os.path.join(EXP, "D6b_%s_note.npy" % a.tag), np.array([a.probe]))
    finally:
        try:
            c.write(":SOUR:OUTP:STAT OFF")
            c.write(":TIM:SCAL 0.001")
        except Exception:
            pass
        c.close()
    fh.close()

    rpath = os.path.join(EXP, "D6b_%s_res.txt" % a.tag)
    with open(rpath, "w", encoding="utf-8") as f:
        f.write("tag=%s ch=%s probe=×%d f=%g Hz tbase=%g µs/div  date=%s\n" % (a.tag, CH, a.probe, a.f, a.tbase * 1e6, time.strftime("%Y-%m-%d %H:%M:%S")))
        f.write("vpp_in,scale_Vdiv,Vlow,Vhigh,Vpp,tr_us,overshoot_pct,ring_us,npeaks,slew_max_Vus,slew_avg_Vus\n")
        for r in res:
            f.write("%.2f,%.2g,%.5f,%.5f,%.5f,%.5f,%.2f,%.4f,%d,%.2f,%.2f\n" %
                    (r["vpp_in"], r["scale"], r["lo"], r["hi"], r["amp"], r["tr"] * 1e6, r["os_pct"], r["ring_us"], r["npeaks"],
                     r["slope_max"], r["slope_avg"]))
    print("saved:", cpath, rpath)


if __name__ == "__main__":
    main()


