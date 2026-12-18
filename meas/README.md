# Acquisition scripts (RIGOL DHO924S over USB)

These are the scripts used to take the measurements, kept as they were run (comments in Chinese). Each script writes CSV files and a `*_summary.txt` into `experiment/`.

## Setup used

- Windows, Python 3.11, `pyvisa` + `pyvisa-py` + `pyusb`, with `libusb-1.0.dll` next to `python.exe`.
- The oscilloscope's USB DEVICE port uses the **WinUSB** driver installed with Zadig (Options → List All Devices → DHO924S → WinUSB → Install Driver), not the Rigol UltraSigma driver.
- The VISA resource name is `USB0::6833::1100::<serial>::0::INSTR`. The serial number is masked as `DHO9SXXXXXXXXX` in the scripts: replace it with yours (`python -c "import pyvisa; print(pyvisa.ResourceManager('@py').list_resources())"`).

## `scope.py` examples

```
python meas/scope.py --usb idn                         # identify
python meas/scope.py --usb shot screen.png             # screenshot
python meas/scope.py --usb meas VRMS CHAN1             # one measurement
python meas/scope.py --usb wave CHAN1 ch1.csv          # screen waveform to CSV (t_s, V)
python meas/scope.py --usb sweep z.csv --r 1000 --f1 20 --f2 40000 --n 60 --vpp 1.0   # divider impedance sweep
```

Use `--host <IP>` instead of `--usb` for LAN (SCPI over TCP port 5555).

The script for each experiment is listed in Table 3-3 of the report. Known differences between comments and code are noted in Appendix A of the report.

`xtalk_s3.py` and `monitor_clip.py` start foobar2000 to play the test files; set the environment variable `FOOBAR_EXE` to the path of your `foobar2000.exe`.
