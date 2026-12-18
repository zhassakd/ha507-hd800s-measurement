# HA-507 + HD 800 S: modelling and measurement of a headphone amplifier and headphones

Measurements, raw data and analysis code for a lumped-parameter model of a **TEAC HA-507** headphone amplifier (single-ended 6.35 mm output) driving a **Sennheiser HD 800 S**, with a **Sony MDR-MV1** as a low-impedance reference. Everything was measured with a 12-bit oscilloscope (RIGOL DHO924S), a handheld multimeter (HIOKI DT4282) and Python. Uncertainties follow the GUM.

📄 **Full report:** [report/REPORT.md](report/REPORT.md) (also as [PDF](report/report.pdf))

## Key results

| Quantity | Result |
| --- | --- |
| Output impedance, single-ended | **3.39 ± 0.06 Ω** (k = 2), the same for every gain setting, volume position and channel |
| Shared ground (active-ground) impedance | 0.229 Ω + 5.7 µH, which makes crosstalk proportional to drive current |
| Crosstalk, 300 Ω, 1 kHz | −62 dB; estimated −64 dB on the HD 800 S and −42 dB on the MDR-MV1 |
| Maximum undistorted output | 12.2 V into 300 Ω (0.49 W); 1 % THD at 12.43 V (L), 12.54 V (R) |
| Frequency response (source removed) | ±0.01 dB, 20 Hz–20 kHz |
| Small-signal step response | Second-order system with ζ = 0.30, fn = 1.60 MHz |
| Slew rate | 20–21 V/µs (full-power bandwidth about 190 kHz) |
| HD 800 S impedance peak | 828 / 803 Ω at 115 / 127 Hz (L / R) |
| Effect of 3.39 Ω on headphone voltage (20 Hz–20 kHz) | HD 800 S 0.05 dB, MDR-MV1 0.37 dB |
| 160 Hz hum with USB source connected | Comes from the PC monitor refresh, through a USB ground loop |

The report also checks some common enthusiast claims (power cords, "colouration", amplifier pairing, "speed") against these numbers; see Section 6.2. It lists what is still unresolved as "open questions", and Section 6.3 gives the limitations of the measurements.

<p align="center"><img src="report/figures/g_z.png" width="48%"> <img src="report/figures/g_s4.png" width="48%"></p>

## Repository layout

```
ana/            analysis pipeline (Python); run_all.py reproduces every number and data figure
experiment/     raw data (CSV / NPY / NPZ) from every experiment, plus test-signal generators
meas/           acquisition scripts that drive the oscilloscope over USB (pyvisa)
ext_fr/         script to download the public HD 800 S ear-simulator data from AutoEq
report/         the report (Markdown and PDF), its figures, and the schematic script
```

## Reproducing the analysis

```bash
pip install -r requirements.txt
python ext_fr/fetch_autoeq.py     # downloads 7 public CSV files (needed for Section 4.11)
python ana/run_all.py             # about 30 s; writes ana/out/results.json and ana/out/*.png
```

The analysis starts from the raw files in `experiment/`. Impedance is recomputed from raw voltages and phases with the measured series resistor, and noise integrals are ENBW-corrected, so some quick-look values written during acquisition (in the `*_summary.txt` files) differ from the report; the report and `results.json` are authoritative. The bootstrap uses a fixed seed, so results are reproducible.

## Measuring your own amplifier

The scripts in `meas/` were written for a RIGOL DHO924S connected over USB (WinUSB driver, `pyvisa-py`); see [meas/README.md](meas/README.md). The methods (sine fitting, voltage-divider impedance, four-wire output impedance) work with any SCPI oscilloscope with two channels and a built-in generator, but expect to adapt the commands.

**Safety:** never clip an oscilloscope ground onto a balanced amplifier output, never connect a signal generator to an amplifier output, turn the volume down before rewiring, and do not wear headphones during tests.

## Notes

- The acquisition scripts in `meas/` and the `*_summary.txt` files in `experiment/` are kept as they were used, so their comments are in Chinese. The analysis code in `ana/` and the report are in English.
- One unit of each device was measured. The results describe these units, not the spread of the models.
- The public frequency-response data in Section 4.11 belong to their authors and are not redistributed here.

## Licence

Code (`ana/`, `meas/`, scripts): [MIT](LICENSE). Data in `experiment/`, the report text and figures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite as shown in [CITATION.cff](CITATION.cff).
