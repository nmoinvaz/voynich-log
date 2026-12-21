## T372: square table in Polish, judged on three fresh control tables

T362 table and solver (two sides, order 4); each solve = 8 parts x 4 restarts x 8,000,000 moves, best part kept.

| Table | Letters (best part) | Real | Shuffled | Gain | Decoded start |
|---|---:|---:|---:|---:|---|
| a | 96% | -2.121 | -2.678 | +0.557 | `napoczatcustuuorzylbognieboiziemieaziemi` |
| b | 95% | -2.098 | -2.676 | +0.578 | `napoczatcustuuorzylbognieboiziemieaziemi` |
| c | 98% | -2.007 | -2.680 | +0.672 | `napoczatcustuuorzylbognieboiziemieaziemi` |

| Layout | Voynich real | Fit gap | Gain | Share | Decoded start |
|---|---:|---:|---:|---:|---|
| A | -3.192 | 1.116 | +0.059 | 0.10 | `.llcese.cuc.c.osucai.czasoscu.cze.czcziu.supasleco` |
| B | -3.064 | 0.989 | +0.067 | 0.11 | `.i.aiii..i.izau..i.i.i.iuuausi.ueoicuz.u.iimieneic` |

- Rule, fixed before the run: control-failed if fewer than 2 of 3 tables read >= 60%; candidate if a layout reaches share >= 0.5 (mean control gain > 0.05) and its best real score is within 0.3 per letter of the readable tables' mean; else refuted.
- Verdict: refuted: no layout reads as Polish near the controls' fit with share >= 0.5
