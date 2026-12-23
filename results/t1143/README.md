# T1143 · Independent recount of T1007

**Supported.** Rebuilt from T1007's README and plan, with my own code, every
exact count and every draw-free and draw-based value matches. Under T442's
reader convention 60 of 60 checks pass. Under my own default for one unstated
step (apostrophes), 59 of 60 pass; the one miss is a full-sample cell count in
ZL3b (797 against 798) caused by three lines. No informative count, X, p or
cutoff moves.

| Item | ZL3b T1007 | ZL3b mine | IT2a T1007 | IT2a mine |
|---|---:|---:|---:|---:|
| Pages / cells (full) | 162 / 798 | 162 / 798 | 162 / 815 | 162 / 815 |
| Lines top / mid / bottom (full) | 831 / 1,904 / 831 | same | 831 / 1,903 / 831 | same |
| Informative pages / cells / lines | 33 / 42 / 614 | same | 25 / 29 / 309 | same |
| Marked lines, informative | 56 | 56 | 37 | 37 |
| Outer observed X | 35 | 35 | 23 | 23 |
| Cutoff | 33 | 33 | 23 | 23 |
| Expected outer (exact) | 25.91 | 25.905193 | 17.42 | 17.424677 |
| Upper p (exact) | .00666 | .006659985 | .03482 | .034824109 |
| Null size at cutoff | .02888 | .028877398 | .03482 | .034824109 |
| Power at 3x odds | .97046 | .970457621 | .89316 | .893159377 |

Draw-based (Random(1143), 200,000 within-stratum shuffles): ZL3b expected
25.9053 ± .0078, p .00695 ± .00019; IT2a expected 17.4208 ± .0063, p .03482 ±
.00041. T1007's printed values sit within 3 standard errors of each, and my
exact values sit within 3 standard errors of my own draws.

IT2a's p is .03482, below .05. Its X of 23 equals the cutoff. P(X ≥ 22) is
.0726, above .05. One fewer outer flag at fixed margins puts it on the other
side, as T1007 says. This did not enter the verdict.

Exploratory extra: SHA-256 of the sorted tuples ((page, band, end), a, b, d) over
all cells reproduces both pilot digests in T1007's plan
([pilot_digest.csv](pilot_digest.csv)). So the cell tables agree cell by cell,
not only in totals.

## Controls

[controls.csv](controls.csv): C1 (56 placements of 3 marked lines on a 9-record
page with one empty record, and reversed) passed. C2 (convolution against
exhaustive enumeration, 200 random cell sets) passed. C3 (quarter changed to
floor(n/3)) moves X from 35 to 37 (ZL3b) and 23 to 25 (IT2a), so the pipeline
does see a misplaced quarter. All passed before scoring.

## Unstated steps

The plan names T442's reader without describing it. Length depends only on the
unit total, so word splitting cannot change any count. Only the unit
definition, the P-record test and the empty test can. Sensitivity runs are in
[unstated_sensitivity.csv](unstated_sensitivity.csv).

| Step | My default | T442's convention (used for the verdict) | Effect |
|---|---|---|---|
| Apostrophe | not a unit | a unit | ZL3b full cells 797 against 798; lines ivtff/ZL3b-n.txt:1187, :2152, :4832 each fall one length band higher when the apostrophe counts. No informative change |
| Glyph units cth ckh cph cfh ch sh | one unit per letter | one unit per letter | If each were one unit: ZL3b X 33, cutoff 32, p .0138; IT2a cutoff 21, expected 15.42, p .0061. The plan says only "native units" |
| High code `@NNN;` | one unit | one unit | stated in the plan; three units would give ZL3b X 34, cutoff 32, p .0097 |
| `[a:b]` | first | first | stated; the second alternative would give ZL3b 85 marked lines, X 41, expected 34.79, cutoff 42, p .0759, a different call |
| `{..}` | letters kept | letters kept | stated; `[{c'}:s]` at ZL3b:1187 shows nesting is needed |
| Commas, `<->`, `<~>` | split | split | no effect on any count |
| "P record" | locus type starting P (P0, Pb, Pc, Pt, P1) | `[A-Z]\w?` after one marker | same lines, 3,566 and 3,565 |
| Empty record | zero units | zero units | no effect found |
| Cutoff | smallest x with P(X ≥ x) ≤ .05 | n/a | matches T1007 |
| fRos and `f67r1`-style pages | dropped by the page rule | page regex `f\d+[rv]\d?` | no effect, the plan's own filter applies |
| Gate draws | not replayed | n/a | `Random(1007)` to integer draws is unstated; the 200-draw call counts were not checked |

Plan defects, not failures: the apostrophe and the digraph unit rule are not
stated. The digraph reading would move both ZL3b and IT2a numbers, so the plan
should say "one unit per EVA character".

## Order of work

[plan.md](plan.md) with its hash ([plan.sha256](plan.sha256)) was written before
any count. Disclosure: T1007's README and the heads of its CSVs were visible
when I wrote it, so the targets were known; no T1007 script was read before
the first count. T442's reader was read after the first count, which gave the
apostrophe difference. Two full replays of all outputs are byte-identical.

Files: [checks.csv](checks.csv) (T442 convention, 0 failures),
[checks_own.csv](checks_own.csv) (my default, 1 failure with file:line),
[counts.csv](counts.csv), [counts_own.csv](counts_own.csv),
[cellrows.csv](cellrows.csv), [cellrows_own.csv](cellrows_own.csv),
[unstated_diff_lines.csv](unstated_diff_lines.csv).

```sh
cd ~/v/vr
S=~/w746/scripts; DL=~/w746/dl; OUT=~/w746/results/t1143
for c in t442 own; do nice -n 10 python3 -I -B $S/t1143_recount.py $DL $OUT $c; done
nice -n 10 python3 -I -B $S/t1143_unstated.py $DL $OUT
nice -n 10 python3 -I -B $S/t1143_digest.py $DL $OUT
```
