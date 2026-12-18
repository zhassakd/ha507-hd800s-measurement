# -*- coding: utf-8 -*-
"""make_wav_s3.py —— S3 串扰测试用：单声道驱动（另一声道数字静音）的立体声 WAV

输出（experiment\\wav\\）：
  xtalk_L_100.wav / xtalk_L_1k.wav / xtalk_L_10k.wav   （只有左声道正弦，右声道全 0）
  xtalk_R_100.wav / xtalk_R_1k.wav / xtalk_R_10k.wav   （只有右声道正弦，左声道全 0）
44.1 kHz / 24 bit / 立体声；−20 dBFS（峰值）；30 s；每段 10 ms 淡入淡出。
"""
import os
import wave
import numpy as np

FS = 44100
FULL = 8388607
DUR = 30.0
LVL = 10 ** (-20 / 20)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wav")


def fade(n):
    w = np.ones(n)
    k = min(int(0.010 * FS), n // 4)
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
    w[:k] = ramp
    w[-k:] = ramp[::-1]
    return w


def write_stereo(name, xl, xr):
    v = np.empty((len(xl) * 2,), dtype=np.int32)
    v[0::2] = np.round(np.clip(xl, -1, 1) * FULL)
    v[1::2] = np.round(np.clip(xr, -1, 1) * FULL)
    b = np.empty(v.size * 3, dtype=np.uint8)
    b[0::3] = (v & 0xFF).astype(np.uint8)
    b[1::3] = ((v >> 8) & 0xFF).astype(np.uint8)
    b[2::3] = ((v >> 16) & 0xFF).astype(np.uint8)
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(FS)
        w.writeframes(b.tobytes())
    print("%-20s peak %.2f dBFS  %.1f s" % (name, 20 * np.log10(np.abs(v).max() / FULL), len(xl) / FS))


def main():
    t = np.arange(int(round(DUR * FS))) / FS
    for ch in ("L", "R"):
        for f, fname in ((100.0, "100"), (1000.0, "1k"), (10000.0, "10k")):
            x = LVL * np.sin(2 * np.pi * f * t) * fade(t.size)
            zero = np.zeros_like(x)
            if ch == "L":
                write_stereo("xtalk_L_%s.wav" % fname, x, zero)
            else:
                write_stereo("xtalk_R_%s.wav" % fname, zero, x)


if __name__ == "__main__":
    main()
