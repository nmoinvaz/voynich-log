# T1635 control

GC2a Currier A, 1,385 lines, 3 classes, 10,000 within-line shuffles (seed 1635). No observed D of A is computed.

Null Q: mean 3.00, 95th percentile 7.81, 99th 11.44, max 25.39.

**Gate: control-failed.**

| Arm | Copies with p below .01 | Bar | Lowest Q | Median Q | Highest Q |
|---|---:|---|---:|---:|---:|
| planted | 16 of 20 | 18 or more | 7.56 | 22.78 | 45.57 |
| unplanted | 0 of 20 | 1 or fewer | 0.62 | 2.59 | 10.35 |

| Class | Null sd | Planted D (B's) | Strength | Mean D, 200 calibration copies | Mean D, 20 planted copies |
|---|---:|---:|---:|---:|---:|
| `ch/sh` | 0.0153 | +0.0636 | +0.2622 | +0.0636 | +0.0629 |
| `a/o` | 0.0205 | +0.0224 | +0.1567 | +0.0224 | +0.0231 |
| `l/r` | 0.0140 | -0.0011 | -0.0267 | -0.0011 | -0.0040 |
