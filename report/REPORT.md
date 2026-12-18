# Lumped-Parameter Electroacoustic Modelling and Measurement of a Single-Ended Headphone Amplifier and Dynamic Headphones

### A case study of the TEAC HA-507 and Sennheiser HD 800 S

Clement Zhang · December 2026

**Abstract.** Manufacturers rarely publish key electrical parameters of headphone amplifiers such as output impedance, so enthusiast claims about "colouration", "hard-to-drive" headphones, "amplifier pairing" and "noise-reducing power cords" are hard to test. This report studies a TEAC VRDS-701 → TEAC HA-507 → Sennheiser HD 800 S playback system, with a Sony MDR-MV1 as a low-impedance reference. It builds a lumped-parameter model from the amplifier output stage to the electro-mechano-acoustic conversion in the headphone, carries out 15 measurements with a 12-bit oscilloscope, a handheld multimeter and Python scripts, evaluates uncertainties according to the GUM, and re-runs the whole analysis from the raw data (combination of methods, information criteria with an effective sample size, block bootstrap). The output impedance of the HA-507 single-ended port is 3.39 ± 0.06 Ω (k = 2), independent of gain setting, volume and channel. About 0.23 Ω of it is an active-ground impedance shared by both channels (0.229 Ω + 5.7 µH), which makes crosstalk proportional to drive current (−62 dB into 300 Ω). The maximum undistorted output is 12.2 V into 300 Ω; after removing the source, the voltage frequency response is ±0.01 dB over 20 Hz–20 kHz; the small-signal step response fits a second-order system with ζ = 0.30 and fn = 1.60 MHz; the slew rate is 20–21 V/µs. The HD 800 S impedance peaks at 828 / 803 Ω (115 / 127 Hz). The high equivalent Re of the LR2 model comes from its inductance model and drops to about 328 Ω with the Leach model; the MDR-MV1 needs a model with an acoustic branch. At the same output impedance, the load-voltage variation of the MDR-MV1 is about 7.4 times that of the HD 800 S. A 160 Hz interference series that appears when the USB source is connected comes from the PC monitor refresh, through a ground loop formed by the USB ground; its harmonics are 9–13 dB above the hearing threshold. Changing the power cord made no measurable difference. The identified impedance parameters plus one acoustic-load corner frequency match the mean of three major public ear-simulator responses to 0.77 dB rms over 20 Hz–1 kHz (0.6–1.6 dB for individual data sets). In one experiment the MDR-MV1 showed an effective output impedance of about 2.6 Ω; its level and swing are both explained by an extra contact resistance of about 6–8 Ω, still to be confirmed by a repeat measurement.

**Keywords:** headphone amplifier; output impedance; active ground; crosstalk; impedance measurement; Thiele–Small parameters; measurement uncertainty; bootstrap; ground loop

**Code and data:** <https://github.com/zhassakd/ha507-hd800s-measurement>

*This is an English translation of the author's Chinese report. Section numbers, tables and figures follow the original.*

## Contents

- [1 Introduction](#1-introduction)
- [2 System model](#2-system-model)
- [3 Measurement system and methods](#3-measurement-system-and-methods)
- [4 Results](#4-results)
- [5 Data analysis](#5-data-analysis)
- [6 Discussion](#6-discussion)
- [7 Conclusions](#7-conclusions)
- [References](#references)
- [Appendix A Data files](#appendix-a-data-files)

## 1 Introduction

### 1.1 Background

A playback system built from a headphone amplifier and a pair of dynamic headphones is, electrically, a simple network: a voltage source, a source impedance, and a load whose impedance changes with frequency. Among enthusiasts, however, many claims about it circulate that are hard to test: the amplifier "colours" the sound, high-impedance headphones are "hard to drive", low-impedance headphones are "picky about amplifiers", a better power cord "lowers the noise floor", the source "brings in hum", and so on. Some of these claims have a physical basis and some do not. Judging them requires a few basic quantities: the amplifier's output impedance, gain structure, maximum output, frequency and transient response, and the complex impedance of the headphones over the whole audio band.

The headphone standard IEC 60268-7 [2] defines the rated source impedance and the conditions for frequency-response measurement, but manufacturers often do not publish the most important numbers. The TEAC HA-507 used here comes with frequency response, THD+N and signal-to-noise figures, but no output impedance for the single-ended port [17][21]. The Sennheiser HD 800 S is specified only as 300 Ω nominal with 102 dB SPL/V sensitivity [16]; neither an impedance curve nor driver parameters are published. In public reviews, amplifiers and headphones are usually measured separately: Reference Audio Analyzer, RTINGS and others publish acoustic frequency responses and sensitivities of headphones [18][23][24], while the HA-507 and VRDS-701 have only subjective reviews and teardowns, with no third-party electrical measurements available in the public literature. Work that treats one signal chain as a whole, starting from a model and checking it against measurement, is rare.

### 1.2 Aims

The object of study is the author's own system: TEAC VRDS-701 (CD player and USB DAC) → TEAC HA-507 (headphone amplifier) → Sennheiser HD 800 S, with a Sony MDR-MV1 as a low-impedance reference. The work covers:

1\. A lumped-parameter model from the amplifier output stage to the electro-mechano-acoustic conversion in the headphone, with closed-form expressions for load-voltage deviation, crosstalk, transient response and ground-loop noise (Chapter 2).

2\. A reproducible measurement system built from a 12-bit oscilloscope and a handheld multimeter, with all acquisition and analysis done in Python and uncertainties evaluated according to the GUM [3] (Chapter 3).

3\. Eleven basic experiments and four follow-up measurements, giving the output impedance, gain, maximum output, frequency response, slew rate, crosstalk and noise of the HA-507 single-ended port, and the complex impedance of both headphones (Chapter 4).

4\. A second-pass analysis of the raw data: consistency of several output-impedance methods, information-criterion comparison of impedance models with bootstrap confidence intervals, a full-band inverse fit with sensitivity analysis, and a regression of channel balance against level (Chapter 5).

5\. A first comparison of the low-frequency acoustic model with public ear-simulator data, and answers to common enthusiast claims at the level of the electrical signal (Section 4.11, Chapter 6).

### 1.3 Scope and conventions

Only the single-ended (6.35 mm) port of the HA-507 is measured; the author does not use the balanced port, so it is untested. Sound pressure levels are always converted from sensitivity and are not measured. The rated sensitivity of the HD 800 S is 102 dB SPL/V [16]; third parties measured 105.1–105.9 dB SPL/V at 1 kHz [22][23]. The text uses the rated value and gives the result for the measured value where it matters. Left and right are defined by the labels on the VRDS-701 rear panel. Unless stated otherwise, "±" is followed by the expanded uncertainty (coverage factor $k = 2$).

Every conjecture is marked as "Open question N" together with a way to test it; untested conjectures are not used as conclusions.

## 2 System model

### 2.1 Lumped-parameter approximation

At 20 kHz the electromagnetic wavelength in a cable is about 10 km, and no segment of the signal chain is longer than 3 m, so transmission-line effects can be ignored in the audio band and the amplifier, cables and headphones treated as lumped elements. On the acoustic side, the wavelength of sound at 20 kHz is 17 mm, comparable to the earcup and ear canal, so the high-frequency sound field cannot be described with lumped parameters; the acoustic model in this report is used only below 1 kHz (Section 2.5).

### 2.2 Amplifier output stage

For small signals in the linear range, each output of the amplifier can be represented by a Thévenin equivalent: an open-circuit voltage $V_o$ in series with an output impedance $Z_{out}$. With a load $Z_L$ the load voltage is

$$
V_L = V_o\,\frac{Z_L}{Z_L + Z_{out}} \tag{2-1}
$$

The HA-507 single-ended port is not a simple "hot-side amplifier + ground". The manual states that in single-ended operation the internal balanced amplifiers are switched to an active-ground configuration: in each channel one amplifier drives the hot terminal (Tip or Ring) and another drives the plug sleeve to 0 V [21]. Because a single-ended plug has only one sleeve, the return currents of the left and right drivers must meet there (Figure 2-1). Let $Z_g$ be the impedance from the sleeve to an ideal ground (including the closed-loop output impedance of the ground-side amplifier, the socket contact and the external wiring). The output impedance seen by one loaded channel then splits into

$$
Z_{out} = Z_{hot} + Z_g \tag{2-2}
$$

and when both channels carry current, the sleeve voltage is

$$
V_g = (I_L + I_R)\,Z_g \tag{2-3}
$$

If only L is driven and the R input is zero, the R hot-side amplifier outputs 0 V, and $V_x \approx -I_L Z_g$ appears across the R load ($Z_g \ll Z_{L,R}$). The crosstalk is therefore

$$
X = 20\log_{10}\left|\frac{V_x}{V_{drv}}\right| \approx 20\log_{10}\left|\frac{Z_g}{Z_{L,drv}}\right| \tag{2-4}
$$

Eq. (2-4) has a testable consequence: the crosstalk is proportional to the load current on the driven side and essentially independent of the load on the victim side. Capacitive coupling between wires would instead make it proportional to voltage. The closed-loop output impedance of a feedback amplifier becomes inductive as the loop gain falls with frequency [12], so $Z_g$ is approximated by a resistance plus an inductance:

$$
Z_g(f) = R_g + j2\pi f L_g \tag{2-5}
$$

<p align="center"><img src="figures/sch_ag.png" width="720"></p>

*Figure 2-1. Equivalent circuit of the active-ground single-ended port and the crosstalk mechanism*

### 2.3 Electrical model of a dynamic headphone

The input impedance of a dynamic driver consists of the voice-coil resistance, its inductance, and the motional impedance. Eddy currents make the voice-coil inductance "saturate" as frequency rises; this is described by the LR2 semi-inductance model [8][9]:

$$
Z(\omega) = R_e + \frac{j\omega L_e R_2}{R_2 + j\omega L_e} + \frac{(Bl)^2}{Z_m(\omega)},\qquad Z_m = R_{ms} + j\omega M_{ms} + \frac{1}{j\omega C_{ms}} \tag{2-6}
$$

In terms of Thiele–Small parameters [5][6][7]:

$$
R_{ms} = \frac{\omega_s M_{ms}}{Q_{ms}},\qquad (Bl)^2 = \frac{\omega_s M_{ms} R_e}{Q_{es}},\qquad C_{ms} = \frac{1}{\omega_s^2 M_{ms}} \tag{2-7}
$$

Electrical impedance alone cannot separate $M_{ms}$ from $C_{ms}$ and $Bl$ [6]. $M_{ms}$ is therefore fixed during identification, and the resulting $Bl$ and $C_{ms}$ are meaningful only under that assumption; $f_s$, $Q_{ms}$, $Q_{es}$ and $R_e$ do not depend on the choice of $M_{ms}$.

An open-back headphone has damping material and vents behind the diaphragm. Air flowing through the damping mesh acts as both an acoustic resistance and an acoustic mass. Referred to the mechanical side, this adds a branch of acoustic resistance $R_a$ in parallel with acoustic mass $M_a$, in series inside $Z_m$:

$$
Z_m' = R_{ms} + j\omega M_{ms} + \frac{1}{j\omega C_{ms}} + \frac{j\omega M_a R_a}{R_a + j\omega M_a} \tag{2-8}
$$

Section 5.2 compares Eq. (2-6) and Eq. (2-8) with information criteria.

### 2.4 Coupling between amplifier and headphone

Apply Eq. (2-1) to a comparison of two loads: at the same volume setting, first use a resistor $R_L$ as the load, then the headphone. The ratio of the two voltages is

$$
\Delta(f) = 20\log_{10}\left|\frac{Z_{sp}}{Z_{sp} + Z_{out}}\right| - 20\log_{10}\frac{R_L}{R_L + Z_{out} + r_c},\qquad Z_{sp} = Z_{D10} - r_c \tag{2-9}
$$

This includes the topology of the test wiring (Section 3.6). The dummy load sits on a terminal block, and its current flows through the breakout-box leads $r_c$. The headphone is plugged into the other socket of a splitter; the oscilloscope measures the voltage at the splitter through the same breakout box, and no load current flows in those leads. The headphone impedance $Z_{D10}$ from Experiment 10, however, was measured looking in from the terminal block, so it includes $r_c$.

For $Z_{out} \ll |Z_{hp}|$, the frequency-dependent part of Eq. (2-9) expands to

$$
\Delta(f) \approx -8.69\,Z_{out}\,\mathrm{Re}\left\{\frac{1}{Z_{hp}(f)}\right\} + \mathrm{const} \tag{2-10}
$$

so the voltage deviation is proportional to the variation of $1/Z_{hp}$. This explains why low-impedance headphones are more sensitive to source impedance [15]: what matters is how much the admittance varies, not the peak-to-valley ratio of the impedance. Conversely, in the constant-current limit $Z_{out} \gg |Z_{hp}|$, the load voltage is proportional to $|Z_{hp}|$, and the deviation curve is the impedance curve itself.

### 2.5 Low-frequency acoustic load

The diaphragm velocity $v$ follows from the mechanical branch of Eq. (2-6): $v = Bl\,I/Z_m$ with $I = V_o/(Z_{in} + Z_{out})$. The transfer from velocity to pressure at the eardrum depends on the earcup, the head and leakage [10], and cannot be obtained from electrical measurement. This report uses only the simplest approximation: the leakage and radiation load between earcup and head is mainly resistive at low frequency and mainly an acoustic mass at higher frequency, so that

$$
p(f) \propto v(f)\left(1 + j\frac{f}{f_c}\right) \tag{2-11}
$$

where $f_c$, the corner between acoustic resistance and acoustic mass, is the only free parameter. The two limits are pure velocity drive ($f_c \to \infty$) and free-field acceleration drive ($f_c \to 0$, $p \propto j\omega v$).

### 2.6 Transient response and slew rate

The small-signal high-frequency behaviour of the amplifier is approximated by a second-order system [11]:

$$
H(s) = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2} \tag{2-12}
$$

The overshoot $M_p$ of its step response is related to the damping ratio $\zeta$ by

$$
M_p = \exp\left(-\frac{\pi\zeta}{\sqrt{1 - \zeta^2}}\right) \tag{2-13}
$$

The slope of the step response is largest at $\omega_d t = \arccos\zeta$ ($\omega_d = \omega_n\sqrt{1-\zeta^2}$). For a step of amplitude $A$ the maximum slope is

$$
\left.\frac{dv}{dt}\right|_{max} = A\,\omega_n \exp\left(-\frac{\zeta\arccos\zeta}{\sqrt{1-\zeta^2}}\right) \tag{2-14}
$$

For a linear system the maximum slope is proportional to $A$. If the measured slope levels off at large amplitude, the output stage is slew-rate limited. The highest frequency at which a sine output is not limited by slew rate $SR$ (full-power bandwidth) is

$$
f_p = \frac{SR}{2\pi V_p} \tag{2-15}
$$

### 2.7 Ground loop

When a digital source is connected to a PC by USB, the protective earths of the PC, DAC and amplifier are tied together through their power cords, and the cable shields tie them together a second time, closing a ground loop (Figure 2-2). Periodic currents on the PC side create a potential difference between the two grounds, which drives a loop current $i_{gl}$ through the conductors shared between devices and produces an interference voltage across the shared impedance $Z_c$ [19][20]:

$$
v_n(t) = Z_c\,i_{gl}(t),\qquad i_{gl}(t) = \sum_{k \ge 1} I_k \cos\left(2\pi k f_r t + \varphi_k\right) \tag{2-16}
$$

where $f_r$ is the fundamental of the interference source. Audibility in the headphone is judged by converting with the sensitivity $S$ (dB SPL/V) and comparing with the hearing threshold $T(f)$ [4]:

$$
\Delta L_k = S + 20\log_{10}\frac{V_k}{1\ \mathrm{V}} - T(k f_r) \tag{2-17}
$$

<p align="center"><img src="figures/sch_gl.png" width="720"></p>

*Figure 2-2. How the ground loop forms: the USB and XLR shields and the protective earth close a loop*

## 3 Measurement system and methods

### 3.1 Signal chain and instruments

Figure 3-1 shows the measurement system. foobar2000 on the PC outputs in WASAPI exclusive mode (digital volume 100 %, EQ, convolution and ReplayGain all off) over USB to the VRDS-701, whose XLR line output (0 dB setting; +6 dB setting for Experiment 4) feeds the XLR input of the HA-507. Test signals are self-made WAV files (44.1 kHz / 24 bit): 1 kHz sine (0, −20, −40, −60 dBFS), 1/3-octave stepped sines (31 frequencies, 12 s each, −20 dBFS), single-channel sine (for crosstalk; the other channel digitally silent), and silence. Frequency-response, square-wave and impedance measurements (Experiments 5, 6, 10 and follow-ups S1, S2) instead use the oscilloscope's built-in arbitrary waveform generator (AWG), fed through a BNC–RCA adapter into the HA-507 RCA input, or (Experiment 10) driving the headphone directly without the amplifier.

The single-ended output goes to a home-made breakout box: the left, right and ground wires from a 6.35 mm plug go to a terminal block, where both the dummy-load resistors and the oscilloscope probes are clipped. To connect a headphone, a 6.35 mm splitter is used and the headphone plugs into one of its sockets.

<p align="center"><img src="figures/sch_chain.png" width="720"></p>

*Figure 3-1. Measurement system*

**Table 3-1.** Instruments and specifications used


| Instrument | Use | Specification used | Source |
| --- | --- | --- | --- |
| RIGOL DHO924S oscilloscope | Voltage waveforms, FFT, AWG | 12 bit, 250 MHz; DC gain accuracy ±1 % of full scale (> 5 mV/div) | [14] |
| HIOKI DT4282 multimeter | Resistance, AC voltage | Resistance ±0.03 % rdg ±2 dgt; AC voltage (65 Hz–1 kHz): 60 mV range ±0.6 % rdg ±40 dgt, 600 mV / 6 V ranges ±0.3 % rdg ±25 dgt | [13] |
| Passive probes | Two channels | ×1 (one channel ×10 in S1) | — |
| Software | Instrument control and analysis | Python 3.11, pyvisa / pyvisa-py (USB, SCPI), NumPy, SciPy, pandas, Matplotlib | GitHub repository |

### 3.2 Loads and calibration

All resistors were measured on the multimeter's resistance range, with the shorted-lead reading of 0.070 Ω subtracted (Table 3-2). The loop resistance of the breakout-box leads is L 0.255 Ω, R 0.274 Ω. For the four-wire re-measurement, the path resistance plug–splitter–terminal block–resistor lead was also measured: hot side L 0.138 Ω, R 0.171 Ω; ground side 0.044 Ω.

**Table 3-2.** Measured values of the load resistors


| ID | Use | Nominal (Ω) | Measured (Ω) |
| --- | --- | --- | --- |
| R300-2 | Single-ended L dummy load; impedance calibration | 300 | 303.73 |
| R300-1 | Single-ended R dummy load | 300 | 296.97 |
| R33-1 | Output impedance (L) | 33 | 32.865 |
| R33-2 | Output impedance (R) | 33 | 32.694 |
| R1k-1 | Series resistor $R_s$ for impedance measurement | 1000 | 993.83 |

The VRDS-701 XLR output at −20 dBFS is L 197.83 mV, R 196.44 mV (0 dB setting), an L–R difference of +0.061 dB; at the +6 dB setting it is 394.34 / 391.67 mV, 5.97 dB above the 0 dB setting. The oscilloscope noise floor (×1 probe shorted, 1 mV/div, 20 MHz bandwidth limit) is CH1 62.3 µV, CH2 56.2 µV (wideband rms); the FFT median over 10–1000 Hz (5 Hz resolution, 64 averages) is about 1.1 µV.

### 3.3 Acquisition and signal processing

The oscilloscope is controlled over USB with pyvisa (`meas/scope.py`). Each frame reads the screen waveform or raw memory (1000 points or 10 kpts) and fits a least-squares sine at the known frequency $f_0$ to obtain amplitude $A$ and phase $\varphi$:

$$
v(t) \approx A\cos(2\pi f_0 t + \varphi) + c \tag{3-1}
$$

The rms value is $V = A/\sqrt{2}$. Compared with the oscilloscope's own Vrms measurement, the sine fit keeps only the component at the signal frequency and is not affected by wideband noise, which is a clear advantage for readings of about 1 mV. Voltage ratios are expressed in dB:

$$
G = 20\log_{10}\frac{V_2}{V_1} \tag{3-2}
$$

Total harmonic distortion is computed from harmonics 2–9 (noise excluded, unlike THD+N in AES17 [1]):

$$
\mathrm{THD} = \frac{\sqrt{\sum_{k=2}^{9} A_k^2}}{A_1} \tag{3-3}
$$

Noise spectra use 10 kpt frames at 50 kSa/s ($\Delta f$ = 5 Hz), a Hann window and 64 averages. Spectral lines are normalised to the amplitude of a single tone, so tone readings are correct; for wideband integrals of flat noise the result must also be divided by the equivalent noise bandwidth of the Hann window (1.5 bins), otherwise the noise power is overestimated by 1.76 dB. (The quick-look values written by the acquisition scripts do not include this correction; all integrals in this report do.) A tone is read at its own frequency bin, not as the maximum of neighbouring bins. Power and sound pressure level follow from the voltage:

$$
P = \frac{V^2}{R_L},\qquad L_p = S + 20\log_{10}\frac{V}{1\ \mathrm{V}} \tag{3-4}
$$

### 3.4 Impedance measurement (voltage divider)

Headphone impedance is measured with a two-channel voltage divider (Figure 3-2). The AWG outputs a 2.8 Vpp sine through a series resistor $R_s$ into the headphone; CH1 measures the voltage $V_1$ before $R_s$ and CH2 the voltage $V_2$ across the headphone, swept logarithmically over 20 Hz–40 kHz in 800 points. Fitting Eq. (3-1) to each channel gives the complex ratio $H = V_2/V_1$. The sweep script reads CH1 and CH2 one after the other while the oscilloscope is running, so the two waveforms come from two separate triggers and the phase difference contains trigger jitter; this is included in the phase standard deviation from the calibration below. The headphone impedance is

$$
Z = R_s\,\frac{H}{1 - H} \tag{3-5}
$$

During acquisition the script used a first reading of the series resistor, 1003.73 Ω; in this report every impedance is recomputed from the raw voltages and phases with the re-measured 993.83 Ω. Calibrating with a 303.73 Ω non-inductive resistor in place of the headphone gives a median of 303.69 Ω (−0.01 %), a standard deviation of 0.25 Ω and a phase standard deviation of 0.57°. For the MDR-MV1 only about 26 mV appears across the headphone, so CH2 was set to 0.05 V/div; at 1 kHz the readings at 0.05 V/div and 0.2 V/div differ by 0.25 % in impedance.

<p align="center"><img src="figures/sch_div.png" width="720"></p>

*Figure 3-2. Voltage-divider circuit for impedance measurement*

### 3.5 Output impedance (four-wire method)

Output impedance was first measured with a two-wire 33 Ω method (Experiment 3): with the volume fixed, measure the open-circuit voltage $V_{open}$ and the voltage $V_L$ with 33 Ω connected, obtain $Z_{out}$ from Eq. (2-1), and subtract the breakout-box lead resistance. The re-measurement used a four-wire method (Figure 3-3): the loaded voltage is read with the probe tips pressed directly on the resistor leads, and afterwards the plug is pulled and, with everything else left in place, the path resistance of this particular setup is measured with the multimeter. Then

$$
Z_{out} = R_L\left(\frac{V_{open}}{V_L} - 1\right) - r_{hot} - r_g \tag{3-6}
$$

$V_{open}$ and $V_L$ are read on the same range, so the multimeter's proportional error cancels in $V_{open}/V_L$ and mainly the digit term remains. A 33 Ω load is used instead of 300 Ω so that $V_L$ is about 10 % below $V_{open}$; with 300 Ω it would be only 1 % below, and the same reading error would affect $Z_{out}$ about 8 times more.

<p align="center"><img src="figures/sch_4w.png" width="720"></p>

*Figure 3-3. Four-wire measurement of output impedance*

### 3.6 Wiring of the other experiments

Real-load comparison (Experiment 7): gain Low; a 1 kHz 0 dBFS sine sets the output across 300 Ω to 1.004 V, after which the volume is not touched. The 1/3-octave stepped file is played with a 300 Ω dummy load, the HD 800 S and the MDR-MV1 (headphones lying on the desk, not worn) as loads in turn, and the voltage at the same test point is logged frame by frame. Crosstalk (follow-up S3): a single-channel WAV drives one channel while the other input is digitally silent; CH1 and CH2 measure the L and R outputs, 32 frames per frequency, each fitted as a complex amplitude at the known frequency and the magnitudes averaged. Investigation of the 160 Hz interference (follow-up S4): with no playback, the connections are changed step by step in the order "unplug USB, change monitor refresh rate, switch off the VRDS-701, move the oscilloscope away, unplug XLR", recording a 64-average spectrum at each step.

### 3.7 Uncertainty evaluation

Following the GUM [3], for an indirectly measured quantity $y = f(x_1,\dots,x_n)$ with uncorrelated inputs, the combined standard uncertainty is

$$
u_c(y) = \sqrt{\sum_{i=1}^{n}\left(\frac{\partial f}{\partial x_i}\right)^2 u^2(x_i)} \tag{3-7}
$$

Instrument specifications give error limits $a$, converted with a rectangular distribution to $u = a/\sqrt{3}$; the expanded uncertainty uses $k = 2$. Scatter of repeated measurements is evaluated as Type A. For Eq. (3-6) the sensitivity coefficients of the two voltage readings are

$$
\frac{\partial Z_{out}}{\partial V_{open}} = \frac{R_L}{V_L},\qquad \frac{\partial Z_{out}}{\partial V_L} = -\frac{R_L V_{open}}{V_L^2} \tag{3-8}
$$

On the 60 mV range with $V_L \approx$ 16.6 mV these are 1.98 Ω/mV and −2.19 Ω/mV; ±40 dgt (±0.040 mV) with a rectangular distribution gives $u$ = 0.023 mV and hence a voltage term of 0.068 Ω. The resistance range has an error limit of about ±0.02 Ω on the 600 Ω range (±0.03 % rdg ±2 dgt); $r_{hot}$ and $r_g$ were each measured once, with the same lead resistance subtracted from both, giving a combined path term of 0.028 Ω. The $R_L$ term is 0.002 Ω. Together $u_c$ = 0.074 Ω (Low gain). The budget for each condition is in Table 4-2 and Section 5.1. Uncertainties of fitted parameters are estimated by bootstrap [28]: the residuals of the impedance fits are strongly correlated in frequency, so a block bootstrap is used (block length 40 points, 200 resamples); for Experiment 7 the per-frame readings are resampled while the headphone impedance is randomly perturbed according to the calibration (300 resamples).

### 3.8 Safety rules

The following rules were kept throughout: headphones are never worn during a test; the oscilloscope ground clip goes only to the single-ended sleeve (signal ground) and never onto a balanced output; the single-ended and balanced ports are never loaded at the same time; the volume is turned to minimum before any rewiring; after power-up the DC offset is measured first and everything stops if it exceeds 20 mV; the AWG output is never connected to the amplifier output (in Experiment 10 the splitter is unplugged from the HA-507); the voltage across the 33 Ω resistor never exceeds 1 Vrms (about 30 mW).

### 3.9 Software

All acquisition and analysis is done with Python scripts, and raw data are saved frame by frame as CSV. The analysis is re-run from the raw data by `ana/run_all.py`; every number and data figure in Chapters 4 and 5 comes from its output (Table 3-3). All source code is in the accompanying repository, <https://github.com/zhassakd/ha507-hd800s-measurement>.

**Table 3-3.** Scripts


| Script | Function | Experiments |
| --- | --- | --- |
| meas/scope.py | Oscilloscope driver: connect, screenshot, read waveform, sine fit, AWG setup, divider sweep | All |
| experiment/make_wav.py, make_wav_s3.py | Generate test WAV files | 2–9, S3 |
| meas/monitor_clip.py, sweep_record.py | Clipping monitor and per-frame THD | 4 |
| meas/bode_d5.py, bode_s2b.py | Frequency-response sweep | 5, S2 |
| meas/square_d6.py, square_s1.py | Square-wave rise time, overshoot, slope | 6, S1 |
| meas/d7_steps.py | Per-frame dominant frequency and amplitude | 7 |
| meas/noise_floor.py, noise_d8.py, noise_s4.py | Noise spectra (64 averages) | 0, 8, S4 |
| meas/d9_sweep3.py | Two-channel same-frame balance sweep | 9 |
| meas/d10_sweep.py | Impedance sweep | 10 |
| meas/xtalk_s3.py | Crosstalk | S3 |
| ana/run_all.py | Re-runs the whole analysis; writes results.json and every data figure of Chapters 4 and 5 | Ch. 4, 5 |
| ana/common.py | Constants (measured component values), impedance recomputation, sine fit | — |
| ana/a_z.py | Four impedance models, effective sample size, block bootstrap | 4.6, 5.2 |
| ana/a_zo.py | Uncertainty budget of the output impedance | 4.2, 5.1 |
| ana/a_xt.py | Crosstalk and shared return impedance (measured loads) | 4.9 |
| ana/a_d7.py | Full-band inverse fit of Experiment 7, series-resistance test | 5.3 |
| ana/a_d4.py | THD recomputed from per-frame waveforms | 4.3 |
| ana/a_sq.py | Square-wave slope, clipped-sample detection, second-order fit | 4.5 |
| ana/a_noise.py | Noise spectra (ENBW correction), audibility | 4.10 |
| ana/a_misc.py | Frequency-response correction, balance regression, public acoustic data | 4.4, 4.8, 4.11, 5.4 |

## 4 Results

### 4.1 DC offset and gain

With the single-ended port loaded by 300 Ω, gain Mid and a silent file playing, the DC voltage from output to ground was: L 0.453 mV (volume minimum) / 0.437 mV (usual position), R 0.814 / 0.803 mV, all far below the 20 mV limit. The largest, 0.814 mV, would dissipate about 2 nW in the HD 800 S, which is negligible.

With the volume knob fixed and a −40 dBFS sine playing, the XLR input and the output across 300 Ω were measured to get the gain of each setting (Table 4-1).

**Table 4-1.** Gain at a fixed knob position (dB)


| Channel / setting | Run 1 | Run 2 | Difference |
| --- | --- | --- | --- |
| L Low | 2.00 | 2.25 | 0.25 |
| L Mid | 8.01 | 8.23 | 0.23 |
| L High | 14.23 | 14.23 | 0.00 |
| R Low | 2.23 | 2.23 | 0.00 |
| R Mid | 7.98 | 8.21 | 0.23 |
| R High | 14.20 | 14.20 | 0.00 |

The settings are about 6.0 dB apart. The multimeter's ±40 dgt corresponds to only ±0.018 dB on a 20 mV reading, an order of magnitude below the 0.23–0.25 dB difference between runs, whose origin was not found; the gain uncertainty is taken as ±0.25 dB. With the knob at maximum the gain is L Low 8.73, Mid 14.74, High 14.74 dB and R Low 8.71, Mid 14.70 dB; in the four-wire re-measurement at full volume, R Mid and High differ by less than 0.001 dB (Table 4-2). Near full volume, then, the extra 6 dB of the High setting disappears, while at 1/2 and 3/4 of the knob travel the three settings are spaced normally.

Open question 1: the HA-507 has a ceiling on total gain shared by the gain switch and the volume control, and the extra 6 dB of High is capped only in a range close to full volume. Where the cap starts is hard to locate by turning the knob by hand and needs a volume readout or digital control.

### 4.2 Output impedance

The two-wire 33 Ω method (Experiment 3, Mid, −40 dBFS) gave L 3.31 ± 0.24 Ω and R 3.32 ± 0.24 Ω. The four-wire method was repeated for all three gain settings with the knob at 1/2, and again for the R channel at full volume (Table 4-2).

**Table 4-2.** Four-wire readings and output impedance (measured path resistance subtracted; $u_c$ at k = 1)


| Condition | $V_{open}$ | $V_L$ | $Z_{out}$ (Ω) | Voltage term (Ω) | $u_c$ (Ω) |
| --- | --- | --- | --- | --- | --- |
| L Low, knob 1/2 | 18.410 mV | 16.596 mV | 3.410 | 0.068 | 0.074 |
| L Mid, knob 1/2 | 37.006 mV | 33.365 mV | 3.404 | 0.034 | 0.044 |
| L High, knob 1/2 | 74.03 mV | 66.747 mV | 3.404 | 0.106 | 0.110 |
| R Low, knob 1/2 | 18.263 mV | 16.442 mV | 3.406 | 0.069 | 0.074 |
| R Mid, knob 1/2 | 36.678 mV | 33.038 mV | 3.387 | 0.034 | 0.044 |
| R High, knob 1/2 | 73.35 mV | 66.03 mV | 3.409 | 0.107 | 0.111 |
| R Low, full volume | 545.18 mV | 491.10 mV | 3.385 | 0.014 | 0.032 |
| R Mid, full volume | 1.0852 V | 0.9770 V | 3.406 | 0.072 | 0.078 |
| R High, full volume | 1.0853 V | 0.9770 V | 3.409 | 0.072 | 0.078 |

The path term is 0.028 Ω in every row and the $R_L$ term 0.002 Ω. The L High value $V_L$ = 66.747 mV has one decimal too many: the reading exceeds the 60 mV range and should have been taken on the 600 mV range (resolution 0.01 mV), so the original record is probably a typo. If the last digit is 66.75 mV, $Z_{out}$ changes by only 0.002 Ω and the conclusion is unaffected. If the two readings really were taken on different ranges, the % rdg term does not cancel, the uncertainty of that row grows to about 0.4 Ω, and its weight in the weighted mean becomes correspondingly small.

The nine results have a standard deviation of only 0.009 Ω and do not depend on gain setting, volume position or channel. Section 5.1 combines the methods and gives $Z_{out}$ = 3.39 ± 0.06 Ω (k = 2). Compared with the minimum impedance of the HD 800 S (about 344 Ω), the HA-507 single-ended port is close to an ideal voltage source.

### 4.3 Maximum output

Gain High, 300 Ω load, VRDS-701 on the +6 dB setting (3.94 V on XLR at 0 dBFS), 1 kHz 0 dBFS sine. The volume was raised step by step, held for 2–3 s each time and returned to minimum. A monitor script computed THD and crest factor frame by frame (Figure 4-1).

<p align="center"><img src="figures/g_thd.png" width="720"></p>

*Figure 4-1. THD of the single-ended port against output voltage (recomputed from per-frame waveforms; High, +6 dB input, 300 Ω)*

Re-fitting harmonics 2–9 to the stored per-frame waveforms (1000 points at 10 µs), THD is 0.13 % at 12.15 V (L) and 12.05 V (R), rising to 1.16 % at 12.45 V (L) and 1.82 % at 12.60 V (R); at 14.8 V, L reaches 21 % and the crest factor drops from the sine value of 1.44 to 1.23. By log interpolation, THD reaches 1 % at L 12.43 V and R 12.54 V (R is only 0.26 % at 12.40 V). The last step before clipping, 12.2 ± 0.2 V, is taken as the maximum undistorted output: 0.49 W, or 123.7 dB SPL at the rated sensitivity. Clipping is gradual and the peak is held at about ±18 V (Figure 4-2). That figure shows a sawtooth ripple on the rising edge and the flat top. The waveform captured at the clipping trigger was sampled at only 100 kSa/s, and its spectrum has a pair of components at 47 kHz and 49 kHz: the 47th and 49th harmonics of the odd-symmetric clipped wave fall there, and higher odd harmonics such as the 51st and 53rd fold below the Nyquist frequency onto the same places. The ripple is therefore aliasing of the screen sampling, not amplifier oscillation. With the VRDS-701 on its 0 dB setting, High at full volume reaches only 10.86 V and cannot reach clipping.

<p align="center"><img src="figures/g_clipwave.png" width="720"></p>

*Figure 4-2. Output waveform at the moment of clipping and its fundamental fit (L)*

The HD 800 S needs only 2.51 V (21 mW) for 110 dB SPL and 7.94 V for 120 dB; with 12.2 V available, the headroom is +13.7 dB and +3.7 dB. With the third-party sensitivity (about 105.5 dB SPL/V) each margin grows by another 3.5 dB or so. The author's usual volume position gives 366.7 mV (about 93 dB SPL), 30 dB below clipping.

### 4.4 Frequency response

The AWG output a 1 Vpp sine into the HA-507 RCA input; gain High, full volume, 300 Ω load, 121 log-spaced points over 20 Hz–20 kHz, each fitted three times and averaged (Experiment 5). Relative to 1 kHz: −0.005 to +0.013 dB over 20 Hz–5 kHz, +0.052 dB at 10 kHz, +0.089 dB at 20 kHz, with the L and R curves on top of each other.

The high-frequency rise comes from the source. In follow-up S2 the RCA lead was unplugged from the HA-507 and the AWG itself measured at the same 121 points: +0.046 dB at 10 kHz, +0.086 dB at 20 kHz. In dB, the response of the HA-507 itself is

$$
H_{amp}(f) = H_{meas}(f) - H_{src}(f) \tag{4-1}
$$

After subtraction the 121-point residuals are −0.009 to +0.013 dB for L and −0.008 to +0.012 dB for R (standard deviation 0.005 / 0.004 dB), with a regression slope against $\log_{10} f$ of no more than 0.002 dB/decade (Figure 4-3), comparable to the 12-bit quantisation step on that range (about 0.005 dB). With the same AWG driving the two channels in turn, L is 0.032 dB above R (range over 121 points 0.027–0.036 dB). The voltage frequency response of the HA-507 over 20 Hz–20 kHz is therefore within ±0.01 dB. The subtraction assumes that the AWG has the same response shape into the HA-507 input impedance as into the oscilloscope's 1 MΩ; a stricter method would measure the amplifier input and output simultaneously.

<p align="center"><img src="figures/g_fr.png" width="720"></p>

*Figure 4-3. Response of the AWG itself, the measured response of Experiment 5, and the difference*

### 4.5 Square-wave response and slew rate

Experiment 6 drove the amplifier with a 1 Vpp square wave (1 kHz and 10 kHz): output 5.5 Vpp, rise time 0.26–0.28 µs, overshoot about 26 %, ringing period about 0.72 µs. The AWG square wave itself has a rise time of 44–50 ns and 1–4 % overshoot. Follow-up S1 repeated this with a ×10 probe at four input amplitudes, and with a ×1 probe at 0.2 Vpp for comparison (Table 4-3).

**Table 4-3.** Square-wave response (R, 1 kHz, 2 µs/div, 20 ns sample interval)


| Probe | Input (Vpp) | Output (Vpp) | Rise time (µs) | Overshoot read | Equal samples at peak | Max slope, 40 ns window (V/µs) | Max slope, 120 ns window (V/µs) | Linear prediction (V/µs) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ×10 | 0.2 | 1.135 | 0.12 | 25.7 % | 10 | 8.7 | 8.2 | 7.7 |
| ×10 | 0.5 | 2.826 | 0.16 | 26.2 % | 12 | 18.9 | 18.1 | 19.1 |
| ×10 | 1.0 | 5.778 | 0.28 | 23.7 % | 4 | 21.2 | 19.9 | 39.1 |
| ×10 | 2.0 | 11.515 | 0.54 | 12.3 % | 1 | 21.4 | 20.0 | 77.9 |
| ×1 | 0.2 | 1.106 | 0.12 | 29.0 % | 8 | 8.6 | 8.1 | 7.5 |

The maximum slope comes from 3-point (40 ns) and 7-point (120 ns) sliding linear regressions without pre-smoothing; the two windows differ by less than 10 %, so the conclusion does not depend on the window. At 0.2 and 0.5 Vpp, 8–12 adjacent samples at the peak have exactly the same value: the peak went off the top of the oscilloscope screen and was flattened. The 0.2 Vpp waveform of Experiment 6 is the same (7 samples). The overshoot read at these two amplitudes is therefore only a lower bound. Using only unclipped samples, the step response of Eq. (2-12) (plus a time delay) was fitted by least squares (Table 4-4).

**Table 4-4.** Second-order fit excluding clipped samples (0.2 Vpp input)


| Data | $\zeta$ | $f_n$ (MHz) | Implied overshoot $M_p$ | Residual rms (normalised) |
| --- | --- | --- | --- | --- |
| S1, ×10 probe | 0.298 | 1.60 | 37.5 % | 0.012 |
| S1, ×1 probe | 0.298 | 1.60 | 37.5 % | 0.013 |
| Experiment 6, ×1 probe | 0.292 | 1.59 | 38.3 % | 0.014 |

All three data sets give $\zeta \approx 0.30$ and $f_n \approx 1.60$ MHz, so the true small-signal overshoot is about 38 %. The ×1 and ×10 waveforms almost coincide: the probe capacitance of about 100 pF has no measurable effect on the transient (Figure 4-4). If this closed-loop response is viewed as a unity-feedback second-order system, the phase margin is about 33°; the resonant peak of about +4.8 dB sits near 1.45 MHz and by Eq. (2-12) contributes only +0.001 dB at 20 kHz.

<p align="center"><img src="figures/g_sq.png" width="720"></p>

*Figure 4-4. Rising edges (each normalised, aligned at the 50 % crossing) and the second-order model; the flat tops at 0.2 and 0.5 Vpp are screen clipping*

Extrapolating with Eq. (2-14) from the 0.2 Vpp fit, the linear predictions of the slope for the four inputs are 7.7, 19.1, 39.1 and 77.9 V/µs. The first two agree with the measurement; the last two are held at 20–21 V/µs, so $SR \approx$ 20 V/µs.

Two further points. The 20 MHz bandwidth limit of the oscilloscope was on; with a single-pole approximation its own rise time is about 17.5 ns, and removing it changes the 0.2 Vpp rise time from 0.120 µs to 0.119 µs and attenuates the 1.6 MHz resonance by only 0.03 dB, which is negligible. The output amplitude with the ×10 probe is about 2.7 % higher than with the ×1 probe under the same conditions (1.135 vs 1.106 Vpp) and about 5 % higher than the ×1 result of Experiment 6: this is the error of the ×10 probe's division ratio plus a difference in AWG amplitude between the two days. The gain in the table computed from the ×10 probe (about 5.7×) is therefore high; Experiment 5, with a ×1 probe and the same AWG input, gave 5.50× (14.8 dB), which matches 14.74 dB from the XLR input at full volume. The shape of the normalised waveforms and the slope ratios are unaffected. By Eq. (2-15), at the maximum output of 12.2 Vrms ($V_p$ = 17.3 V) the full-power bandwidth is about 190 kHz; 12.2 Vrms at 20 kHz needs a slope of only 2.2 V/µs, about 1/9 of the slew rate.

### 4.6 Headphone impedance

The impedance curves of the HD 800 S and MDR-MV1 are in Figure 4-5, characteristic values in Table 4-5.

<p align="center"><img src="figures/g_z.png" width="720"></p>

*Figure 4-5. Input impedance and phase of the HD 800 S and MDR-MV1 (recomputed from raw voltages with R_s = 993.83 Ω)*

**Table 4-5.** Characteristic impedance values (L / R)


| Item | HD 800 S | MDR-MV1 |
| --- | --- | --- |
| Impedance peak | 828 Ω @ 115 Hz / 803 Ω @ 127 Hz | 39.6 Ω @ 59.7 Hz / 41.1 Ω @ 62.6 Hz |
| Minimum | 344 Ω @ 2261 Hz / 345 Ω @ 1942 Hz | 25.7 Ω @ 9.8 kHz / 26.2 Ω @ 9.1 kHz |
| 1 kHz | 363 Ω ∠−10.9° / 362 Ω ∠−11.6° | 27.5 Ω ∠−3.4° / 28.3 Ω ∠−3.7° |
| 20 kHz | 450 Ω ∠+20.3° / 451 Ω ∠+19.4° | 26.7 Ω ∠+12.8° / 27.3 Ω ∠+12.1° |
| DC resistance (at plug) | about 315 Ω | 24.31 Ω / 24.91 Ω |
| Median L/R difference of $\lvert Z\rvert{}$ | 0.36 % | 2.8 % |

The HD 800 S has a peak-to-minimum ratio of 2.4 and a broad impedance peak, with a small bump of about +5 Ω near 4–5 kHz in both channels. The MDR-MV1 has a ratio of 1.5 and is almost flat above 1 kHz. Its measured value at 1 kHz is 15–18 % above the nominal 24 Ω. The DC resistance at the plug matches the nominal value, and the excess at 1 kHz splits into two parts: about 2 Ω from the broad tail of the resonance (still 28.8 Ω at 500 Hz), and 0–1 Ω of contact resistance between splitter and plug, which changes with every insertion.

Fitting magnitude and phase of the HD 800 S simultaneously with the LR2 model (Eq. (2-6), $M_{ms}$ fixed at 0.3 g) gives Table 4-6.

**Table 4-6.** LR2 identification of the HD 800 S (± is the block-bootstrap standard deviation)


| Parameter | L | R |
| --- | --- | --- |
| $R_e$ (Ω) | 339.8 ± 1.1 | 340.7 ± 1.2 |
| $L_e$ (mH) | 1.64 ± 0.03 | 1.62 ± 0.03 |
| $R_2$ (Ω) | 363 ± 19 | 342 ± 20 |
| $f_s$ (Hz) | 122.6 ± 0.6 | 127.0 ± 0.7 |
| $Q_{ms}$ | 0.721 ± 0.008 | 0.742 ± 0.010 |
| $Q_{es}$ | 0.496 ± 0.006 | 0.540 ± 0.007 |
| $Q_{ts}$ | 0.29 | 0.31 |
| $Bl$ (T·m, $M_{ms}$ = 0.3 g) | 12.6 | 12.3 |
| Fit error ($\lvert Z\rvert{}$) | −2.7 % to +2.1 % | −2.8 % to +2.5 % |

The peak height $R_e(1 + Q_{ms}/Q_{es})$ computed from the parameters is 834 / 809 Ω, within 1 % of the measured peaks of 828 / 803 Ω. $Q_{ms} \approx 0.7$ means very strong mechanical–acoustic damping. The fitted $R_e$ is about 25 Ω above the DC resistance; fixing $R_e$ at 315 Ω widens the error to −7.9 % to +2.9 %, so the parameters in the table should be read as equivalent values under the LR2 model. The residuals are strongly correlated in frequency (lag-1 autocorrelation about 0.7), so the standard deviations come from a block bootstrap (block length 40 points); resampling individual points would underestimate them about fivefold. Even so, the scatter of the parameters is mainly due to the model being incomplete; Section 5.2 compares three other models.

### 4.7 Voltage into real loads

Experiment 7 compares, at the same volume setting, the voltage across a 300 Ω dummy load and across the two headphones. From the per-frame log, frames with the correct dominant frequency are taken for each 1/3-octave step, 10 % trimmed at each end, and the median used, giving 17 valid frequencies from 20 Hz to 1.25 kHz (the 31.5 Hz and 63 Hz steps failed frequency identification and were dropped; above 1.6 kHz the time base was too slow for identification). Figure 4-6 shows the voltage of each headphone relative to 300 Ω.

<p align="center"><img src="figures/g_d7.png" width="720"></p>

*Figure 4-6. Voltage of the two headphones relative to 300 Ω at the same volume setting (measured and Eq. (2-9))*

The voltage on the HD 800 S is +0.008 to +0.055 dB above 300 Ω, largest near its impedance peak; on the MDR-MV1 it is −0.51 to −0.70 dB below, also largest near its impedance peak. Both frequency dependences have the shape of Eq. (2-9), but with $Z_{out}$ = 3.39 Ω the prediction is on average 0.011 dB high for the HD 800 S and 0.19 dB low for the MDR-MV1. Section 5.3 analyses this discrepancy with a full-band inverse fit and a sensitivity study.

By Eq. (2-10) the size of the deviation is set by the variation of $1/Z_{hp}$. For the HD 800 S, $1/|Z|$ varies between 1.2 and 2.9 mS; for the MDR-MV1 between 25 and 39 mS, about 8 times more. With $Z_{out}$ = 3.39 Ω the voltage variation over 20 Hz–20 kHz is 0.050 dB for the HD 800 S and 0.37 dB for the MDR-MV1; with an amplifier of 47 Ω output impedance it would be 0.63 dB and 2.3 dB (Table 4-7). These are voltages at the headphone terminals, not sound pressures.

**Table 4-7.** Voltage response variation caused by output impedance (20 Hz–20 kHz, relative to 1 kHz)


| $Z_{out}$ | HD 800 S variation | HD 800 S level loss at 1 kHz | MDR-MV1 variation | MDR-MV1 level loss at 1 kHz |
| --- | --- | --- | --- | --- |
| 3.39 Ω (this unit) | 0.050 dB | −0.08 dB | 0.37 dB | −1.01 dB |
| 10 Ω (hypothetical) | 0.15 dB | −0.23 dB | 0.91 dB | −2.7 dB |
| 47 Ω (hypothetical) | 0.63 dB | −1.0 dB | 2.3 dB | −8.7 dB |
| 120 Ω (hypothetical) | 1.4 dB | −2.5 dB | 3.0 dB | −14.6 dB |

### 4.8 Channel balance

XLR input, gain Mid, 300 Ω on each side, 1 kHz 0 dBFS sine, with CH1 and CH2 fitted on the same frame (Experiment 9). At the four set volume positions $20\log_{10}(V_L/V_R)$ is +0.050 dB (−60 dB), +0.044 dB (−40 dB), +0.063 dB (−20 dB) and +0.066 dB (usual position). The continuous sweep is shown in Figure 4-7; all frames on the 2 V/div range (1.2–2.2 V) sit about 0.03 dB higher, at +0.09 to +0.106 dB. About +0.061 dB of the L–R difference at the output comes from the VRDS-701 itself (Section 3.2); the contribution of the HA-507 is separated in Section 5.4.

<p align="center"><img src="figures/g_bal.png" width="720"></p>

*Figure 4-7. Channel balance over the whole volume range (same frame on both channels, frames with L and R > 5 mV; coloured by oscilloscope vertical range, horizontal lines are range means)*

### 4.9 Crosstalk

The results of follow-up S3 are in Table 4-8. The loads are the measured dummy loads: L 303.73 Ω, R 296.97 Ω, and L 32.865 Ω in the 33 Ω set; drive currents use the measured values. The victim-side reading $V_x$ is the sleeve voltage divided by the victim's hot-side impedance and load, so $|Z_g|$ is recovered by multiplying by $(R_x + Z_{hot})/R_x$ (about 1.01). Every crosstalk reading is more than 30 dB above the noise floor (14.5–20.2 µV on R with a silent file). Before the main measurement, two preliminary runs at lower drive (0.15–0.91 V) gave −62.45 to −62.37 dB (100 Hz), −62.35 to −62.30 dB (1 kHz) and −57.19 to −57.17 dB (10 kHz) at 300 Ω, within 0.1 dB of Table 4-8, which shows that the crosstalk is linear in level and is not noise or a nonlinear product.

**Table 4-8.** Crosstalk and the shared return impedance derived from it (measured load values)


| Load L / R | Driven | Frequency | $V_{drv}$ (V) | $V_x$ (mV) | Crosstalk (dB) | $I_{drv}$ (mA) | $\lvert Z_g\rvert{}$ (Ω) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 300 / 300 Ω | L | 100 Hz | 1.0858 | 0.823 | −62.4 | 3.57 | 0.233 |
| 300 / 300 Ω | L | 1 kHz | 1.0868 | 0.835 | −62.3 | 3.58 | 0.236 |
| 300 / 300 Ω | L | 10 kHz | 1.0813 | 1.500 | −57.2 | 3.56 | 0.426 |
| 300 / 300 Ω | R | 100 Hz | 1.0766 | 0.828 | −62.3 | 3.63 | 0.231 |
| 300 / 300 Ω | R | 1 kHz | 1.0776 | 0.854 | −62.0 | 3.63 | 0.238 |
| 300 / 300 Ω | R | 10 kHz | 1.0711 | 1.565 | −56.7 | 3.61 | 0.438 |
| 33 / 300 Ω | L | 100 Hz | 1.0152 | 6.696 | −43.6 | 30.9 | 0.219 |
| 33 / 300 Ω | L | 1 kHz | 1.0160 | 6.838 | −43.4 | 30.9 | 0.224 |
| 33 / 300 Ω | L | 10 kHz | 1.0081 | 12.256 | −38.3 | 30.7 | 0.404 |

Changing L from 300 Ω to 33 Ω raises the drive current 8.6-fold (+18.7 dB), and the crosstalk at the three frequencies rises by 18.8, 18.8 and 18.9 dB; the $|Z_g|$ values from the two loads differ by less than 6 %. At 300 Ω the L→R and R→L results differ by less than 3 % (with nominal 300 Ω this difference would be exaggerated, because the two dummy loads are +1.2 % and −1.0 % off nominal). This is exactly what Eq. (2-4) predicts and rules out capacitive coupling. A least-squares fit of Eq. (2-5) to the 9 points gives $R_g$ = 0.229 Ω and $L_g$ = 5.7 µH with a residual rms of 0.010 Ω. Of $R_g$, only 0.044 Ω is the external path from plug sleeve to terminal block; the remaining 0.18 Ω or so is inside the HA-507. By Eq. (2-2), about 3.2 Ω of the 3.39 Ω output impedance is on the hot side.

If the 5.7 µH were entirely wiring, it would take several metres of wire, which is implausible; more likely the closed-loop output impedance of the ground-side amplifier rises as its loop gain falls [12].

Open question 2: the inductive part of $Z_g$ comes from the rise of the ground-side amplifier's closed-loop output impedance with frequency. Test: measure crosstalk at many frequencies over 20 Hz–20 kHz and check whether $|Z_g|$ grows linearly with $f$ at high frequency; the balanced port, which has no shared return path, serves as a control.

From Eqs. (2-4), (2-5) and the measured impedances, the crosstalk in actual use can be estimated (Figure 4-8): HD 800 S −71 dB (100 Hz), −64 dB (1 kHz), −59 dB (10 kHz); MDR-MV1 −43, −42, −36 dB.

<p align="center"><img src="figures/g_xt.png" width="720"></p>

*Figure 4-8. Measured crosstalk (points), the shared-return-impedance model (dashed) and estimates for the two headphones (solid)*

### 4.10 Noise and grounding

Experiment 8 measured output noise with the RCA input shorted, gain Low and the usual volume, in three states: A with the original power cord, B with a different power cord, and A + XLR, which is state A with the VRDS-701 XLR cable connected (Table 4-9). The oscilloscope overloaded at 1 mV/div, so 5 mV/div was used.

**Table 4-9.** Output noise (L, µV; integrals ENBW-corrected)


| State | 50 Hz | 100 Hz | 150 Hz | 160 Hz | 10–1000 Hz integral | Wideband (20 MHz) |
| --- | --- | --- | --- | --- | --- | --- |
| A | 32.5 | 33.4 | 31.7 | 28.5 | 390 | 1646 |
| B | 29.4 | 24.6 | 30.9 | 27.4 | 337 | 1476 |
| A + XLR | 40.9 | 36.0 | 43.3 | 70.7 | 435 | 1565 |

Between A and B the 50 / 100 / 150 Hz components differ by 3.1 / 8.8 / 0.8 µV and the wideband value by 170 µV, the same size as the difference between repeated measurements of one state (165 µV): no change due to the power cord was detected within the resolution of the measurement. The wideband value is dominated by MHz-range pickup (with the 20 MHz bandwidth limit off it rises from 1.64 mV to 3.01 mV, while the multimeter's AC range reads 0), so Table 4-9 is useful only for comparing states and is not an absolute noise figure for the HA-507; the rated SNR of 110 dB [17] is far below the measurement floor of this system. This also explains the flat noise floor of the spectrum: with the probe shorted each bin holds only 1.1 µV, but with the HA-507 connected it rises to 17–23 µV. The sample rate is only 50 kSa/s while the analog bandwidth is 20 MHz, so about 1.6 mV of MHz-range pickup folds into 0–25 kHz. Spread evenly over 5000 bins of 5 Hz, that is about 1600/√5000 ≈ 23 µV per bin with a rectangular window; the spectra here are normalised to tone amplitude with a Hann window, so wideband noise per bin is a further √1.5 higher, about 28 µV. That is the same order as the measured 17–23 µV (the real pickup is not perfectly uniform) and is enough to explain the raised floor.

With the XLR connected, a harmonic series on a 160 Hz fundamental (160–800 Hz) appears in the spectrum, up to 70.7 µV. The Tokyo mains is 50 Hz, so these are not mains harmonics. Follow-up S4 changed the connections step by step (Table 4-10, Figure 4-9). Conditions: XLR input, gain Low, usual volume, no playback, 300 Ω dummy load on each side, CH2 (×1 probe) on the R output, AC coupling, 1 mV/div, 20 MHz bandwidth limit.

**Table 4-10.** Spectral line amplitudes at each step of the 160 Hz investigation (R, µV; in order of execution; integrals ENBW-corrected)


| Step | 50 Hz | 150 Hz | 160 Hz | 320 Hz | 480 Hz | 640 Hz | 800 Hz | 10–1000 Hz integral |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Baseline | 37.1 | 28.5 | 71.4 | 56.7 | 53.1 | 50.7 | 43.4 | 315 |
| 2 USB unplugged | 23.7 | 21.9 | 21.5 | 18.7 | 19.6 | 20.4 | 22.3 | 233 |
| 3 Refresh 60 Hz | 29.6 | 25.9 | 21.6 | 19.4 | 23.0 | 19.2 | 22.6 | 269 |
| 4 VRDS-701 off | 42.8 | 28.4 | 78.3 | 62.6 | 57.9 | 52.8 | 46.4 | 312 |
| 5 Scope moved 2 m | 34.4 | 31.3 | 73.2 | 59.6 | 52.9 | 52.2 | 45.9 | 277 |
| 6 XLR unplugged | 19.1 | 17.4 | 16.7 | 18.3 | 18.4 | 16.6 | 20.6 | 216 |

The steps were: 1 XLR and USB connected, monitor at 160 Hz; 2 VRDS-701 USB unplugged; 3 USB reconnected, monitor set to 60 Hz; 4 monitor back to 160 Hz, VRDS-701 switched off (USB and XLR still connected); 5 as 4, oscilloscope moved 2 m away; 6 XLR unplugged. The planned "PC off" step cannot be done while acquiring and was replaced by step 5. In step 3 the 160 Hz series disappears and a new series appears at 60, 120, 180 and 240 Hz (40.9, 38.2, 37.2, 36.8 µV). The quick-look log of the acquisition script took the maximum within ±8 Hz; its 150 Hz column (41.5, 48.0, 43.2 µV, etc.) was really leakage from the 160 Hz peak at 155 Hz, and this table has been corrected from the raw spectra. When the first attempt to change the refresh rate failed, an extra baseline was taken; its 160 Hz line was 74.0 µV, 0.3 dB from step 1, which indicates the repeatability of this data set.

<p align="center"><img src="figures/g_s4.png" width="720"></p>

*Figure 4-9. Noise spectra at each step of the 160 Hz investigation, and the voltage on the HD 800 S equivalent to the hearing threshold*

The results reduce to three points: unplugging USB removes the interference completely; its fundamental follows the monitor refresh rate; switching off the VRDS-701 or moving the oscilloscope away does not change it. The source is therefore a periodic current in the PC synchronised to the display frame. It is conducted, not radiated, and enters the HA-507 through the ground loop formed by the USB ground, the VRDS-701 chassis and the XLR shield (Eq. (2-16)); it is not the mains, the digital audio data, or airborne pickup.

One factor was not excluded. The oscilloscope itself is connected by USB to the same PC, and its probe ground clip is on the HA-507 single-ended sleeve, i.e. the output of the active-ground amplifier. That forms a second loop: PC → oscilloscope USB → probe ground → HA-507 sleeve → HA-507 chassis and protective earth. In steps 2 and 6 this loop was still present and the interference vanished, so it is not the main entry path; but it cannot be ruled out that the oscilloscope ground clip amplified the interference while the VRDS-701 path was present, or that external ground current flowed through the probe ground into the ground-side amplifier. "Moving the oscilloscope 2 m away" excludes only airborne pickup; it does not break this conducted loop. Test: record with the oscilloscope on battery power (or disconnect its USB and read from the screen), or use an isolated differential probe.

Each step's spectrum also contains a line wandering between 810 and 855 Hz, 10–20 µV above the floor, present even in step 6 with the XLR unplugged (850 Hz, 41 µV). It is unrelated to the USB and XLR connections and its frequency changes within minutes; it may come from a switching power supply or fan in the room, but the source was not found. It does not affect the conclusions about the 160 Hz series, but near 800 Hz it adds to the harmonic readings.

Converting with Eq. (2-17) and the rated sensitivity, Table 4-11 compares the level of each harmonic on the HD 800 S with the hearing threshold [4]. The 320–800 Hz components are about 9–13 dB above threshold; with the third-party sensitivity (about 105.5 dB SPL/V) they are 12–17 dB above, and the 160 Hz fundamental is about 5 dB above. The ISO 226 threshold is measured in anechoic conditions and room noise will mask part of it, but in a quiet room with no music playing, a faint hum may be audible on the HD 800 S at the usual volume. This inference has not been checked by listening. A USB isolator or an optical digital input would break the loop.

**Table 4-11.** Level of each 160 Hz-series harmonic against the hearing threshold (step 1, HD 800 S, 102 dB SPL/V)


| Harmonic | Amplitude (µV) | Level (dB SPL) | Threshold (dB SPL) | Above threshold (dB) |
| --- | --- | --- | --- | --- |
| 160 Hz | 71.4 | 19.1 | 17.9 | +1.2 |
| 320 Hz | 56.7 | 17.1 | 8.4 | +8.6 |
| 480 Hz | 53.1 | 16.5 | 4.7 | +11.8 |
| 640 Hz | 50.7 | 16.1 | 2.9 | +13.2 |
| 800 Hz | 43.4 | 14.8 | 2.2 | +12.6 |

Open question 3: the exact path by which ground-loop current entering the HA-507 through the XLR shield is converted to a differential signal (pin-1 wiring or input-stage common-mode rejection). Test: repeat with a USB isolator or optical input (the interference should vanish), and change the volume position to see whether the interference follows the volume, which tells whether it enters before or after the volume control.

### 4.11 Comparison with public acoustic measurements

No acoustic measurement equipment was available for this work, but several organisations have published ear-simulator frequency responses of the HD 800 S. The AutoEq project [24] collects these as numeric files (20 Hz–20 kHz, about 695 points, relative values). Seven were used: oratory1990 (GRAS 43AG), RTINGS (B&K 5128), Innerfidelity (3 samples), HypetheSonics and kr0mka. The rigs differ widely above 2 kHz, so only 20 Hz–1 kHz is compared, with each curve normalised to its mean over that band.

The model computes diaphragm velocity from the L-channel parameters of Table 4-6 with $Z_{out}$ = 3.39 Ω and then applies the acoustic load of Eq. (2-11). Fitting $f_c$ to the mean of oratory1990, RTINGS and Innerfidelity gives $f_c$ = 465 Hz, with a residual rms of 0.77 dB against that mean (Figure 4-10). With the same $f_c$ against each of the 7 data sets, the residual rms is 0.60–1.57 dB and the maximum deviation 1.6–4.1 dB; fitting $f_c$ to each set separately gives 441–510 Hz (278 Hz for HypetheSonics) with residual rms of 0.57–1.01 dB. For comparison, the pure velocity and free-field acceleration models give residual rms of 2.2 dB and 8.6 dB: the free-field model predicts 50 Hz to be about 18 dB below 500 Hz, while the measurements are only 1–2 dB lower. The HD 800 S on a head is clearly not in a free field.

<p align="center"><img src="figures/g_ext.png" width="720"></p>

*Figure 4-10. Public ear-simulator responses of the HD 800 S (thin lines) and the low-frequency model computed from the identified impedance parameters (thick line)*

This comparison has limited weight. $f_c$ is fitted, so agreement shows only that the electro-mechanical parameters from impedance identification do not contradict the low-frequency shape of the public acoustic data; it is not an independent validation. The public data come from other people's samples, and the normalised shape does not depend on $M_{ms}$, so it cannot supply $M_{ms}$ or the absolute sensitivity.

Public sources give some dimensions of the HD 800 S driver: ring diaphragm outer diameter 56 mm, voice coil 40 mm diameter with 98 turns of 42 µm wire, magnetic gap 0.6 mm [25] (another source states a 42 mm coil [26]). With 40 mm and 98 turns the wire is about 12.3 m long; for $M_{ms}$ between 0.2 and 0.4 g, $Bl$ = 10.3–14.6 T·m, implying a gap flux density of 0.84–1.19 T, which is a consistent order of magnitude. But 12.3 m of 42 µm copper wire would have a DC resistance of only about 150 Ω, which does not match the measured 315 Ω or so. No CAD data for the driver or earcup were found in public sources; the patent [27] gives only schematic drawings.

Open question 4: the conductor material and effective wire diameter of the HD 800 S voice coil. Test: measure the wire of a scrapped driver under a microscope. With a reliable $B$ or $M_{ms}$, the relative acoustic model could be upgraded to an absolute sound-pressure model.

## 5 Data analysis

This chapter re-analyses the raw data of Chapter 4 to check whether the results agree with each other, and to state quantitatively which conclusions are solid and which remain doubtful. The analysis scripts are in `ana/`.

### 5.1 Output impedance: combining the methods

Figure 5-1 collects every output-impedance value: 2 from the two-wire 33 Ω method, 9 from the four-wire method, and 3 obtained by inverting Experiment 7 (Section 5.3). The 9 four-wire values are combined as a weighted mean, each weighted by its own voltage term:

$$
\bar{Z} = \frac{\sum_i Z_i/u_i^2}{\sum_i 1/u_i^2},\qquad \chi^2 = \sum_i \frac{(Z_i - \bar{Z})^2}{u_i^2} \tag{5-1}
$$

This gives $\bar{Z}$ = 3.391 Ω with a statistical standard uncertainty of 0.012 Ω and $\chi^2$ = 0.60 (8 degrees of freedom). $\chi^2$ is far below the degrees of freedom, so the voltage terms evaluated from the specifications are conservative: the actual standard deviation of the nine values is only 0.009 Ω. The path resistances and $R_L$ are shared by all nine values and do not average down; by Section 3.7 they total 0.028 Ω. The combined standard uncertainty is $\sqrt{0.012^2 + 0.028^2} = 0.031$ Ω, so

$$
Z_{out} = 3.39 \pm 0.06\ \Omega\quad(k = 2) \tag{5-2}
$$

The dominant contribution is the measurement of the path resistance (±2 dgt on the resistance range), not the voltage readings. The two-wire result of 3.31 ± 0.24 Ω agrees. The two-wire readings were taken at the breakout-box input rather than on the resistor leads, so the lead-resistance correction was cruder, which is a likely reason for it being 0.08 Ω low.

<p align="center"><img src="figures/g_zo.png" width="720"></p>

*Figure 5-1. All output-impedance values (error bars k = 2; band is 3.39 ± 0.06 Ω)*

### 5.2 Comparison of impedance models

Four models are compared for both headphones: LR2 (Eq. (2-6), 6 parameters), LR2 with the acoustic branch (Eq. (2-8), 8 parameters), the Leach semi-inductance model [9] (voice-coil inductance replaced by $K(j\omega)^n$, 6 parameters), and Leach with the acoustic branch (8 parameters). They are compared with the Akaike (AIC) and Bayesian (BIC) information criteria [29]:

$$
\mathrm{AIC} = n_{eff}\ln\frac{\mathrm{RSS}}{n} + 2k,\qquad \mathrm{BIC} = n_{eff}\ln\frac{\mathrm{RSS}}{n} + k\ln n_{eff} \tag{5-3}
$$

$n$ is the number of residuals (792 points each for magnitude and phase), $k$ the number of parameters and RSS the residual sum of squares. The residuals are strongly correlated in frequency, so the 1584 points cannot be treated as independent observations; $n$ is replaced by the effective sample size $n_{eff} = n(1-\rho_1)/(1+\rho_1)$, where $\rho_1$ is the lag-1 autocorrelation of the LR2 residuals, and the same $n_{eff}$ is used for all models. This is an engineering approximation: strictly, the likelihood should be written under an AR(1) error model with generalised least squares, whereas here $n_{eff}$ only scales the log-likelihood term. LR2 has the largest systematic misfit and hence the strongest residual autocorrelation, so the $n_{eff}$ estimated from it is small and the resulting ΔAIC and ΔBIC are conservative. Results are in Table 5-1 and Figure 5-2.

**Table 5-1.** Comparison of four impedance models (ΔAIC and ΔBIC relative to LR2)


| Headphone | Model | Residual rms | $\lvert Z\rvert{}$ error | $n_{eff}$ | ΔAIC | ΔBIC | $R_e$ (Ω) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HD 800 S (L) | LR2 | 0.0138 | −2.7 % to +2.1 % | 245 | 0 | 0 | 339.8 |
| HD 800 S (L) | LR2 + acoustic branch | 0.0118 | −2.4 % to +1.3 % | 245 | −71 | −64 | 341.0 |
| HD 800 S (L) | Leach | 0.0127 | −5.0 % to +2.0 % | 245 | −41 | −41 | 328.0 |
| HD 800 S (L) | Leach + acoustic branch | 0.0113 | −4.6 % to +1.8 % | 245 | −97 | −90 | 323.3 |
| HD 800 S (R) | LR2 | 0.0144 | −2.8 % to +2.5 % | 225 | 0 | 0 | 340.7 |
| HD 800 S (R) | LR2 + acoustic branch | 0.0122 | −2.5 % to +1.4 % | 225 | −71 | −63 | 342.0 |
| HD 800 S (R) | Leach | 0.0125 | −5.2 % to +2.0 % | 225 | −66 | −66 | 328.4 |
| HD 800 S (R) | Leach + acoustic branch | 0.0120 | −5.4 % to +1.9 % | 225 | −78 | −70 | 330.4 |
| MDR-MV1 (L) | LR2 | 0.0356 | −5.9 % to +6.9 % | 17 | 0 | 0 | 26.8 |
| MDR-MV1 (L) | LR2 + acoustic branch | 0.0127 | −3.4 % to +2.5 % | 17 | −30 | −29 | 25.4 |
| MDR-MV1 (L) | Leach + acoustic branch | 0.0120 | −3.0 % to +2.7 % | 17 | −32 | −31 | 24.8 |
| MDR-MV1 (R) | LR2 | 0.0394 | −6.2 % to +7.4 % | 14 | 0 | 0 | 27.4 |
| MDR-MV1 (R) | LR2 + acoustic branch | 0.0122 | −2.8 % to +2.0 % | 14 | −28 | −27 | 26.3 |
| MDR-MV1 (R) | Leach + acoustic branch | 0.0120 | −2.9 % to +1.7 % | 14 | −29 | −28 | 26.0 |

The table has no plain Leach row for the MDR-MV1: when it is fitted, $n$ runs to its upper bound of 1, $K(j\omega)^n$ reduces to a pure inductance $j\omega L_e$, and the result is identical to LR2 with $R_2 \to \infty$ ($R_e$ = 26.8 / 27.4 Ω, residual rms equal to four digits). The other Leach parameters are in Table 5-2.

**Table 5-2.** Leach-model parameters (HD 800 S)


| Parameter | L | R |
| --- | --- | --- |
| $R_e$ (Ω) | 328.0 | 328.4 |
| $K$ (Ω·s$^n$) | 0.0350 | 0.0405 |
| $n$ | 0.724 | 0.709 |
| $f_s$ (Hz) | 122.9 | 127.3 |
| $Q_{ms}$ | 0.69 | 0.71 |
| $Q_{es}$ | 0.45 | 0.49 |
| Real part of inductance term at impedance minimum (Ω) | 14.9 (2261 Hz) | 14.1 (1942 Hz) |
| $\lvert Z\rvert$ at 20 kHz, model / measured (Ω) | 428 / 450 | 428 / 451 |

<p align="center"><img src="figures/g_zfit.png" width="720"></p>

*Figure 5-2. Fits of three impedance models and their errors (L channel)*

With the effective sample size, the differences in the information criteria are more than an order of magnitude smaller than with 1584 independent points (for example, ΔAIC for the MDR-MV1 goes from about −3000 to −30), but their direction does not change. The LR2 residuals of the MDR-MV1 are so strongly autocorrelated ($n_{eff}$ only 14–17) that this alone shows LR2 does not suit that headphone.

For the MDR-MV1, adding the acoustic branch shrinks the error from ±7 % to ±3 %, and the fitted $R_e$ drops to 25.4 / 26.3 Ω (Leach with acoustic branch 24.8 / 26.0 Ω), consistent with the DC resistance at the plug (24.31 / 24.91 Ω) plus about 1 Ω of splitter contact resistance (Section 4.6). The broad tail of the MDR-MV1 impedance comes from the acoustic structure behind the driver, which a single-degree-of-freedom model cannot describe. Its inductance term is tiny, so the difference between LR2 and Leach is negligible.

For the HD 800 S the problem lies in the voice-coil inductance term. The LR2 $R_e$ is 25 Ω above the DC resistance (about 315 Ω) and does not drop when the acoustic branch is added, while $Q_{ms}$ sticks at its upper bound, showing that the acoustic branch merely takes over the mechanical damping. With the Leach model $R_e$ drops to 328 Ω, and with the acoustic branch as well to 323 / 330 Ω. The reason shows at the impedance minimum (L 2261 Hz, R 1942 Hz). The measured minimum is 344 / 345 Ω, and the LR2 inductance branch contributes only about 1.5 / 1.1 Ω of real part there, so the model can only raise $R_e$ to make up the difference. Leach's $K(j\omega)^n$ ($n \approx 0.71$–0.72) contributes about 15 / 14 Ω of real part at that frequency (eddy-current loss), and $R_e$ plus this term lands right at the minimum. The price is a magnitude error of about −5 % above 10 kHz. The phase of $K(j\omega)^n$ is fixed at $n \cdot 90°$ (about 65°), so the ratio of real to imaginary part does not change with frequency: to give about 15 Ω of loss near 2 kHz, $n$ cannot be too large, and with that $n$ the extrapolated $|Z|$ at 20 kHz reaches only about 428 Ω, about 5 % below the measured 450 Ω (Table 5-2). Both cannot be satisfied at once, but the information criteria still favour Leach. The high $R_e$ of the HD 800 S is thus mainly a defect of the LR2 inductance model; the remaining 8–15 Ω difference needs an accurate DC-resistance measurement of each channel separately before it can be judged.

### 5.3 Full-band inverse fit of Experiment 7

The data of Experiment 7 can be inverted to obtain the output impedance: treat $Z_{out}$ as unknown, insert the measured impedance from Experiment 10 into Eq. (2-9), and fit the 17 frequencies by least squares. For the uncertainty, the per-frame readings at each frequency are bootstrap-resampled (300 times) while the headphone impedance is randomly perturbed according to the calibration (0.08 % in magnitude, 0.57° in phase).

**Table 5-3.** Output impedance inverted from Experiment 7 (95 % interval in parentheses)


| Condition | HD 800 S | MDR-MV1 |
| --- | --- | --- |
| 17 points, Eq. (2-9), $r_c$ = 0.255 Ω | 2.48 Ω (2.45–2.52) | 2.56 Ω (2.55–2.57) |
| Same, $r_c$ ± 0.05 Ω | 2.38–2.59 Ω | 2.56 Ω (unchanged) |
| Allowing an overall level drift (extra parameter $g$) | 2.80 Ω (2.59–3.04), $g$ = −0.004 dB | 2.30 Ω, $g$ = −0.063 dB |
| Only the 15 points ≤ 800 Hz | 2.49 Ω | 2.56 Ω |
| Mean residual with 3.39 Ω | −0.011 dB (SD 0.005) | +0.194 dB (SD 0.029) |

Table 5-3 shows the following.

First, the robustness of the two inversions is completely different. The HD 800 S result is very sensitive to the path resistance $r_c$: each 0.01 Ω change in $r_c$ moves it by about 0.02 Ω, and allowing an overall level drift of 0.004 dB (less than one 12-bit quantisation step) widens the interval to 2.6–3.0 Ω. The HD 800 S data contain a signal of only about 0.01 dB and on their own cannot distinguish 2.5 Ω from 3.4 Ω.

Second, the contradiction is really carried by the MDR-MV1. Its result does not depend on $r_c$ or on the choice of frequencies and stays at 2.56 Ω; with 3.39 Ω the measurement is 0.19 dB above the prediction, more than 30 times the repeatability of Experiment 7. Allowing a level drift makes the result lower still, so drift is not the explanation.

Third, the problem is not just the overall level. The voltage swing of the MDR-MV1 from its impedance peak (50 Hz) to 1 kHz is 0.185 dB measured, 0.288 dB computed with 3.39 Ω, and still 0.223 dB with the best-fit 2.56 Ω, so changing $Z_{out}$ alone cannot explain both level and swing. Conversely, keeping $Z_{out}$ = 3.39 Ω, putting a resistor $r_s$ in series with the MDR-MV1 and allowing a small level offset gives $r_s$ = 6.4 Ω and $g$ = +0.04 dB, a residual rms of 0.010 dB (0.012 dB when only $Z_{out}$ is changed), and a swing of 0.203 dB, closer to the measurement (dotted line in the right panel of Figure 4-6). With no level offset at all ($g$ = 0), leaving $r_s$ as the only parameter gives $r_s$ = 8.4 Ω, a 1 kHz voltage difference of −0.685 dB (measured −0.693 dB), a peak-to-1 kHz swing of 0.183 dB (measured 0.185 dB) and a residual rms of 0.012 dB. That matches the one-parameter fit of $Z_{out}$ alone ($g$ = 0, 0.012 dB), but it also gets the swing right. With one parameter in each case, a series resistance fits level and swing together and a change of $Z_{out}$ does not. The series resistance raises the load impedance, which lowers both the overall attenuation and the peak-to-valley swing. In Experiment 10 and in later checks the splitter contact resistance was only 0–1 Ω, but a plug that was not fully inserted during Experiment 7 could have had much more.

Fourth, the shared return impedance of the two channels (Eq. (2-3)) cannot explain the discrepancy. With both drivers connected and fed the same signal, the sleeve current is twice that of one channel, so the effective output impedance should rise by about 0.2 Ω, the opposite direction.

Open question 5: in Experiment 7 the MDR-MV1 shows an effective output impedance (about 2.6 Ω) about 0.8 Ω below the direct measurement (3.39 Ω). From the analysis above, the most likely cause is an extra series resistance of about 6–8 Ω in the MDR-MV1 path during Experiment 7 (plug not fully inserted or poor contact in the splitter). Test: plug a 33 Ω dummy load (value confirmed by four-wire measurement) into the splitter and repeat Experiment 7; if the inverted value returns to 3.39 Ω, contact is confirmed as the cause. The record of Experiment 7 also does not say whether the R channel was loaded during the 300 Ω measurement, so the repeat should be done with one channel loaded and with both loaded.

Until open question 5 is resolved, this report uses the directly measured 3.39 Ω as the output impedance of the HA-507; 2.6 Ω is not used as an amplifier specification.

### 5.4 Level dependence of channel balance

In the continuous sweep of Experiment 9, 120 frames have both L and R above 5 mV with both channels on the same vertical range. Split into four level bands: 8–50 mV mean +0.055 dB (SD 0.018), 50–300 mV +0.050 dB (0.007), 0.3–2 V +0.078 dB (0.016), 2–12 V +0.073 dB (0.005). A plain linear regression on $\log_{10} V_L$, ignoring ranges, gives a slope of 0.0112 ± 0.0013 dB/decade ($p < 10^{-13}$).

This slope cannot be attributed directly to the HA-507. Colouring Figure 4-7 by oscilloscope vertical range shows that the data form steps whose edges coincide with range changes: the 15 frames on the 2 V/div range (1.2–2.2 V) average +0.096 dB, about 0.03 dB above both neighbouring ranges, 0.5 V/div (+0.066 dB) and 5 V/div (+0.073 dB). The selection required both channels to be on the same range, which rules out mismatched ranges but not a change in the inter-channel gain difference from one range to the next. A separate offset was therefore allowed for each range and a common slope estimated: with range offsets only, the residual sum of squares is 0.0044 dB²; with the slope only, 0.0189 dB²; with both, 0.0042 dB², and the slope drops to 0.009 ± 0.004 dB/decade ($p \approx 0.02$). Most of the apparent level dependence is explained by oscilloscope range changes. The remaining slope accumulates to about 0.03 dB (0.3 %) over three decades, which is below the single-channel gain accuracy of the oscilloscope, so it cannot be established as a property of the HA-507 volume potentiometer.

The overall mean is +0.068 dB; subtracting the VRDS-701's own +0.061 dB leaves about +0.006 dB for the HA-507. Experiment 5, which bypasses the VRDS-701 and drives each channel in turn from the same AWG, gave an HA-507 L–R gain difference of +0.032 dB; the two methods differ by 0.025 dB, the same order as the differences between oscilloscope ranges. The HA-507's own L–R difference is therefore between 0 and 0.03 dB, and whether it changes with volume cannot be determined at this resolution. All of these are far below the roughly 1 dB usually considered audible.

### 5.5 Summary of main parameters

**Table 5-4.** Main parameters of the HA-507 single-ended port and the two headphones


| Parameter | Value | Basis |
| --- | --- | --- |
| Output impedance $Z_{out}$ | 3.39 ± 0.06 Ω (k = 2), same for all three gain settings, both channels and all volume positions | 4.2, 5.1 |
| of which shared ground $Z_g$ | $R_g$ = 0.229 Ω, $L_g$ = 5.7 µH (0.044 Ω external) | 4.9 |
| Gain | At the same knob position Low ≈ 2.1, Mid ≈ 8.1, High ≈ 14.2 dB (±0.25 dB); at full volume Low 8.7, Mid / High 14.7 dB | 4.1 |
| Maximum undistorted output | 12.2 ± 0.2 V (300 Ω, 0.49 W); 1 % THD at L 12.43 V, R 12.54 V | 4.3 |
| Voltage frequency response | 20 Hz–20 kHz ±0.01 dB | 4.4 |
| Small-signal second-order parameters | $\zeta$ = 0.30, $f_n$ = 1.60 MHz, overshoot about 38 % | 4.5 |
| Slew rate / full-power bandwidth | 20–21 V/µs / about 190 kHz | 4.5 |
| Crosstalk (300 Ω, 1 kHz) | −62 dB; estimated HD 800 S −64 dB, MDR-MV1 −42 dB | 4.9 |
| L–R gain difference (HA-507 itself) | 0–0.03 dB | 5.4 |
| DC offset | ≤ 0.814 mV | 4.1 |
| HD 800 S impedance peak | 828 Ω @ 115 Hz (L), 803 Ω @ 127 Hz (R) | 4.6 |
| HD 800 S LR2 parameters | $f_s$ = 122.6 / 127.0 Hz, $Q_{ms}$ = 0.72 / 0.74, $Q_{es}$ = 0.50 / 0.54; Leach $R_e$ ≈ 328 Ω | 4.6, 5.2 |
| MDR-MV1 impedance peak | 39.6 Ω @ 60 Hz (L), 41.1 Ω @ 63 Hz (R) | 4.6 |

## 6 Discussion

### 6.1 How far the model has been validated

Four parts of the Chapter 2 model are directly confirmed by independent experiments. First, the voltage-divider relation for output impedance: nine four-wire readings agree to 0.01 Ω across gain settings, volume positions and channels. Second, the shared return impedance and crosstalk: changing the load from 300 Ω to 33 Ω raises the crosstalk by 18.8 dB, exactly as Eq. (2-4) predicts. Third, the second-order approximation of the transient and the slew rate: three independent data sets give the same $\zeta$ and $f_n$, and at large amplitude the slope clearly separates from the linear prediction of Eq. (2-14). Fourth, the ground loop: the interference changes with the refresh rate and vanishes when USB is unplugged.

Two parts are only partly confirmed. Headphone–amplifier coupling (Eq. (2-9)) agrees with 3.39 Ω to about 0.01 dB for the HD 800 S, which is near the measurement resolution; for the MDR-MV1 there is the discrepancy of open question 5, most likely due to contact resistance. The low-frequency acoustic model (Eq. (2-11)) agrees with public data, but it contains one fitted parameter and the data are not from this unit. The electrical headphone model needs the Leach inductance for the HD 800 S and must include the acoustic branch for the MDR-MV1.

### 6.2 Answers to common enthusiast claims

Only what can be answered at the level of the electrical signal is answered here. "No difference measured" means the difference is below the resolution of this measurement; it does not prove there is no audible difference, which would need a separate double-blind test.

**Table 6-1.** Common claims and what this work found


| Claim | Measured | Conclusion |
| --- | --- | --- |
| A different power cord lowers the noise floor | 50/100/150 Hz differ by ≤ 8.8 µV, wideband difference within repeatability | No difference measured |
| The HD 800 S is hard to drive | Single-ended port 12.2 V, +13.7 dB headroom at 110 dB | Single-ended voltage is sufficient |
| Output impedance changes the tonal balance | At 3.39 Ω the voltage varies by 0.05 dB on the HD 800 S, 0.37 dB on the MDR-MV1 | The mechanism exists; for both headphones on this amplifier it is below audibility |
| Low-impedance headphones are pickier about amplifiers | At the same output impedance the MDR-MV1 varies about 7.4× more than the HD 800 S; crosstalk about 20 dB higher | True, because of the low absolute impedance and high current |
| The amplifier "colours" the sound | After removing the source, ±0.01 dB over 20 Hz–20 kHz | Electrically flat |
| L/R imbalance affects the stereo image | HA-507 itself 0–0.03 dB | Far below the roughly 1 dB that is audible |
| Connecting the source brings in hum | 160 Hz series from the PC monitor refresh, entering via the USB ground | True; harmonics 9–13 dB above threshold (12–17 dB with measured sensitivity), possibly audible in silence; expected to be removable with USB isolation or optical input (not yet tested) |
| The single-ended port has high crosstalk; balanced is better | About 0.23 Ω of return impedance shared by L and R | The mechanism exists; about −64 dB on the HD 800 S, minor; about −42 dB on the MDR-MV1 |
| "Speed" and transients | Slew rate about 20 V/µs, full-power bandwidth about 190 kHz | Far beyond what the audio band needs |

### 6.3 Limitations

1\. The instruments have no calibration certificates; uncertainties include only specifications, resolution and repeatability. The DC gain accuracy of each oscilloscope channel is ±1 %, and two-channel comparisons (Experiment 9) are affected by the gain difference between channels.

2\. A 12-bit oscilloscope cannot measure THD+N and SNR down to the rated levels [1]; that needs a 24-bit audio interface.

3\. The volume knob has no scale, so volume positions across experiments can only be matched by output level.

4\. Only one HA-507, one HD 800 S and one MDR-MV1 were measured; the results do not represent the spread of the models.

5\. The balanced port was not measured.

6\. The oscilloscope's range setting can flatten waveform peaks without warning. The overshoot of small-signal square waves was underestimated because of this; acquisitions should check for adjacent samples sharing the same extreme value.

7\. All sound pressure levels are converted from sensitivity; the acoustic comparison in Section 4.11 uses other people's samples and rigs and compares only relative shapes below 1 kHz.

8\. The source correction of the frequency response is approximate; the "PC off" step of the 160 Hz investigation could not be done.

9\. The oscilloscope is connected to the PC by USB and its probe ground is on the active-ground sleeve, so the oscilloscope forms another ground loop (Section 4.10); the flat floor of the noise spectra is mainly MHz-range pickup folded into the audio band.

10\. In the impedance sweep the two channels are read one after the other, so the phase contains trigger jitter; the division-ratio error of the ×10 probe is about 3 % and affects only absolute amplitudes derived from it.

### 6.4 Future work

In order of priority:

1\. Plug a 33 Ω dummy load confirmed by four-wire measurement into the splitter and repeat Experiment 7; then run Experiments 7 and 10 back to back without re-plugging, with one channel loaded and with both loaded, to resolve open question 5.

2\. Add acoustic measurement: an ear simulator (such as the miniDSP EARS) and a 24-bit audio interface, to measure the absolute pressure response and THD+N of this HD 800 S and back out $M_{ms}$, turning the relative acoustic model into an absolute one.

3\. Re-measure the noise floor with a USB isolator or optical input, and repeat the 160 Hz investigation with the oscilloscope off the PC (battery power or USB disconnected) to test open question 3; test open question 2 with multi-frequency crosstalk; re-measure the HD 800 S DC resistance for each channel.

4\. Build a fixed test fixture: 33 Ω and 300 Ω loads and a headphone pass-through soldered inside a shielded box, each load with four-wire sense terminals, to remove the scatter of contact resistance.

5\. Where the geometry is available, an axisymmetric finite-element or boundary-element analysis of the earcup cavity, compared with acoustic measurement.

## 7 Conclusions

1\. The output impedance of the TEAC HA-507 single-ended port is 3.39 ± 0.06 Ω (k = 2), independent of gain setting, volume position and channel; the uncertainty is dominated by the path-resistance measurement. About 0.23 Ω of it is a ground-side impedance shared by both channels, described by 0.229 Ω plus 5.7 µH; it makes the crosstalk of the single-ended port proportional to drive current, about −62 dB with 300 Ω loads.

2\. The maximum undistorted output of the single-ended port into 300 Ω is 12.2 V (0.49 W), with gradual clipping. After removing the source, the voltage frequency response over 20 Hz–20 kHz is ±0.01 dB. The small-signal step response is described by a second-order system with $\zeta$ = 0.30 and $f_n$ = 1.60 MHz; large signals are limited by a slew rate of 20–21 V/µs, giving a full-power bandwidth of about 190 kHz. The HA-507's own L–R gain difference is 0–0.03 dB.

3\. The HD 800 S impedance peaks at 828 / 803 Ω (115 / 127 Hz), with LR2 equivalent parameters $f_s$ ≈ 123–127 Hz, $Q_{ms}$ ≈ 0.72, $Q_{es}$ ≈ 0.50. The high LR2 $R_e$ is a defect of its inductance model; with the Leach model it drops to about 328 Ω. The MDR-MV1 impedance must be described with an acoustic branch, which brings its $R_e$ into line with the DC resistance.

4\. The effect of output impedance on load voltage is set by the variation of the headphone's admittance: at the same 3.39 Ω the voltage varies by 0.05 dB on the HD 800 S and 0.37 dB on the MDR-MV1. Inverting Experiment 7, the HD 800 S data cannot distinguish 2.5 Ω from 3.4 Ω; the MDR-MV1 gives about 2.6 Ω, and its level and swing are both explained by an extra contact resistance of about 6–8 Ω, still to be confirmed by a repeat measurement (open question 5).

5\. The 160 Hz interference series that appears when the USB digital source is connected comes from the PC monitor refresh and enters through the ground loop formed by the USB ground; its 320–800 Hz harmonics are about 9–13 dB above the hearing threshold and may be audible in a quiet room. The oscilloscope is connected to the same PC, and its effect on this loop has not been excluded. Within the measurement resolution, changing the power cord made no measurable difference.

6\. The HD 800 S parameters from impedance identification, plus one acoustic-load corner frequency (465 Hz), match the mean of three major public ear-simulator responses to 0.77 dB rms over 20 Hz–1 kHz, and each of seven data sets to 0.60–1.57 dB; the free-field model is off by 8.6 dB.

## References

[1] Audio Engineering Society, AES17-2020, "AES standard method for digital audio engineering — Measurement of digital audio equipment," 2020.

[2] IEC 60268-7:2025, "Sound system equipment — Part 7: Headphones and earphones," International Electrotechnical Commission, 2025.

[3] JCGM 100:2008, "Evaluation of measurement data — Guide to the expression of uncertainty in measurement (GUM)," Joint Committee for Guides in Metrology, 2008.

[4] ISO 226:2023, "Acoustics — Normal equal-loudness-level contours," International Organization for Standardization, 2023.

[5] A. N. Thiele, "Loudspeakers in vented boxes, Parts I and II," J. Audio Eng. Soc., vol. 19, no. 5, pp. 382–392; no. 6, pp. 471–483, 1971.

[6] R. H. Small, "Direct-radiator loudspeaker system analysis," J. Audio Eng. Soc., vol. 20, no. 5, pp. 383–395, 1972.

[7] R. H. Small, "Closed-box loudspeaker systems, Part I: Analysis," J. Audio Eng. Soc., vol. 20, no. 10, pp. 798–808, 1972.

[8] J. R. Wright, "An empirical model for loudspeaker motor impedance," J. Audio Eng. Soc., vol. 38, no. 10, pp. 749–754, 1990.

[9] W. M. Leach, Jr., "Loudspeaker voice-coil inductance losses: Circuit models, parameter estimation, and effect on frequency response," J. Audio Eng. Soc., vol. 50, no. 6, pp. 442–450, 2002.

[10] L. L. Beranek and T. J. Mellow, Acoustics: Sound Fields, Transducers and Vibration, 2nd ed. London: Academic Press, 2019.

[11] K. Ogata, Modern Control Engineering, 5th ed. Upper Saddle River, NJ: Prentice Hall, 2010.

[12] D. Self, Audio Power Amplifier Design, 6th ed. Oxford: Focal Press, 2013.

[13] HIOKI E.E. Corporation, "DT4281, DT4282 Digital Multimeter Instruction Manual," DT4281A981-11, 2025, §5.2 Accuracy Table.

[14] RIGOL Technologies, "DHO800/DHO900 Series Digital Oscilloscope Data Sheet," 2026.

[15] R. Putniņš, "Phones & Ohms: The hidden perils of headphone impedance," Sound On Sound, Oct. 2019.

[16] Sennheiser, "HD 800 S," product page, <https://global.sennheiser-hearing.com/products/hd-800-s>, accessed Dec. 2026.

[17] TEAC, "HA-507 Headphone Amplifier / Preamplifier," product page, <https://teac.jp/int/product/ha-507/feature>, accessed Dec. 2026.

[18] Reference Audio Analyzer, "Sony MDR MV1 Measurement's report," <https://reference-audio-analyzer.pro/en/report/hp/sony-mdr-mv1.php>, accessed Dec. 2026.

[19] N. Muncy, "Noise susceptibility in analog and digital signal processing systems," J. Audio Eng. Soc., vol. 43, no. 6, pp. 435–453, 1995.

[20] B. Whitlock, "Balanced lines in audio systems: Fact, fiction, and transformers," J. Audio Eng. Soc., vol. 43, no. 6, pp. 454–464, 1995.

[21] TEAC Europe, "HA-507 Headphone and Preamplifier — product information," <https://eu.teac-audio.com/en-GB/audio-hifi/amplifiers-receivers/amplifiers/preamplifiers/ha-507-headphone-and-preamplifier/p/813760>, accessed Dec. 2026.

[22] K. Howard, "Sennheiser HD 800 S — Lab Report," Hi-Fi News & Record Review, May 2016.

[23] RTINGS.com, "Sennheiser HD 800 S Headphones Review," <https://www.rtings.com/headphones/reviews/sennheiser/hd-800-s-reference-hd800s>, accessed Dec. 2026.

[24] J. Pasanen, "AutoEq — measurements," <https://github.com/jaakkopasanen/AutoEq>, retrieved Dec. 2026.

[25] Mix, "Sennheiser HD 800 Headphones Review," <https://www.mixonline.com/technology/sennheiser-hd-800-headphones-review-370365>, accessed Dec. 2026.

[26] Secrets of Home Theater and High Fidelity, "Sennheiser HD800 Headphones," <https://hometheaterhifi.com/reviews/headphone-earphone/sennheiser-hd800-headphones/>, accessed Dec. 2026.

[27] Sennheiser electronic GmbH & Co. KG, "Dynamischer Schallwandler und Hörer," EP 2163120 B1, 2017.

[28] B. Efron and R. J. Tibshirani, An Introduction to the Bootstrap. New York: Chapman & Hall, 1993.

[29] H. Akaike, "A new look at the statistical model identification," IEEE Trans. Autom. Control, vol. 19, no. 6, pp. 716–723, 1974.

## Appendix A Data files

All raw data are in the `experiment/` folder of the repository <https://github.com/zhassakd/ha507-hd800s-measurement>, named by experiment number (Table A-1). Most experiments also have a `*_summary.txt` recording wiring, settings and first results (written in Chinese at the time of measurement). The public acoustic responses used in Section 4.11 are not redistributed here; `ext_fr/README.md` explains how to download them from AutoEq [24]. Running `python ana/run_all.py` from the repository root reproduces every number and data figure of Chapters 4 and 5 from these files.

The acquisition scripts in `meas/` are kept as they were run. In two places their comments and their code disagree, and the code is what ran: the header of `xtalk_s3.py` says "complex average", but it actually averages magnitudes (a code comment explains why: the fitted phase of each frame is random); the quick-look values of `noise_s4.py` take the maximum within ±8 Hz for tones and do not divide the wideband integral by the Hann ENBW. The numbers in the text were recomputed from the raw spectra by `ana/a_noise.py`.

**Table A-1.** Raw data files


| Experiment | Content | Files |
| --- | --- | --- |
| 0 | Oscilloscope noise floor | D0_noise_floor_CH1/CH2_final.csv |
| 4 | Clipping sweep (per-frame THD, waveforms) | D4_sweep*_frames.csv, *_thd.npy, *_waveforms.npz, D4_step_points.csv |
| 5 / S2 | Frequency response, 121 points; AWG on its own | D5_L.csv, D5_R.csv; D5b_awg.csv |
| 6 / S1 | Square-wave waveforms | D6_wave*.csv; D6b_x10.csv, D6b_x1.csv, D6b_src.csv |
| 7 | Real loads, per frame | D7_300.csv, D7_HP2.csv, D7_SONY.csv |
| 8 / S4 | Noise spectra | D8_A.csv, D8_B.csv, D8_A_XLR.csv; D8b_step1–6.csv |
| 9 | Channel balance, same frame on both channels | D9_sweep3_LR.csv |
| 10 | Impedance sweep, 800 points | D10_cal_R993.csv, D10_L_R993.csv, D10_R_R993.csv, D10_MV1_L.csv, D10_MV1_R.csv |
| S3 | Crosstalk | D11_crosstalk.csv |
| — | Public acoustic responses (download separately) | ext_fr/*.csv |

