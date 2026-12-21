## T372: square table in Turkish, judged on three fresh control tables

T362 table and solver (two sides, order 4); each solve = 8 parts x 4 restarts x 8,000,000 moves, best part kept.

| Table | Letters (best part) | Real | Shuffled | Gain | Decoded start |
|---|---:|---:|---:|---:|---|
| a | 11% | -1.997 | -2.014 | +0.017 | `calanacacananacacacayacacacaralayasacacı` |
| b | 97% | -2.172 | -2.036 | -0.135 | `baslangıctatanrıgoguveyeriyarattıyerbost` |
| c | 97% | -2.109 | -2.035 | -0.074 | `baslangıctatanrıgoguveyeriyarattieerbost` |

| Layout | Voynich real | Fit gap | Gain | Share | Decoded start |
|---|---:|---:|---:|---:|---|
| A | -3.793 | 1.653 | +0.145 | none | `.cmiisi.nen.n.irinor.liesirrc.nii.niniai.syeesmnni` |
| B | -3.252 | 1.111 | +0.174 | none | `.a.roaa..a.aalc..a.a.a.acabana.andaaci.a.aecavanel` |

- Rule, fixed before the run: control-failed if fewer than 2 of 3 tables read >= 60%; candidate if a layout reaches share >= 0.5 (mean control gain > 0.05) and its best real score is within 0.3 per letter of the readable tables' mean; else refuted.
- Verdict: refuted: no layout reads as Turkish near the controls' fit with share >= 0.5
