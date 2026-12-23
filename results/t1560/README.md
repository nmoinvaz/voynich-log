# T1560: independent recount of T236

**Verdict: supported.** T236's values, both failed control gates and its control-failed call reproduce.

All 90 rows of checks.csv pass, 12 of them deciding. Under the reviewed code's conventions the
rebuild gives every type count and D in results/t236.md, and all 40 p values exactly.

## Deciding values

Stage 1 is my own parse, committed before reading any reviewed code. The recount column follows the
code's conventions.

| Value | T236 | Recount | Stage 1 |
|---|---:|---:|---:|
| Jump control M1 A | +0.7 | +0.70 | not built |
| Jump control M1 B | -0.8 | -0.78 | not built |
| Timm M2 A | -2.1 | -2.10 | -1.65 |
| Timm M2 B | -0.5 | -0.54 | -2.62 |
| Voynich A M1 | +1.2 | +1.24 | +1.48 |
| Voynich A M2 | -3.9 | -3.88 | -3.20 |
| Voynich A M2 p | 0.073 | 0.072 | 0.131 |
| Voynich B M1 | -4.0 | -4.00 | -3.99 |
| Voynich B M1 p | 0.004 | 0.005 | 0.004 |
| Voynich B M2 | -2.5 | -2.55 | -1.84 |
| Pliny B M1 | -2.3 | -2.35 | -3.20 |
| Smooth window B M1 | -2.4 | -2.40 | not built |

The recount column draws its p values with my own seed. With the code's seed they are exact.

| Gate | Outcome |
|---|---|
| Jump control shows M1 (D > 0, p < .01, 2 points over negatives) | fails in A and B |
| Jump control, loose reading (D > 0) | A passes, B fails |
| Timm shows M2, either reading | fails in A and B |
| Voynich effect in both languages (M1, M1b or M2) | none |
| Call | control-failed |

## Caveats

1. **The jump gate under "needed positive" rests on one seed.** F234 words the gate that way. Over 20
   other generator seeds, M1 is positive in A 17 times, in B 14 times, and in both 12 times. Mean B
   is +0.8 (SD 1.3) against T236's -0.8. Under the full bar it passes in both languages in no seed.
   The call does not depend on it: Timm is a fixed text and fails M2 by itself.
2. **The smooth window does not stay quiet on B M1 across seeds.** It gives p < .01 in 8 of 20
   seeds, mean -3.0 points. Seed 7 gives -2.4 (p .057).
3. **Likely cause, exploratory.** The share of B tokens on a paragraph's first line is 13.9% in the
   first half of the text and 27.5% in the second. Later uses sit later, so first minus later leans
   negative. Relabeling the three uses does not allow for that. A shows no such rise (18.1%, 15.7%).
4. **Some exact ties are missed.** `scripts/t236_intro.py:67` compares raw floats. Two printed p
   values are low: smooth window A M2 .461 (.509 with ties counted) and Pliny B M1b .135 (.149).
   Neither is near .01 or deciding.

## Text slip

`findings.csv:235` (F234) says "no Voynich difference exceeds the negative controls by the 2-point
bar". Compared by size, as its own example is, A M2 -3.9 exceeds the controls (+0.5, +1.0) by 2.9
points. It is still no effect, at p .07. It should say that no difference passes both p < .01 and the
2-point bar. Read signed, the sentence holds. It is outside the hypothesis and does not decide.

## Unstated steps

unstated.csv lists each step the report and task rows leave open, with the code line, the other
choice and its effect. Ten steps were switched one at a time. None changes the Timm gate, the full-bar
jump gate or the call.

| Step | Code convention | Largest effect of the other choice |
|---|---|---|
| Braces | letters kept | jump D > 0 passes in both (A +1.7, B +0.1) |
| Glyphs | ch, sh and benched gallows are one glyph | jump M1 A +0.7 to -0.7, B -0.8 to +1.7 |
| Tokens not all a-z | dropped | jump M1 A +0.7 to -1.0, B -0.8 to +1.6 |
| `<~>` | joins words | jump M1 A +0.7 to -2.5, B -0.8 to +1.3 |
| `@` locus | starts a paragraph | jump M1 B -0.8 to -1.7 |
| Folio names | fRos left out | jump M1 A +0.7 to +3.0 |
| Jump sigma | 0.5 (smooth window: 2) | jump M1 A +2.4, B -3.5 |
| Wrapping | by glyph width | Timm M2 B -0.5 to -0.8 |
| M3 edge ratio | Voynich's, for every text | none on M1 or M2 |
| Pliny parser | runs of a-z | none on the rows above |

The jump control differs from the smooth window in two ways, its clock and its sigma. The report
states neither value. Its window moves 0.021 tables per paragraph in A and 0.010 in B, as F234 says.

## Independence

- Before the stage 1 commit (93f4dc17) I read only the sources plan.md lists.
- This session holds no memory of T236's code. The coordinator records that this runner earlier read
  `vx`, `mx`, `scorecard`, `zl_lines` and other scripts. T236 imports those four, plus
  `codebook_models`, `t223_solver3`, `t231_naibbe_hybrid` and `t234_window_hybrid`.
- Stage 2 imports none of them. It rebuilds the loaders and the generator in scripts/t1560_stage2.py.
- The values match under the brace-keeping loader, so no logged-era loader was needed.

## Commands

Run from the repository root on a Mac mini, Python 3.14.10, standard library only, one process.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1560_stage1.py results/t1560/stage1.json` | 0 |
| the same into `<scratch>`, then `cmp` | 0, identical |
| `nice -n 10 python3.14 -I -B scripts/t1560_stage2.py results/t1560` | 0 |
| the same into `<scratch>`, then `cmp` of checks.csv, unstated.csv, stage2.json | 0, identical |

One earlier stage 2 run exited 1. The other-parser Pliny switch let Greek letters reach the cipher
tables. The plaintext is now limited to a-z, which changes nothing under the code's parser.

Data: `~/Source/voynich-log/dl` and the research archive `~/Source/voynich-research`. The archive's
ZL3b-n.txt is identical to dl/ivtff's.
