# A four-transistor multistage amplifier

**Electronics II Laboratory · Experiment 02 · Sharif University of Technology**  
Mohammad Mahdi Shamsaei

The Figure 8 amplifier combines a cascode, an emitter follower and a common-emitter output stage. At 1 kHz, the reference simulation gives 134.57 V/V from the source to the output. The bench tests show why a stage gain, a complete amplifier gain and a clipped waveform ratio must be reported separately.

[Handout](docs/handout.pdf) · [Pre-lab](docs/prelab.pdf) · [Lab report](docs/report.pdf) · [Calculation notes](docs/prelab-calculations.pdf) · [Earlier pre-lab](docs/prelab-original.pdf)

[Reproduction](#reproduction) · [Raw data](#simulation-data) · [Complete file index](FILES.md)

![Figure 8 · 10 V supply, 50 Ω source, two 100 µF coupling capacitors and four 2N3904 devices](prelab/figures/figure8_original.png)

*Figure 8 · 10 V supply, 50 Ω source, two 100 µF coupling capacitors and four 2N3904 devices*

## Signal path and bias

Q1 converts the input voltage into current. Q2 operates in common base and limits the collector voltage variation at Q1. Their 10 kΩ collector load produces the first inversion. Q3 presents a high input impedance to that node and drives the base of Q4. The last stage inverts again. The 4.7 kΩ collector resistor of Q4 largely sets output resistance.

| Device | Role | Simulated IC | Simulated VCE |
| :--- | :--- | ---: | ---: |
| Q1 | Common-emitter input | 0.570 mA | 1.923 V |
| Q2 | Common-base cascode | 0.568 mA | 2.271 V |
| Q3 | Emitter follower | 0.793 mA | 8.574 V |
| Q4 | Output gain stage | 0.941 mA | 4.805 V |

The [hand model](prelab/theory.json) uses divider equivalents and loaded stage gains. The [simulation summary](prelab/simulation_summary.json) records the operating point, frequency response, harmonics and swing sweep.

| Quantity | Hand model | Numerical simulation |
| :--- | ---: | ---: |
| Cascode gain magnitude | 21.93 | 25.15 |
| Follower gain | 0.9814 | 0.9818 |
| Output stage gain magnitude | 5.48 | 5.52 |
| Total gain from source | 116.50 | 134.57 |
| Looking into Q1 base | 60.51 kΩ | 80.57 kΩ |
| Input port including bias network | 4.05 kΩ | 4.11 kΩ |
| Output resistance | 4.693 kΩ | 4.693 kΩ |

The input divider has a Thévenin resistance of 4.34 kΩ. Placing it in parallel with the transistor input explains why the generator sees only about 4 kΩ.

## LTspice analysis sequence

These fifteen images come from the 21-page pre-lab PDF. Each setup is paired with its results.

| 01 · DC operating-point circuit | 01 · Device currents and node voltages |
| :--- | :--- |
| ![01 · DC operating-point circuit](prelab/ltspice-captures/page-02-21.png) | ![01 · Device currents and node voltages](prelab/ltspice-captures/page-10-53.png) |

![02 · Transient test with a 1 kHz source](prelab/ltspice-captures/page-12-61.png)

*02 · Transient test with a 1 kHz source*

| 02 · Input V(src) | 02 · V(out) including DC |
| :--- | :--- |
| ![02 · Input V(src)](prelab/ltspice-captures/page-12-63.png) | ![02 · V(out) including DC](prelab/ltspice-captures/page-12-65.png) |

| 03 · AC sweep setup | 03 · Linear gain scale |
| :--- | :--- |
| ![03 · AC sweep setup](prelab/ltspice-captures/page-14-74.png) | ![03 · Linear gain scale](prelab/ltspice-captures/page-14-76.png) |

| 04 · Input current measurement | 04 · Impedance cursor at 1 kHz |
| :--- | :--- |
| ![04 · Input current measurement](prelab/ltspice-captures/page-16-84.png) | ![04 · Impedance cursor at 1 kHz](prelab/ltspice-captures/page-16-86.png) |

| 04 · ITEST at the output | 04 · Output impedance |
| :--- | :--- |
| ![04 · ITEST at the output](prelab/ltspice-captures/page-17-91.png) | ![04 · Output impedance](prelab/ltspice-captures/page-17-93.png) |

| 05 · Amplitude sweep | 05 · Approach to clipping |
| :--- | :--- |
| ![05 · Amplitude sweep](prelab/ltspice-captures/page-19-102.png) | ![05 · Approach to clipping](prelab/ltspice-captures/page-19-104.png) |

| 06 · Fourier analysis setup | 06 · Fundamental and harmonics |
| :--- | :--- |
| ![06 · Fourier analysis setup](prelab/ltspice-captures/page-21-112.png) | ![06 · Fundamental and harmonics](prelab/ltspice-captures/page-21-114.png) |

## Numerical checks

For a 1 mV peak input, the output amplitude is about 134.56 mV. The gain is 42.58 dB, with phase near 0° at 1 kHz. The lower and upper −3 dB crossings are 0.389 Hz and 4.524 MHz. The output loading test uses a separate AC current source with the signal suppressed.

| Settled voltage traces | Gain and phase versus frequency |
| :--- | :--- |
| ![Settled voltage traces](prelab/figures/verified_transient.png) | ![Gain and phase versus frequency](prelab/figures/verified_ac.png) |

![Input and output impedance checks at the same operating point](prelab/figures/verified_impedances.png)

*Input and output impedance checks at the same operating point*

At 26 mV peak drive, the output spans approximately 2.071–8.981 V. Its symmetric excursion about the bias is 3.401 V peak. The minimum collector-to-base voltage of Q4 is only 14 mV. The fine sweep brackets the onset of forward bias at that junction between 26.08 and 26.09 mV. A separate [confirmation deck](prelab/ltspice/07_swing_confirmation.cir) checks the selected amplitude.

For a coherent input record, THD is the root-sum-square of harmonics 2 through 10 divided by the fundamental. It rises from 0.0040% at 1 mV to 0.538% at 26 mV. See the [complete drive sweep](prelab/verification/swing_summary.csv).

| Time-domain swing and clipping | Coherent spectrum and harmonic amplitudes |
| :--- | :--- |
| ![Time-domain swing and clipping](prelab/figures/verified_swing.png) | ![Coherent spectrum and harmonic amplitudes](prelab/figures/verified_fft.png) |

## Bench report

The experimental report gives three current estimates from voltage drops. The photos are grouped by their original labels. The 220 Ω drop samples the input emitter branch, so the two cascode currents should be compared with the measurement uncertainty in mind.

| Report label | Recorded drop | Current estimate |
| :--- | :--- | ---: |
| Q1 | 4.0 V across 10 kΩ | 0.40 mA |
| Q2 | 104 mV across 220 Ω | 0.47 mA |
| Q3 | About 1.3 V across 1.8 kΩ | About 0.74 mA |

Rounding the third drop to 1.30 V gives 0.72 mA. The more precise reading of about 1.33 V gives 0.74 mA.

| Q1 · resistor drop | Q2 · resistor drop | Q3 · resistor drop |
| :--- | :--- | :--- |
| ![Q1 · resistor drop](report/photos/q1-collector-drop.jpg) | ![Q2 · resistor drop](report/photos/q2-collector-drop.jpg) | ![Q3 · resistor drop](report/photos/q3-collector-drop.jpg) |

| Q1 · VCE | Q2 · VCE | Q3 · VCE |
| :--- | :--- | :--- |
| ![Q1 · VCE](report/photos/q1-vce.jpg) | ![Q2 · VCE](report/photos/q2-vce.jpg) | ![Q3 · VCE](report/photos/q3-vce.jpg) |

### Stage gain and whole-circuit gain

The first pair gives 2.2 V / 0.05 V ≈ 44 V/V in magnitude. The nearly equal input and output amplitudes of Q3 illustrate the follower action. The report lists 3 V, 0.15 mV and a total gain near 200. Those values conflict. The stated voltages imply 20,000 V/V, while 200 V/V would require a 15 mV input. Check channel attenuation and the source units before using that result.

| Q1 and Q2 · cascode | Q3 · follower | Full amplifier |
| :--- | :--- | :--- |
| ![Q1 and Q2 · cascode](report/photos/gain-q1-q2.jpg) | ![Q3 · follower](report/photos/gain-q3.jpg) | ![Full amplifier](report/photos/gain.jpg) |

### Port resistance and usable output range

The 1.8 kΩ series input test gives roughly 4 kΩ. With the AC input grounded, a 10 kΩ test resistor at the output gives roughly 30/7 kΩ, or 4.29 kΩ. The report describes a symmetric swing above 4.5 V. Its amplitude convention and visual clipping threshold should be checked before comparison with the simulated peak excursion.

| Input-divider test | Output injection · first reading | Output injection · second reading |
| :--- | :--- | :--- |
| ![Input-divider test](report/photos/rin.jpg) | ![Output injection · first reading](report/photos/rout-1.jpg) | ![Output injection · second reading](report/photos/rout-2.jpg) |

![Output swing test as the drive is increased](report/photos/swing.jpg)

*Output swing test as the drive is increased*

<details>
<summary>Handout figures · reference examples and component selection</summary>

| Introductory amplifier | Example AC setup |
| :--- | :--- |
| ![Introductory amplifier](docs/figures/handout-55.png) | ![Example AC setup](docs/figures/handout-105.png) |

| Example gain response | Example input characteristic |
| :--- | :--- |
| ![Example gain response](docs/figures/handout-106.png) | ![Example input characteristic](docs/figures/handout-115.png) |

| Output test source | Output-port response |
| :--- | :--- |
| ![Output test source](docs/figures/handout-122.png) | ![Output-port response](docs/figures/handout-123.png) |

| Example spectrum | Assigned Figure 8 circuit |
| :--- | :--- |
| ![Example spectrum](docs/figures/handout-132.png) | ![Assigned Figure 8 circuit](docs/figures/handout-180.png) |

![Preferred resistor values supplied with the assignment](docs/figures/handout-181.png)

*Preferred resistor values supplied with the assignment*

</details>

## Reproduction

The [LTspice folder](prelab/ltspice) includes seven schematic and netlist pairs, the shared [circuit](prelab/ltspice/circuit.inc), the [transistor model](prelab/ltspice/models.lib) and a separate folder for earlier layouts. Keep these files together. Run 01 through 07 in order, then inspect the error log for measured quantities.

From the [pre-lab directory](prelab), run `python code/validate_asc.py` to compare each schematic against the common circuit. All seven supplied test circuits passed this check. [theory.py](prelab/code/theory.py) evaluates the analytical model. [verify_ngspice.py](prelab/code/verify_ngspice.py) and [analyze_results.py](prelab/code/analyze_results.py) cover numerical runs and plots. Use the supplied [requirements](prelab/requirements.txt) and an ngspice installation for regeneration.

The [illustrated source](prelab/report-final.tex) references the extracted LTspice images. The [bench report source](report/report.tex) references the individual photos. Compile each twice with XeLaTeX from its own directory.

See the [measurement status table](MEASUREMENTS.md) for LTspice commands that returned no scalar result. The original logs and waveforms are retained for comparison. The tables above identify which readings came from other analyses.

## Simulation data

The [data directory](data) contains 28 files in lossless archives. From the repository root, use Python 3.9 or later.

```bash
python restore.py --check
python restore.py
```

The first command verifies the archives against the [SHA-256 manifest](data/extracted.sha256) in memory. The second restores the files beside their matching circuits or numerical results. It stops before overwriting a different local file. Open a restored `.raw` in LTspice and select a node or branch current. The companion `.op.raw` records the operating point.

The PDFs retain the Persian explanations. The galleries include the original captures and figures extracted from the documents. Publication copies omit student numbers and personal file paths. The lab handout credits Abolfazl Rajaiyan and Soheil Moradi.
