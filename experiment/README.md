# Raw data

Files are named by experiment. Follow-up measurements reuse the number of the experiment they extend:

| Prefix | Experiment | Report section |
| --- | --- | --- |
| D0 | Oscilloscope noise floor (probe shorted) | 3.2 |
| D4 | Maximum output and clipping (per-frame THD, raw waveforms in `.npz`) | 4.3 |
| D5 | Frequency response, 121 points | 4.4 |
| D5b | Follow-up S2: response of the AWG on its own | 4.4 |
| D6 | Square-wave response | 4.5 |
| D6b | Follow-up S1: square wave with ×10 and ×1 probes at four amplitudes | 4.5 |
| D7 | Voltage into 300 Ω, HD 800 S and MDR-MV1 at a fixed volume (per frame) | 4.7, 5.3 |
| D8 | Noise with two power cords and with the XLR cable connected | 4.10 |
| D8b | Follow-up S4: step-by-step search for the 160 Hz interference | 4.10 |
| D9 | Channel balance over the whole volume range (same frame on both channels) | 4.8, 5.4 |
| D10 | Impedance sweep, 800 points (calibration resistor, HD 800 S L/R, MDR-MV1 L/R) | 4.6, 5.2 |
| D11 | Follow-up S3: crosstalk | 4.9 |

Experiments 1–3 (DC offset, gain, two-wire output impedance) were multimeter readings; the values are in the report (Tables 4-1 and 4-2).

Notes:

- `D10_*.csv` contain the raw `V1`, `V2` and phase; the `Z` column was computed during acquisition with the first reading of the series resistor (1003.73 Ω). `ana/common.py:load_z` always recomputes Z with the measured 993.83 Ω. `*_R993.csv` are the recomputed copies.
- `D11_crosstalk_attempt*_lowdrive.csv` are the preliminary low-level runs; `D11_crosstalk_buggy_complexmean.csv` is an early run with a phase-averaging bug, kept for the record and not used.
- `D8b_step3_at160Hz_unintended.csv` is the extra baseline taken when the first attempt to change the refresh rate failed (used as a repeatability check). `D8b_step4_far2m.csv` and `D8b_step5.csv` are steps 5 and 4 of the report's table (renumbered in order of execution).
- `*_summary.txt` are the quick-look notes written during acquisition (in Chinese). Some values in them were later corrected (ENBW, exact-bin tones, series resistor); the report is authoritative.
- `make_wav.py` and `make_wav_s3.py` generate the test WAV files (44.1 kHz / 24 bit).
