# T1615 plan: does the drift also run down the page?

Issue #1218. Measure only. Written before any line rank is computed. The code is `scripts/t1615.py`.

## Hypothesis

`ch`, `o` and `t` words sit lower on their page than their `sh`, `qo` and `k` twins, as they sit further
right in their line (T1607). If the drift belongs to the line alone, line rank carries none of it.

## Loader

- IT2a (`IT2a-n.txt`) decides. ZL3b (`ZL3b-n.txt`) is exploratory. The same code reads both.
- A paragraph line is a locus of type `P` with locator `@` or `+`, as in T1600. *Choice:* `*P` and `=P`
  loci are left out. A run with `*P` lines added is reported and decides nothing.
- Drawing gaps (`<->`, `<~>`) and uncertain spaces (`,`) split words. Other `<...>` tags are removed.
  `[a:b]` reads as `a`. Braces are removed. `@NNN;` and `'` stay in the word.
- Words holding `?` or `!` are dropped before words are counted or placed.
- A page is one folio name. *Choice:* it enters with at least 8 paragraph lines, counting every paragraph
  line, short or empty ones too.
- Line rank is k / (n - 1) over the page's paragraph lines in file order, 0 first and 1 last.
- Tokens are mid-line words (not first, not last) of lines with at least 4 words, on the pages that enter.

## Pairs

- ch / sh: two types equal but for initial `ch` against `sh`.
- o / qo: a type starting `o` against the same type with `q` before it.
- t / k: two types equal but for one `t` against a `k` at the same place, benched gallows included.
- Each twin needs at least 30 tokens as defined above. A type may serve in several pairs.
- The list is made from type counts alone and committed before any line rank is computed.
- A glyph pair with fewer than 5 twin pairs is undecided and is neither controlled nor scored.

## Statistic and null

- D is the sum over twin pairs of (nA + nB) x (mean rank of A - mean rank of B), over the sum of (nA + nB).
  D above 0 means the A form sits lower on the page.
- Null: 1,000 random orders of the whole lines within each page, seed 1615. Each line keeps its words.
- q95 and q99 are the 950th and 990th smallest null values. A pair passes a level with D strictly above it.
  p is (1 + null values at least D) / 1001.

## Controls (scored first, per pair and per file)

- Base copy: the file with whole lines shuffled within each page.
- Plant: each mid-line A token of the glyph pair is swapped, with probability P, with a mid-line word on a
  lower line of the same page that belongs to no twin pair of that glyph. A slot is used once. Line lengths,
  edge words and type counts do not change.
- P is set by 12 halvings so that D averages +.05 over 200 calibration copies.
- Positive control: at least 18 of 20 other planted copies exceed the q99 of their own 1,000 line orders.
- Negative control: at most 1 of the same 20 copies without the plant does.
- A glyph pair that misses either bar is control-failed and its D is not computed.
- The negative control's D is itself a draw from the null, so it only checks the machinery. Nothing here
  tests whether something else than the scribe could put a form lower on the page.

## Decision

- Supported: at least 2 of the 3 pairs exceed q99 with D above 0.
- Refuted: no pair exceeds q95.
- Mixed: anything else.
- A pair not scored may have shown anything. The verdict stands only if it is the same in every case;
  otherwise it is undecided. With no pair scored it is control-failed.
- A supported result would say the forms move down the page. It would not say why.

## Reported, not deciding

- The in-line drift (T1600's D: mid-line rightwardness, word index over words - 1) in the top half
  (rank below .5) and bottom half (rank above .5) of pages, with the same pair list. The middle line of a
  page with an odd count is in neither.
- ZL3b, all steps. D with `*P` lines added.

## Expected margin

Added after the pair list (`pairs.md`) and before the controls run. No line rank of a token has been
computed. The null SD is taken from token and line counts: the SD of a line rank times the root of the
weighted 1/nA + 1/nB. It ignores types shared between pairs and words clustered in lines.

| File | Pair | Twin pairs | Expected null q99 | Margin of the +.05 plant over it |
|---|---|---:|---:|---:|
| IT2a | ch / sh | 17 | +.023 | +.027 |
| IT2a | o / qo | 23 | +.021 | +.029 |
| IT2a | t / k | 23 | +.024 | +.026 |
| ZL3b | ch / sh | 16 | +.023 | +.027 |
| ZL3b | o / qo | 24 | +.021 | +.029 |
| ZL3b | t / k | 22 | +.024 | +.026 |

The margin is about 2.6 null SDs or more, so each gate should pass with 19 or 20 planted copies of 20.

## Runs

One process at below-normal priority, Python 3.10 standard library. The whole run is made twice, under
`PYTHONHASHSEED` 0 and 4, and the outputs compared byte for byte. No value is meant to depend on set order.

## Stop

Stop and report on any bug. No bar changes after a value is seen.
