# LTspice measurement status

The following measurement commands returned no scalar result in the recorded LTspice logs. The waveforms remain available in [data](data). A missing value does not imply a zero reading. See the [experiment overview](README.md) for the numerical comparisons.

| Run log | Failed measures | Names |
| :--- | ---: | :--- |
| [02_transient.log](prelab/ltspice/02_transient.log) | 3 | `Vin_pp`, `Vout_pp`, `Gain_time` |
| [05_swing.log](prelab/ltspice/05_swing.log) | 5 | `Vout_max`, `Vout_min`, `Vout_pp`, `VCE4_min`, `VCB4_min` |
