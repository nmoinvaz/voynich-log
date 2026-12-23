# T1434 · Which first glyphs repeat on the next line?

**Recount supported.** All 66 deciding checks pass with the reconstructed
historical reader. No failing rows. The exploratory F141 call of general
avoidance holds under both readers. Every qualifying start in A and
all except s in B repeat at most .8 times as often as expected. No
single glyph accounts for more than half the missing pairs.

| Group | At or below .8 | Largest share | Glyph | Missing pairs for that glyph |
|---|---:|---:|---|---:|
| A | 3/3 | 34.94% | o | 39.285 |
| B | 5/6 | 28.62% | q | 43.005 |

A's o has the largest **within-group share**. B's q has a larger
absolute deficit. Each share uses its own group's sum of positive
deficits. This is a description of adjacent lines, with no inference
about the function of any glyph.

## Historical and committed readers

The logged reader deleted braced spans. T155 changed it to retain
the letters (tasks.csv:156, findings.csv:153). The first checked-in
version already includes the change (results/t792/README.md:3,
results/t792/prefix_findings.csv:142, scripts/vx.py:37). I reconstructed
the earlier rule for judgment as specified in #1037. Every historical
cell rounds to its printed value.

| Group | Glyph | Historical observed | Expected | Ratio | Share | Committed observed | Expected | Ratio | Share |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | o | 5 | 44.285 | .113 | 34.94% | 4 | 43.125 | .093 | 34.56% |
| A | y | 22 | 34.675 | .634 | 11.27% | 21 | 34.505 | .609 | 11.93% |
| A | d | 18 | 33.320 | .540 | 13.63% | 18 | 32.970 | .546 | 13.22% |
| A | all | 70 | 177.385 | .395 | 100% | 68 | 176.210 | .386 | 100% |
| B | y | 40 | 60.450 | .662 | 13.61% | 39 | 60.170 | .648 | 14.62% |
| B | d | 35 | 59.130 | .592 | 16.06% | 36 | 59.230 | .608 | 16.04% |
| B | q | 16 | 59.005 | .271 | 28.62% | 22 | 61.150 | .360 | 27.03% |
| B | s | 52 | 56.500 | .920 | 3.00% | 52 | 56.200 | .925 | 2.90% |
| B | p | 8 | 35.465 | .226 | 18.28% | 8 | 35.785 | .224 | 19.19% |
| B | o | 19 | 35.280 | .539 | 10.84% | 19 | 34.720 | .547 | 10.85% |
| B | all | 193 | 343.250 | .562 | 100% | 199 | 343.825 | .579 | 100% |

[Checks](checks.csv) uses unrounded values. Shares and their tolerances
are in percentage points. The committed reader falls outside tolerance
on 12 entries including repeats. Observed counts differ for A o, y
and all, and B y, d, q and all. Ratios differ beyond tolerance for A o,
B q and B all, plus the F141 repeats of A o and B q.
[Changed pairs](changed_pairs.csv) lists each affected adjacency.
For instance, retention loses the o match at f8r.13–14 and adds four
q matches in the run from f84v.8 through f84v.12.

## Method and checks

I wrote neither T142 nor T143. The [plan](plan.md) was pushed at
`9af1d642`, with toy checks committed at `30bd7885` before scoring.
I committed the [blind counts](blind/summary.csv) at `58c0dd23`
before opening the original code or its imports. The blind pass
retained brace letters, used all pages and shuffled with seed 1434.
Its observed totals match the committed reader. [Pools](pools.csv)
shows that the minimum page length changes neither sample.

The original used 200 draws in each group (scripts/t142_143.py:26–28).
I independently sampled the page starts in the same order with the
same seed. The prescribed tolerances in [checks.csv](checks.csv) use
the two-run formula in the plan. Means use sample standard errors,
ratios use the derivative of observed over expected and shares use
a leave-one-draw-out jackknife with the full denominator recomputed.
The all share is fixed by normalization. No printed simulated share
requires the boundary correction.

For an independent check, a glyph appearing k times among n lines on
one page has probability k(k−1)/(n(n−1)) of filling an adjacent pair.
Multiplication by n−1 gives k(k−1)/n expected matches. Summing over
pages gives the [analytic column](summary.csv). It selects the same
qualifiers and gives the same general call in both readings. Every
printed historical shuffle mean is within 1.53 simulation standard
errors of the analytic expectation. [Draws](draws.csv) records all
permutation counts including the total for each draw.

## Unstated steps and effects

[Machine-readable audit](unstated.csv). Values refer to the historical
reader unless specified otherwise.

| Step | Rule | Effect | Source |
|---|---|---|---|
| Input | Use the page stream from the shared reader. The other loader in the same script supplies T142. | T143 uses A and B separately with the numeric panel suffix retained. | scripts/t142_143.py:18–19 and scripts/mx.py:142–155 |
| Line eligibility | Retain nonempty P loci. Choose the first alternative. Separate words at dots, commas and drawing gaps. Strip tags and drop tokens outside lowercase letters. | The first surviving word supplies the start even if earlier material was rejected. | scripts/vx.py:27–41 |
| Brace contents | Delete braced spans for the historical reading. Keep the letters for the committed reading. | Retention removes one B line and changes ten matching adjacencies across the two readings. | tasks.csv:156 and findings.csv:153 and scripts/vx.py:37 |
| Glyph units | Read cth ckh cph cfh ch sh before single letters. | Compound starts count separately. A ch and sh contribute to totals below the reporting cutoff. | scripts/vx.py:74–75 and scripts/song_check.py:22 |
| Page filter | Preserve panel and line order and require at least four surviving lines per page. | No page drops with either loader. | scripts/mx.py:179–189 and scripts/t142_143.py:19 |
| Adjacency | Count every consecutive pair within a page across paragraph starts. Overlap is allowed. | A run of five equal starts contributes four pairs, as at f84v.8 through f84v.12 with retention. | scripts/t142_143.py:20–25 |
| Permutation | Restart seed 8 in each group. Sample every page at full length without replacement from the original order on each of 200 draws. T127 defaults to seed 7. | The null preserves page composition and allows exact reproduction of the printed means. | scripts/t142_143.py:26–28 and scripts/t127_129_092.py:9–16 |
| Totals | Accumulate matches by glyph, including zero draws. Sum across all glyphs for the total ratio. | Below-cutoff starts contribute to the all rows. The total ratio is observed total divided by expected total. | scripts/t142_143.py:27–32 |
| Missing pairs | Clip each expected minus observed deficit at zero and divide by their sum over all glyphs. | A has a positive deficit sum of 112.44 versus a net of 107.385. B has 150.25 by either definition. | scripts/t142_143.py:28–32 |
| Reporting | Apply the cutoff to the unrounded shuffle mean. Rank by expected count. Use unrounded ratios and shares for the task rules. | B t at 29.04 stays outside. B s alone exceeds the ratio bar among qualifiers. Neither group is concentrated. | scripts/t142_143.py:29–32 and tasks.csv:144 |

## Text slips

No numerical slips in results/t142_143.md:16–30 or findings.csv:142
under the historical rule. The earlier-results paragraph of #1037
cites F125 for T127. The correct reference is F124 (tasks.csv:128,
findings.csv:125). F125 belongs to T128 (findings.csv:126).
The T143 report leaves the positive-deficit denominator implicit.

## Reproduction

Base `adeeeeb091f19f1c4f587d296be074bb47369256`.
Input `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
From the worktree root use a 3.10 interpreter in `PY`, standard
library only, one process at niceness 10. All three verification
runs exited 0 and mutations exited 1. Two serial reruns reproduced
all seven generated CSVs byte for byte. The source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1434_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1434/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1434_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1434_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1434_checks.py "$data" "$out"
    diff -r results/t1434/blind "$out/blind"
    for file in changed_pairs checks draws pools summary
    do
        cmp "results/t1434/$file.csv" "$out/$file.csv"
    done
done
```
