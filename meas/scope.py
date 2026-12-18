# -*- coding: utf-8 -*-
"""scope.py —— Rigol DHO924S 采集 / 扫频脚本（标准库 + numpy；USB 走 pyvisa）

两种连接方式：
  USB（USBTMC，需 WinUSB 驱动）:  python meas/scope.py --usb idn
  LAN（SCPI over TCP 5555）   :  set SCOPE_IP=192.168.1.51  &  python meas/scope.py idn

常用命令：
  idn                         连通性测试（*IDN?）
  shot  out.png               截屏（PNG）
  meas  VRMS CHAN1            单项测量（VRMS / VPP / FREQuency / RDPHASE …
  wave  CHAN1 out.csv         屏幕波形 → CSV（两列 t_s, V）
  sweep out.csv --r 1000 --f1 20 --f2 40000 --n 60 --vpp 1.0
                              两通道分压法自动扫频 → |Z(f)| 与相位
"""
import os
import sys
import time
import math
import socket
import warnings

warnings.filterwarnings("ignore")

try:
    import numpy as np
except Exception:
    np = None

DEFAULT_PORT = 5555
USB_RESOURCE_HINT = "USB0::"


# ============================================================ 传输层
class SocketConn:
    """LAN：SCPI over TCP 5555"""

    def __init__(self, host, port=DEFAULT_PORT, timeout=10.0):
        self.s = socket.create_connection((host, port), timeout=timeout)
        self.s.settimeout(timeout)

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass

    def write(self, cmd):
        self.s.sendall((cmd + "\n").encode("ascii", "replace"))

    def _recv(self, n):
        buf = b""
        while len(buf) < n:
            part = self.s.recv(n - len(buf))
            if not part:
                raise EOFError("示波器断开了连接")
            buf += part
        return buf

    def _readline_bytes(self):
        buf = b""
        while True:
            c = self.s.recv(1)
            if not c:
                raise EOFError("示波器断开了连接")
            if c == b"\n":
                break
            buf += c
        return buf

    def query(self, cmd):
        self.write(cmd)
        return self._readline_bytes().decode("utf-8", "replace").strip()

    def query_block(self, cmd):
        """截图等二进制块：兼容 #<n><len><payload> 与普通文本"""
        self.write(cmd)
        head = self._recv(1)
        if head != b"#":
            rest = head + self._readline_bytes()
            raise RuntimeError("不是二进制块，收到: %r" % rest[:40])
        nd = int(self._recv(1))
        blen = int(self._recv(nd))
        payload = self._recv(blen)
        try:
            self._recv(2)
        except Exception:
            pass
        return payload

    def query_wave_ascii(self, cmd):
        """ASCII 波形：可能是裸逗号串（以 \\n 结束），也可能是 IEEE 块"""
        self.write(cmd)
        first = self._recv(1)
        if first == b"#":
            nd = int(self._recv(1))
            blen = int(self._recv(nd))
            data = self._recv(blen)
            try:
                self._recv(1)
            except Exception:
                pass
            return data.decode("ascii", "replace")
        return (first + self._readline_bytes()).decode("ascii", "replace")


class VisaConn:
    """USB（USBTMC）通过 pyvisa（@py 后端 / pyusb / libusb）"""

    def __init__(self, resource=None, timeout=20000):
        import pyvisa
        self.rm = pyvisa.ResourceManager("@py")
        if resource is None:
            cands = [r for r in self.rm.list_resources() if r.startswith(USB_RESOURCE_HINT)]
            if not cands:
                raise RuntimeError("没有找到 USB 仪器；请确认 WinUSB 驱动与 pyvisa-py/libusb")
            resource = cands[0]
        self.resource = resource
        self.inst = self.rm.open_resource(resource)
        self.inst.timeout = timeout

    def close(self):
        try:
            self.inst.close()
        except Exception:
            pass

    def write(self, cmd):
        self.inst.write(cmd)

    def query(self, cmd):
        return self.inst.query(cmd).strip()

    def query_block(self, cmd):
        return self.inst.query_binary_values(cmd, datatype="B", container=bytes)

    def query_wave_ascii(self, cmd):
        return self.inst.query(cmd)


def connect(host=None, usb=False, port=DEFAULT_PORT, timeout=10.0):
    if usb or not host:
        c = VisaConn()
    else:
        c = SocketConn(host, port, timeout)
    idn = c.query("*IDN?")
    return c, idn


# ============================================================ 命令
def cmd_idn(c):
    print(c.query("*IDN?"))


def cmd_shot(c, path):
    data = c.query_block(":DISP:DATA? PNG")
    with open(path, "wb") as f:
        f.write(data)
    print("截图已保存:", path, len(data), "bytes")


def cmd_meas(c, item, ch):
    print(c.query(":MEAS:ITEM? %s,%s" % (item, ch)))


def _parse_ascii_wave(s):
    vals = [float(x) for x in s.replace("\n", "").split(",") if x.strip()]
    return np.array(vals)


def _wave_and_preamble(c, ch):
    c.write(":WAV:SOUR %s" % ch)
    c.write(":WAV:MODE NORM")
    c.write(":WAV:FORM ASCii")
    pre = [float(x) for x in c.query(":WAV:PRE?").split(",")]
    data = c.query_wave_ascii(":WAV:DATA?")
    vals = _parse_ascii_wave(data)
    xinc, xorg, xref = pre[4], pre[5], pre[6]
    t = (np.arange(len(vals)) - xref) * xinc + xorg
    return t, vals, pre


def cmd_wave(c, ch, path, points=None):
    """屏幕波形（NORM，ASCII）→ CSV：两列 t_s, V"""
    was_running = c.query(":TRIG:STAT?").strip().upper() != "STOP"
    c.write(":STOP")
    if points:
        c.write(":WAV:POIN %d" % points)
    t, vals, pre = _wave_and_preamble(c, ch)
    with open(path, "w", encoding="utf-8") as f:
        f.write("t_s,V\n")
        for a, b in zip(t, vals):
            f.write("%.9g,%.6g\n" % (a, b))
    print("波形已保存:", path, len(vals), "点, dt=%.3g s" % pre[4], "| ERR:", c.query(":SYST:ERR?").strip())
    if was_running:
        c.write(":RUN")


def _sine_fit(t, y, f):
    """最小二乘拟合 y = A cos(2πft + φ) + c，返回 (A, φ, c)"""
    w = 2 * math.pi * f
    M = np.column_stack([np.cos(w * t), np.sin(w * t), np.ones_like(t)])
    coef, *_ = np.linalg.lstsq(M, y, rcond=None)
    a, b, c0 = coef
    return float(np.hypot(a, b)), float(math.atan2(-b, a)), float(c0)


def setup_afg(c, vpp):
    """打开内置信号源：正弦，输出开启（S 型号才有）。

    实测 DHO924S 的内置信号源命令不带通道号：:SOUR:FUNC / :SOUR:FREQ / :SOUR:VOLT:AMPL / :SOUR:OUTP:STAT
    """
    cmds = [":SOUR:FUNC SIN", ":SOUR:VOLT:AMPL %g" % vpp, ":SOUR:VOLT:OFFS 0", ":SOUR:OUTP:STAT ON"]
    ok = True
    for cmd in cmds:
        c.write(cmd)
        e = c.query(":SYST:ERR?").strip()
        if not e.startswith("0"):
            print("  [AFG] %s -> %s" % (cmd, e))
            ok = False
    print("  [AFG] %s，%.3g Vpp" % ("已输出" if ok else "设置失败", vpp))
    return ok


def setup_channels(c, bw20=True):
    for ch in ("CHAN1", "CHAN2"):
        c.write(":%s:COUP DC" % ch)
        c.write(":%s:PROB 1" % ch)
        c.write(":%s:OFFS 0" % ch)
        if bw20:
            c.write(":%s:BWL 20M" % ch)
        e = c.query(":SYST:ERR?").strip()
        if not e.startswith("0"):
            print("  [CH] %s -> %s" % (ch, e))


def cmd_sweep(c, path, r_ohm=1000.0, f1=20.0, f2=40000.0, n=60, vpp=1.0, settle=0.25):
    """两通道分压法自动扫频：Z = R * U2 / (U1 - U2)

    接线：AFG 输出 → R(已知，实测值) → 被测件 → 地
          CH1 接 R 之前（源电压 U1），CH2 接 R 之后（被测件两端 U2）
    """
    if np is None:
        raise SystemExit("需要 numpy")
    setup_channels(c)
    if not setup_afg(c, vpp):
        raise SystemExit("内置信号源不可用，请用外部信号源并手动调频")
    freqs = np.geomspace(f1, f2, int(n))
    rows = []
    print("  f/Hz      U1/V      U2/V    ∠(U2-U1)    |Z|/Ω    ∠Z/°")
    for f in freqs:
        c.write(":TIM:SCAL %.4g" % (0.35 / f))
        c.write(":SOUR:FREQ %.6g" % f)
        time.sleep(max(settle, 4.0 / f))
        t1, u1, _ = _wave_and_preamble(c, "CHAN1")
        t2, u2, _ = _wave_and_preamble(c, "CHAN2")
        a1, p1, _ = _sine_fit(t1, u1, f)
        a2, p2, _ = _sine_fit(t2, u2, f)
        H = (a2 / a1) * complex(math.cos(p2 - p1), math.sin(p2 - p1))
        Z = r_ohm * H / (1.0 - H)
        ph = math.degrees(math.atan2(Z.imag, Z.real))
        rows.append((f, a1, a2, math.degrees(p2 - p1), abs(Z), ph, Z.real, Z.imag))
        print("  %8.1f  %9.5f  %9.6f  %8.1f  %9.2f  %8.1f" % (f, a1, a2, math.degrees(p2 - p1), abs(Z), ph))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("f_Hz,U1_V,U2_V,phase_deg,Z_ohm,Z_phase_deg,Z_re,Z_im\n")
        for row in rows:
            fh.write("%.6g,%.6g,%.6g,%.4f,%.5g,%.4f,%.5g,%.5g\n" % row)
    print("已保存:", path, "｜ R =", r_ohm, "Ω")
    c.write(":SOUR:OUTP:STAT OFF")
    return rows


# ============================================================ CLI
def main(argv):
    usb = False
    host = os.environ.get("SCOPE_IP", "")
    port = DEFAULT_PORT
    args = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--usb":
            usb = True
            host = ""
            i += 1
        elif a == "--host":
            host = argv[i + 1]
            i += 2
        elif a == "--port":
            port = int(argv[i + 1])
            i += 2
        else:
            args.append(a)
            i += 1

    if not args:
        print(__doc__)
        return
    if not usb and not host:
        print("请加 --usb（USB）或设置 SCOPE_IP（LAN）；例如：python meas/scope.py --usb idn")
        return

    cmd = args[0]
    c, idn = connect(host, usb, port)
    print("已连接:", idn)
    try:
        if cmd == "idn":
            cmd_idn(c)
        elif cmd == "shot":
            cmd_shot(c, args[1])
        elif cmd == "meas":
            cmd_meas(c, args[1], args[2] if len(args) > 2 else "CHAN1")
        elif cmd == "wave":
            cmd_wave(c, args[1], args[2], int(args[3]) if len(args) > 3 else None)
        elif cmd == "sweep":
            out = args[1]
            kw = {}
            j = 2
            while j < len(args):
                kw[args[j].lstrip("-")] = float(args[j + 1])
                j += 2
            cmd_sweep(c, out, r_ohm=kw.get("r", 1000.0), f1=kw.get("f1", 20.0),
                      f2=kw.get("f2", 40000.0), n=int(kw.get("n", 60)),
                      vpp=kw.get("vpp", 1.0), settle=kw.get("settle", 0.25))
        else:
            print("未知命令:", cmd)
    finally:
        c.close()


if __name__ == "__main__":
    main(sys.argv[1:])
