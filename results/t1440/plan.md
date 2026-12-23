# T1440 plan: independent recount of T672

Written before any count.

## Read so far

`scripts/fold_result.md` (T672's report), T672's task row, F750 and issue #1043. To find the Latin
text: ledger rows and result notes naming Macer, then the header and first lines of `vers.tsv`.
`scripts/fold.py`, its imports and T672's logs stay closed until the counts are pushed.

Read in earlier tasks: `t156_161.py`, `zl_lines`, `vx.py`, `t170_176.py`, `t162_169.py`,
`t130_133.py`, `t184_192.py`, `t193_200.py`, `t082_herbal_ab.py`, `t083_ab_bimodal.py`,
`t201_205.py`, `t086_087_line_shape.py`, `t252_joins.py`, `scorecard.py`, `mx.py`. None is
`fold.py`. The parse below is written fresh.

## Data

| Text | File |
|---|---|
| Voynich | `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` |
| Latin | `~/Source/voynich-research` at 816e49d, `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` |

## Parse (primary choices; the report states none of them)

Voynich:

1. A page starts at a `<fN>` header line. Keep loci whose type letter is `P`.
2. Drop `<!...>` comments. `<->` becomes a word break. Drop every other `<...>` tag.
3. `[a:b]` takes the first reading.
4. `{...}`: drop the braces, keep the letters. A second run deletes the letters too (the loader
   before T796).
5. `@NNN;` is one glyph of its own.
6. Split words at `.` and `,`. Delete `?` and every other mark. Drop empty words.
7. A glyph is one EVA letter.

Latin:

1. Column `texte_edite`. One verse is a line. One notice is a page.
2. Lowercase, `æ` to `ae`, `œ` to `oe`, strip accents, keep a-z. Split words at any other character.

## Folds and measures

| Fold | Unit | Symbol |
|---|---|---|
| F1 | word | glyph |
| F2 | line | word |
| F3 | line, spaces removed | glyph |
| F4 | page | line |

* Mirror pairs: positions `i` and `n-1-i` for `i < n//2`.
* Similarity: 1 if the two symbols are equal, else 0. F4 lines: Jaccard index of their word sets.
* Distance null: for each mirror pair at distance `d`, the mean similarity of all non-mirror pairs
  `(j, j+d)` in all units. Pooled over the whole text, computed exactly.
* Position null: for each mirror pair `(n, i)`, the mean similarity of position `i` in one unit and
  position `n-1-i` in another unit of length `n`, over all ordered pairs of distinct units. Computed
  exactly. A length with one unit is left out of the null's mean.
* A null's value is the mean over mirror pairs that have one. The difference is mirror minus the
  larger null.
* Bootstrap: draw pages with replacement, 1,000 times. Each mirror pair keeps its whole-text null
  values. The 1st percentile is the sorted value at index 10.
* Pattern: 1st percentile above 0.
* Planted Latin: each mirror pair, with probability .15, copies the first symbol onto the second.
  One planted text per fold. Nulls are computed on the planted text.
* Control passes in a fold if planted shows the pattern and plain does not.

## Tolerances

| Value | Tolerance |
|---|---|
| Voynich and plain Latin: mirror pairs | exact |
| Voynich and plain Latin: mirror, distance null, position null, difference | match at the last printed digit |
| Same nulls, if the code samples them | draw-based rule below |
| Every 1st percentile | draw-based |
| Planted Latin: pairs, mirror, nulls, difference, 1st percentile | draw-based |

Draw-based: `|T672 - mean| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit`.

* SE_own is the standard deviation over 200 reruns with new seeds (bootstrap, and planting for
  planted rows). `mean` is the mean over those reruns.
* SE_target is SE_own, times `sqrt(own draws / target draws)` if the code ran another draw count.
* No p or share is compared, so the pooled rule does not apply unless the code turns out to use one.
* A count's last printed digit is 1. A four-decimal value's is .0001.

## Unstated steps

After the counts are pushed I read `fold.py`. Each step where it differs from the choices above goes
into `unstated.csv` with its effect, and the verdict is judged under the code's convention. The
primary values stay in the output.

## Deciding rows

* The nine F750 1st percentiles.
* The nine pattern calls, the three fold controls and the overall call (refuted).
* The F1-F3 cells of the report: pairs, mirror, distance null, position null, difference.

The F4 rows of the report are recounted and listed but do not decide: F750 leaves the page fold out.

## Verdict rule

supported if every deciding value matches and the calls follow. refuted if one fails under the
code's convention, with the concrete case. undecided if a check cannot run. If the values reproduce
only under an older loader, judge under it, say so, and report the committed loader's values.

## Run

`python3.14 -I -B`, standard library only, one process at `nice -n 10`. Two runs are compared with
`cmp`.
