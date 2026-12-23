# T1264: recount of T719 (item 2's halves by hand)

## Verdict: supported, with two gate passes near the line

Judged under the reviewed code's conventions, with this recount's own random draws.

| Checks | Count | Passed |
|---|---:|---:|
| exact values (lines, pages, junctions, words, O, E, O/E) | 84 | 84 |
| draw-based values and bounds (z, bars, plant counts, bootstrap) | 282 | 282 |
| calls (present, testable, verdict headings, file equality) | 85 | 81 |

All six verdict headings in `t719.md` come out the same. All rows are in `checks.csv`.

## The 4 calls that differ

`plan.md` judges exact and draw-based values, so these do not fail the hypothesis. They do limit it.

All 4 are "testable" read as "untestable", at `results/t719/t719.md` lines 24, 34 (ZL3b hand 2) and 77, 87 (IT2a hand 1). The recount calls a hand testable when its mean plant count is at least 16. That rule was in the check script committed before phase B (ffe963e9).

Same-glyph plants found, of 20:

| Reading, hand | T719 | Recount mean | SE | Redraws of 20 bases reaching 16 |
|---|---:|---:|---:|---:|
| ZL3b 1 | 20 | 19.3 | 1.0 | 99% |
| ZL3b 2 | 17 | 15.7 | 3.2 | 61% |
| ZL3b 3 | 17 | 16.4 | 2.8 | 66% |
| IT2a 1 | 19 | 15.9 | 3.0 | 66% |
| IT2a 2 | 9 | 10.9 | 3.5 | 8% |
| IT2a 3 | 15 | 11.0 | 2.5 | 4% |

- "All three ZL hands pass both gates" holds for about 40% of redraws, treating the hands as independent.
- The ZL "shared" verdict needs hand 1 and one of hands 2 or 3, about 86% of redraws.
- The recount's own first 20 bases give 15 for ZL3b hand 2 (untestable) and 16 for IT2a hand 1 (testable).
- Every hand's same-glyph z is past its bar in the recount. Only the gate is unstable.
- The count tolerance (3 SE, 8 to 11 of 20 for the near hands) is wide, so the count check has little power.

## Unstated steps

`t719/plan.md` points to code for these or leaves them out. Each was put back to phase A's reading, one at a time. ZL3b hands 1, 2, 3; both readings and every measure are in `unstated.csv`.

| Step in T719's code | Main effect on | T719's way | Phase A's way |
|---|---|---|---|
| `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` are one glyph | same-glyph O | 185, 182, 236 | 237, 199, 250 |
| words with `?`, `@` or `'` are dropped | junctions | 8970, 9546, 9793 | 9059, 9597, 9834 |
| four places in line, not three | MI z | 31, 61, 73 | 43, 80, 92 |
| only the second word of a pair is permuted | MI z | 31, 61, 73 | 57, 105, 120 |
| `@` locus also starts a paragraph | nothing | | |
| bootstrap ends are order statistics | nothing (under 0.0001) | | |

## Text notes

1. `findings.csv:832` says IT2a item 2 is "undecided". `results/t719/t719.md:83` says "untestable".
2. `findings.csv:832` calls hand 3's O/E "weaker". That is a point difference. All three ZL3b bootstrap intervals include 0 (`t719.md:51-53`).
3. Neither `t719.md:41` nor `plan.md` says the bootstrap null changed after scoring (`order.txt`, `superseded/`). The old ZL3b "3 minus 1 and 2 pooled" was +0.116 (+0.006 to +0.219). The corrected one is +0.091 (-0.025 to +0.198). The recount agrees with the corrected one.

Not checked: F831's "rerun here: ZL hand scores identical", which is a rerun of T719's own scripts.

The 292 values printed in `t719.md` and in the plan's calibration table match T719's JSON.

## Independence

Phase A (`phaseA/`) used the recount's own parse and was pushed before any T719 or T690 script, JSON or log was opened. The runner held no memory of their code. Under that parse 162 of 400 checks failed (`phaseA/checks.csv`). The z gaps come mainly from its null and place classes, the O and E gaps from reading `ch` and `sh` as two glyphs.

Run on a Mac mini with python3.14, not the surface-laptop-4 and Python 3.10 the issue names.

## Commands

From the worktree root. All exit 0. A second run of each gave byte-identical files (`diff -r`, `cmp`).

```
sh scripts/t1264_run.sh results/t1264/phaseA t1264_recount.py
sh scripts/t1264_run.sh results/t1264/phaseB t1264_phaseb.py
nice -n 10 python3.14 -I -B scripts/t1264_check.py results/t1264/phaseB results/t1264/checks.csv
nice -n 10 python3.14 -I -B scripts/t1264_unstated.py results/t1264/unstated.csv
```
