# -*- coding: utf-8 -*-
"""make_wav.py —— 生成准备书表 5 的 6 个 WAV 测试文件（44.1 kHz / 24 bit 单声道）

dBFS 约定：−X dBFS 指**峰值**（0 dBFS = 满刻度峰值：正弦 RMS = 0.707 FS）。
每个文件 / 每个频点段都带 10 ms 升余弦淡入淡出；steps 的 31 个频点每点 12 s 连续排列，
第 n 个频点（从 0 数）的起始时间 = n × 12 s。
"""
import os
import wave
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wav")
os.makedirs(OUT, exist_ok=True)
FS = 44100
FULL = 8388607  # 2^23 - 1

FREQS = [20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500,
         630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300,
         8000, 10000, 12500, 16000, 20000]


def write_wav(name, x):
    x = np.clip(x, -1.0, 1.0)
    v = np.round(x * FULL).astype(np.int32)
    b = np.empty(v.size * 3, dtype=np.uint8)
    b[0::3] = (v & 0xFF).astype(np.uint8)
    b[1::3] = ((v >> 8) & 0xFF).astype(np.uint8)
    b[2::3] = ((v >> 16) & 0xFF).astype(np.uint8)
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(3)
        w.setframerate(FS)
        w.writeframes(b.tobytes())
    print("%-24s %6.1f s  peak %7.2f dBFS" % (name, v.size / FS, 20 * np.log10(np.abs(v).max() / FULL)))


def fade(n):
    w = np.ones(n)
    k = min(int(0.010 * FS), n // 4)   # 10 ms
    if k > 1:
        ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        w[:k] = ramp
        w[-k:] = ramp[::-1]
    return w


def sine(name, db, dur):
    t = np.arange(int(round(dur * FS))) / FS
    x = 10 ** (db / 20) * np.sin(2 * np.pi * 1000.0 * t) * fade(t.size)
    write_wav(name, x)


sine("sine_1k_-60dB.wav", -60, 30)
sine("sine_1k_-40dB.wav", -40, 30)
sine("sine_1k_-20dB.wav", -20, 60)
sine("sine_1k_0dB.wav", 0, 30)

# 1/3 octave steps: 31 tones × 12 s, −20 dBFS
dur = 12.0
segs = []
for f in FREQS:
    t = np.arange(int(round(dur * FS))) / FS
    segs.append(10 ** (-20 / 20) * np.sin(2 * np.pi * f * t) * fade(t.size))
write_wav("steps_third_oct.wav", np.concatenate(segs))

write_wav("silence.wav", np.zeros(int(60 * FS)))

# 说明文件
with open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8") as f:
    f.write("表 5 测试 WAV（44.1 kHz / 24 bit / 单声道）\n")
    f.write("dBFS 定义：峰值。0 dBFS = 满刻度峰值，正弦有效值 = 0.707 FS。\n")
    f.write("每段含 10 ms 淡入淡出；steps 每点 12 s，连续排列。\n\n")
    f.write("steps_third_oct.wav 时间表（第 n 点从 n×12 s 开始）：\n")
    for i, fr in enumerate(FREQS):
        f.write("  %2d  %7.1f Hz  start %3d s\n" % (i + 1, fr, i * 12))
    f.write("\n用于实验 7 的 5 个频点：50 Hz(第5点,48s)、100 Hz(第8点,84s)、125 Hz(第9点,96s)、200 Hz(第11点,120s)、1 kHz(第18点,204s)\n")
print("done:", OUT)
