# T1623 plan: does the line drift differ in a paragraph's first line?

Issue #1226. A new test. IT2a decides. ZL3b is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue's rule leaves open.

## What has been seen

- T1600 and T1607: their READMEs, issue bodies, closing comments and `plan.md` files, for the units, the
  twin pairs and the plant. Their scripts were not read. These show the whole-file D of GC2a and ZL3b,
  and Currier and hand pass marks. None splits first lines from other lines.
- The T1610 start comment on #1213, which names ZL3b values for position variables, not first lines.
- IT2a and ZL3b: line, locator, tag and character counts, and paragraph counts. No word positions.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |

## Loader

- Paragraph lines: loci of a `P` type with locator `@` or `+` (T1600's units). Choice: a `P` locus with
  another locator also counts if it carries `<%>`, since the rule makes it a first line.
- First line: locator `@`, or the line carries `<%>`. Choice: "the first line after `<%>`" is read as the
  line the marker opens. Every other paragraph line is an "other" line.
- Paragraph (bootstrap unit): a first line and the other lines after it. Choice: a unit ends at the next
  first line, at `<$>` or at the page's end. Lines outside any paragraph form a unit with no first line.
- Words: split at `.`, `,`, `<->` and `<~>`. `[a:b]` reads `a`. Comments, tags, braces and apostrophes
  are removed. A word with `?` or `!` is dropped before positions are counted. A line needs 4 kept words.
- Glyphs: `cth ckh cph cfh ch sh`, one `@nnn;` code, or one character. EVA is read as written.

## Measures

- Rightwardness of a word: index / (words - 1). Mid-line: neither first nor last.
- Twin pairs, per file, from mid-line type counts over all paragraph lines, each twin with 30 or more.
  The list is committed before any rightwardness is computed.

| Pair | A form | B form |
|---|---|---|
| ch | starts `ch` | the same with `sh` for `ch` |
| o | starts `o` | the same with `q` before it |
| t | holds `t` | one `t` read as `k`, `cth` and `ckh` included |

- D for a group of lines: the mean over twin pairs of (mean rightwardness of A minus of B), weighted by
  n(A) + n(B), all counted in that group. A twin pair counts only if both twins have a mid-line token there.
- D1 is D over first lines, D0 over other lines. The tested value is D1 - D0.
- Interval: 1,000 resamples of paragraphs with replacement, `random.Random(1623)`, the same draws for every
  interval of a file. Choice: 95% percentile interval, the 25th smallest to the 25th largest value. A
  resample with no D1 or D0 is left out and counted.
- "Excludes 0": the low end is above 0 or the high end below 0.

## Controls, scored first

Per glyph pair, on IT2a. A pair with fewer than 5 twin pairs is undecided (T1600's bar) and gets no control.

- Base copy: IT2a with mid-line words shuffled within each line. It has no drift in either group.
- Plant, as T1600: every mid-line word of the A family (all words starting `ch`, starting `o`, or holding
  `t`) moves with probability p. It swaps with a word drawn evenly from the mid-line places to its right
  that hold a word outside the family. Words are taken from right to left.
- p: bisection (20 steps) until the mean D of the planted group over 200 copies is +.04, with the same
  random draws at every step. If p = 1 falls short, p = 1 is used and reported.
- 20 copies of each kind, seeded apart from the calibration copies.

| Control | Plant | Bar |
|---|---|---|
| Positive (the issue's) | first lines only | interval above 0 in at least 18 of 20 |
| Negative, unplanted (choice) | none | interval excludes 0 in at most 3 of 20 |
| Negative, same drift (choice) | +.04 in first lines and +.04 in other lines, each with its own p | interval excludes 0 in at most 3 of 20 |

The same-drift copy is the competing account: drift is a property of the writing, equal in both groups.
The bar of 3 allows for a 95% interval: at a true rate of 5%, 4 or more in 20 has probability 1.6%.

A pair is decidable only if it meets all three bars. A pair that misses one is `control-failed`, and none
of its observed values is computed, in either file.

## Verdict

| Decidable pairs | IT2a intervals that exclude 0 | Verdict |
|---|---|---|
| fewer than 2 | not scored | control-failed if any bar was missed, else undecided |
| 2 or 3 | at least 2 | supported |
| 2 or 3 | none | refuted |
| 2 or 3 | exactly 1 | mixed |

The issue calls the first row "undecided". With fewer than 2 decidable pairs, nothing observed is computed.
Either sign counts. If the excluding pairs differ in sign, the README says so.

## Reported, not deciding

- D1, D0, D1 - D0, the interval, twin pairs used and token counts, per decidable pair.
- The same D1 and D0 for Currier A and B (`$L`), with the file's twin list.
- ZL3b: the same for IT2a's decidable pairs, with ZL3b's own twin list. It has no control of its own.
- IT2a under T1600's units alone (`@` and `+` loci), for the decidable pairs.

## Runs

`scripts/t1623_run.py` with `check`, `pairs`, `control` and `score`. Python 3.10, standard library, one
process at below-normal priority. The pair lists are committed before `control`, and the control before
`score`. `scripts/t1623_repeat.sh` remakes the outputs under other `PYTHONHASHSEED` values and compares
them byte for byte.
