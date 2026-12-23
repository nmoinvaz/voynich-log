# T1443 · B second-word one-offs and shared endings

**Recount supported.** All 29 deciding rows match, including every
printed digit. No failing rows. T208 remains **control-failed** under
its original convention. The seeded plant misses the required p < .01.
The manuscript comparison is descriptive only.

| Set | Words | Equal pairs | All pairs | Rate | Reference mean | Tail hits | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Planted as implemented | 74 | 307 | 2701 | .1137 | .0769 | 21 | .022 |
| Second-word one-offs | 74 | 161 | 2701 | .0596 | .0769 | 903 | .903 |
| Literal suffix, post hoc | 74 | 505 | 2701 | .1870 | .0769 | 0 | .001 |

## Why the control is sensitive to spelling

The source writes the two units `("e", "dy")` into the final two
positions of a selected word (scripts/t206_208.py:144). The manuscript
reader treats `edy` as three glyphs, `("e", "d", "y")`
(scripts/song_check.py:22). The statistic examines only the last two
units. The synthetic unit `dy` never occurs as a unit in the input.

As a **post-hoc diagnostic**, I kept the same selected indices and
reference draws and replaced the final three glyphs with the literal
ending. Nine unselected words already end in `("d", "y")`. Each of
the 22 selected words now matches those nine. The resulting 198 extra
pairs account for the entire difference. This variant passes the gate.
It does not change the registered recount verdict.

## Text slips and scope

* results/t207_208.md:17 says the reference uses the same lengths.
  The target at f114r.39, slot 2, has length 12 with no matching
  reference. The code skips it only on the reference side
  (scripts/t206_208.py:141). Each reference draw contains 73 words.
  The observed and planted sets each retain 74.
* results/t207_208.md:22 and findings.csv:360 describe a planted
  `-edy` ending. The implementation uses the synthetic two-unit
  representation above. The nominal 30% is rounded down.
* findings.csv:360 attributes failure to too few words. One seeded
  control failure does not establish the power of this test. Its
  outcome changes with the suffix representation alone.
* No numeric slips were found under the reviewed rules. No word
  meanings or identities were assessed.

## Independent reconstruction

I did not write T208. I pushed the [plan](plan.md) at `cf164fc0`
and committed the toy checks at `623aabbe` before scoring. The
[blind pass](blind/summary.csv) was committed at `234ab59e` before
opening the source or its dependencies. The reviewed calculation
uses only local recount helpers and the standard library.

| Reading | Targets | Reference pool | Draw size | Control rate | Control p | Real rate | Reference mean | Real p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blind | 78 | 415 | 78 | .1765 | .001 | .0683 | .0799 | .771 |
| Reviewed, braces retained | 74 | 380 | 73 | .1137 | .022 | .0596 | .0769 | .903 |
| Reviewed, braces deleted | 73 | 385 | 72 | .1142 | .014 | .0613 | .0767 | .871 |

The blind pass allowed compound p/f glyphs, used a nearest length
for an empty bin, and planted a literal ending with a separate seed.
Its control passed. Both the logged source at `adcdbd15` and the
base retain brace contents. That reading reproduces all targets.
Deletion is a sensitivity check.

[Checks](checks.csv) lists printed values separately with their
sources and tolerances. The nominal planting percentage is a design
constant. For the fixed selected words both pair rates are exact.
The [reference draws](draws.csv) supply the standard error of the
mean and both upper-tail probabilities. Each tolerance for a simulated
quantity adds four standard errors of the difference to half the last
printed unit per plan. Both draw counts are 1000. No deciding p
requires a boundary correction. [Summary](summary.csv) includes
both readers and the separate literal diagnostic.

[Pool counts](pools.csv), [exclusions relative to the blind filter](excluded.csv),
[length bins](lengths.csv) and [target loci](targets.csv) give the
selection audit. Indices in the latter are one-based word slots.
The sampled and changed columns concern the original two-unit plant.

## Unstated steps and effects

[Machine-readable audit](unstated.csv). Counts describe the retained
reading unless indicated otherwise.

| Step | Rule | Effect | Source |
|---|---|---|---|
| B input | Read nonempty P loci on numeric B panels. Keep first alternatives and brace contents. Treat gaps and commas as separators. Retain lowercase words only. | 2466 lines and 22996 words. Brace deletion instead gives 2467 lines and 23039 words. | scripts/t130_133.py:9–21 |
| Paragraphs | Start a paragraph on a page change, @ or `<%>` in retained text. Use all paragraph lengths. | 478 first lines before word selection. No minimum of three lines. | scripts/t156_161.py:12–19 and scripts/t130_133.py:18 |
| Units | Read cth ckh cph cfh ch sh as single glyphs before individual letters. | Lengths and suffixes are in glyphs. The tokenizer reads edy as e d y. | scripts/vx.py:74–75 and scripts/song_check.py:22 |
| One-offs | Count word tuples over all B positions before filtering or choosing slots. Preserve slot indices. | 98 second words and 828 later words are B one-offs before other exclusions. | scripts/t206_208.py:128–130 |
| Line ends | Exclude final words in both sets. A second word needs at least three words on its line. | No unique second word drops here. 167 later one-offs drop. | scripts/t206_208.py:129–130 |
| p/f exclusion | Reject a word in either set if any glyph contains p or f, including cph and cfh. | After simple p/f exclusions the compound rule removes 4 more target and 35 more reference words. Pools fall to 74 and 380. | scripts/t201_205.py:14 and scripts/t206_208.py:129–130 |
| Endpoints | Take the last two glyphs, or the entire word if shorter. Pool across pages. Divide equal unordered index pairs by all unordered index pairs. | No sub-two-glyph candidates here. Duplicate reference selections contribute separate indices. Target denominator 2701. | scripts/t206_208.py:131–134 |
| Matching | Draw independently with replacement in target order from equal-length bins. Omit empty bins only from the reference. | f114r.39 has no 12-glyph match. Every draw has 73 words and 2628 pairs. | scripts/t206_208.py:135–142 |
| Draws | Use seed 208 and 1000 draws. Continue the same random stream for planting. Use the same reference draws for both rows. | The reference mean is identical in both comparisons. The selected indices depend on all previous draws. | scripts/t206_208.py:13,135–145 |
| Plant | Sample floor of 30% without replacement. Replace the final two units with e and dy only when length exceeds two. Do not refilter. | All 22 sampled words change. The new dy unit cannot match an ordinary final y. The unmatched word is selected too. | scripts/t206_208.py:143–144 |
| Tail and gate | Use the inclusive upper tail with one added to hits and draws. The control gate overrides the manuscript comparison. | 21 control hits and 903 observed hits. Neither row has a tie. The control fails. | scripts/t206_208.py:142–146 |

## Reproduction

Base `9420c8e19f4d4b145d0691624d6a02fede6f9ec7`.
Input `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
Run from the worktree root with `PY` pointing to a 3.10 interpreter,
one process at niceness 10. All three verification runs exited 0
and mutations exited 1. Two serial reruns reproduced all ten generated
CSVs byte for byte. The source audit is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1443_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1443/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1443_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1443_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1443_checks.py "$data" "$out"
    diff -r results/t1443/blind "$out/blind"
    for file in checks draws excluded lengths pools summary targets
    do
        cmp "results/t1443/$file.csv" "$out/$file.csv"
    done
done
```
