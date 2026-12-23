# T1633 control

GC2a, 12 classes, 10,000 within-line shuffles (seed 1633). Smallest reachable p 0.00010, bar .01. No observed D is computed.

Null Q: mean 12.00, 95th percentile 22.06, 99th 28.05, max 48.00.

**Gate: passes.**

| Arm | Copies with p below .01 | Bar | Lowest Q | Median Q | Highest Q |
|---|---:|---|---:|---:|---:|
| planted | 19 of 20 | 18 or more | 27.65 | 105.36 | 161.03 |
| unplanted | 0 of 20 | 1 or fewer | 4.11 | 10.65 | 21.93 |
| planted at T1619 p | 19 of 20 | not deciding | 26.13 | 101.49 | 150.10 |

Planted size per class. `Signed D` is the mean of the planted sign times D, target +.030.

| Class | Null sd | Move p, T1619 | Move p, joint | Signed D, 200 calibration copies | Signed D, 20 planted copies |
|---|---:|---:|---:|---:|---:|
| `a/o` | 0.0093 | 0.1192 | 0.1213 | +0.0300 | +0.0285 |
| `ch/d` | 0.0155 | 0.1204 | 0.1408 | +0.0300 | +0.0260 |
| `ch/k` | 0.0184 | 0.1193 | 0.1263 | +0.0300 | +0.0420 |
| `ckh/d` | 0.0213 | 0.1212 | 0.1387 | +0.0300 | +0.0164 |
| `cth/d` | 0.0188 | 0.1290 | 0.1373 | +0.0300 | +0.0319 |
| `d/e` | 0.0100 | 0.1196 | 0.1307 | +0.0300 | +0.0354 |
| `d/k` | 0.0148 | 0.1197 | 0.1106 | +0.0300 | +0.0191 |
| `e/o` | 0.0193 | 0.1244 | 0.1157 | +0.0300 | +0.0204 |
| `k/sh` | 0.0205 | 0.1167 | 0.1334 | +0.0300 | +0.0295 |
| `l/o` | 0.0182 | 0.1276 | 0.1240 | +0.0300 | +0.0258 |
| `l/r` | 0.0071 | 0.1149 | 0.1119 | +0.0300 | +0.0319 |
| `o/y` | 0.0137 | 0.1232 | 0.1227 | +0.0300 | +0.0326 |
