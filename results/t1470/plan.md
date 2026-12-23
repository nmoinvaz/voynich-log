# T1470: recount of T419e (plan, written before any count)

## Read before this plan

- results/t419e/t419e.md and run.log, results/t412e/t412e.md and run.log, the T419, T412 and T1470
  rows of tasks.csv, F461 and the other findings.csv rows that name T412 or T419.
- Docstrings only, extracted with ast, of t419e_stroke_hands_power.py, t412e_stroke_hands.py,
  t383_hands2.py, t412b_run_lengths.py and t328_gap_junction.py. No code was read.
- Also seen, outside the listed files: lines of STRUCTURE.md matching "hand" or "Davis", and ledger
  rows about older text loaders (T796, F963, F974).

## What is counted

- Text: ZL3b-n.txt and IT2a-n.txt. Pages with $L=B. Hand is the page's $H (2, 3, 5) in that file.
  Herbal B is $I=H. Loci of type P only.
- Words: split at ".", ",", <->, <~> and line ends. Comments, <%> and <$> dropped. [a:b] takes a.
  A word with "?" is dropped. @n; is one other glyph.
- Braces, two loaders: "logged" deletes {...} with its letters; "committed" keeps the letters.
- Token (per glyph e or i): a word with exactly one maximal run of the glyph. Frame: the word with
  the run replaced by a marker. Mark: long if the run has 2 or more.
- Test: over the labelled pages, keep frames with both short and long runs. Residual = mark minus
  the frame's long rate. Statistic = sum over hands of (residual sum)^2 / slots. Null: hand labels
  shuffled among pages that hold a kept slot. z = (observed - null mean) / null SD.
  2000 shuffles for the Voynich z (as T412e states).
- O/E per hand: long runs / sum of frame rates.
- Plant: marks shuffled within frame across the labelled pages; on hand 3 pages, "up" makes a
  short run long with probability s, "down" makes a long run short. s = .15 .20 .30 .40 .60.
  20 draws each, 500 shuffles each. Frames and rates are recomputed on the planted marks.
  Negative: the shuffle alone, 20 draws. Share of draws with z >= 5 (negative: z < 3), mean
  hand 3 O/E over the 20 draws.
- s*: smallest s with share >= .80. Pass: negative share >= .90 and s* in both directions.
  Reading: z >= 5 "hand habit"; z < 3 "no hand habit as large as the bound"; else undecided.
  Bound: mean planted O/E at s* down and up.
- Seeds: fixed, one stream per cell.

## Tolerances

- Pages, tokens, Voynich O/E per hand: exact to the printed digit.
- Draw-based values: |T419e - own| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit, with
  SE_t = SE_o sqrt(own draws / target draws).
  - z: SE_o is the SD of z over 500 bootstrap resamples of the null values.
  - Planted O/E mean: SD over draws / sqrt(20).
  - Detection and negative shares: sqrt(p(1-p)/20). Where either run is at 0 or 1, both SEs use
    pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2).
- Target draws start at the counts in the report (20 draws, 500 shuffles; 2000 for the Voynich z,
  from T412e) and are replaced by what the T419e code runs, once it is read.
- A call (s*, pass, reading, verdict line) matches if equal. If it differs only because shares or z
  values that are within tolerance fall on the other side of a bar, it also matches, and the row
  says so.

## Deciding rows

Every value in the two tables of t419e.md (negative shares, detection shares, planted O/E, s*,
pass, z, pages, tokens, O/E per hand, bound, reading), its verdict line, and the statements of F461.
"Hand 5 is too small to bound" is checked against the report: no hand 5 plant is described.
T412e's own values are reported beside, not deciding.

## Decision

Supported if every deciding value matches and the control outcomes and calls follow. Refuted if one
fails under the judged reading, with the failing case. Undecided if a check cannot run. The judged
loader is the one that reproduces the logged values; the other is reported beside it.
