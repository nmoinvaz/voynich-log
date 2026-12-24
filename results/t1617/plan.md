# T1617 plan: is the line drift a fading line-start habit or a steady change across the line?

Written before any value it judges is computed. Its sha256 is stored in `results/t1617/plan.sha256` before the first run.
Measure only. No decoding is attempted.

## Question and mechanism

Feaster (ICVM 2022) reports that, inside a paragraph line, words starting ch, o, or holding t sit further right than their
twins starting sh, qo, or holding k. Two scribe mechanisms:

* Warm-up: after a fresh line start the hand writes heavier forms (sh, qo, k) in the first words, then settles.
  The share of the A forms (ch, o, t) steps up once and stays flat.
* Steady cause: the pen's load or the room left on the line changes smoothly, so the A share keeps rising to the line's end.

The strongest alternative to a step is a slope. A step favors warm-up; a slope favors a steady cause.

## Units and loader

* Data: `DL/ivtff/IT2a-n.txt` (decides) and `DL/ivtff/ZL3b-n.txt` (exploratory). DL is given on the command line.
* A line is an IVTFF locus whose type starts with `P` (P0, Pb, P1, Pt), i.e. paragraph text. Labels, rings, circles and
  radials (L*, R*, C*) are skipped. Lines are not merged across loci.
* Text of a locus: `[a:b]` resolves to a; `{..}` drops the braces and keeps the content; `<!..>` and `<@..>` comments, `<%>` and
  `<$>` markers and any other `<..>` tag are removed. `<->` and `<~>` (drawing gaps) and `.` and `,` (certain and uncertain
  spaces) all end a word. Empty pieces are dropped.
* A word that is not purely `[a-z]` after this (it holds `?` or an `@nnn;` code) still takes a position index, so n and i count it,
  but it is never an A or B token.
* Glyph units: initial ch, sh, qo and o are tested on the first characters of the word, so `ch` is the two-letter glyph and
  `cth ckh cph cfh` are not ch. The t form is any word holding the letter t (t, cth) and the k form any holding k (k, ckh);
  the benched gallows count with their base letter.
* Order matters: n is the number of words in the line; i = 1 is the first word. Only lines with n >= 7 are kept.
  First and last word are dropped from all bins.

## Tokens and pairs

| Pair | A form | B form | Dropped (not A or B) |
|---|---|---|---|
| ch/sh | word starts `ch` | word starts `sh` | all other words |
| o/qo | word starts `o` | word starts `qo` | all other words |
| t/k | word holds `t` and no `k` | word holds `k` and no `t` | words holding both or neither |

Scope choice: tokens are pooled over all words of each form (as the task says), not restricted to twin-pair word types.
Reason: the rule asks for the share among A and B tokens, and a twin restriction (types with >= 30 mid-line tokens) would drop rare
types and bias toward frequent formulas. A twin-restricted run is not made.

## Bins and statistics

By word index i: early i = 2, 3; late i = n-2, n-1; middle i = 4 .. n-3. For n = 7 these are 2,3 / 4 / 5,6 and never overlap.

* Share per bin = A / (A + B), pooled over lines.
* d1 = share(middle) - share(early); d2 = share(late) - share(middle).
* Interval: 1,000 bootstrap resamples of whole lines with replacement; `random.Random(1617)` for the manuscript (one stream per
  pair, restarted at 1617); 95% interval = sorted replicates [25] and [974]. A replicate with an empty bin is dropped and counted.
* An interval excludes 0 if lo > 0 or hi < 0.

## Class per pair (literal rule)

1. step: d1 interval excludes 0 and d2 interval includes 0.
2. slope: d2 interval excludes 0 and sign(d2) = sign(d1) (point estimates; d1 = 0 never matches).
3. flat: both intervals include 0.
4. unclear: anything else.

The rule is applied in this order. The sign of d1 is not forced to be positive: a step or slope against Feaster's direction is
still classed step or slope, and signs are reported.

Verdict: supported (fading line-start habit) if >= 2 of 3 pairs are step; refuted (steady change) if >= 2 of 3 are slope;
otherwise, if any pair is undecided, undecided; otherwise mixed.

## Positive control (scored first, on the manuscript's own shuffled copies)

For each corpus and pair, 20 draws of each kind. A copy shuffles the word order within every line (all words, unreadable ones
included) with `random.Random("1617-<corpus>-<pair>-<kind>-<draw>")`. Labels (A, B, other) travel with the words. Planting converts
a B token to A with probability delta_i / (1 - s), where s is the pair's overall mid-line A share in that corpus, so the
expected A share at position i rises by delta_i. Positions 1 and n are not touched.

* none (negative control): delta = 0.
* step: delta = .06 for i >= 4 (to n-1).
* slope: delta_i = .08 * (i - 2) / (n - 3) for 2 <= i <= n-1 (0 at i = 2, .08 at i = n-1).

Each copy is classed by the rule above with 1,000 bootstraps seeded `random.Random("1617-<corpus>-<pair>-<kind>-<draw>-b")`.

Bars:

| Control | Must be classed | Bar (of 20 draws) |
|---|---|---|
| step planted | step | >= 18 |
| slope planted | slope | >= 18 |
| none planted (added here, before running) | flat | >= 15 |

The negative bar is below 18 because two 95% intervals both include 0 only about 90% of the time under a null
(expected 18 of 20; P(fewer than 15) about .01 at .90). The step and slope bars come from the issue.

A pair whose step or slope control misses its bar, or whose negative control misses, is undecided and its manuscript values are
not scored; the score stage reads `control_<corpus>.json` and refuses such pairs. If no pair of a corpus passes, that corpus is
control-failed. Controls are run per corpus.

## Abstain conditions

* Control failed for the pair (above): undecided.
* Any of the three bins (early, middle, late) holds fewer than 100 A+B tokens for the pair: undecided.
* Overall: see Verdict. A corpus with fewer than 2 scoreable pairs cannot reach supported or refuted and is undecided.

## What would refute and what would favor

* Favors a step (warm-up): at least 2 of 3 pairs have d1 > 0 with an interval above 0 and d2 near 0 (interval includes 0).
* Favors a steady change: at least 2 of 3 pairs have d2 > 0 interval above 0 as well.
* Can the evidence deliver both? Yes if the planted step and slope are each recognized (the controls). If they are not, no verdict.
* Power is what the controls measure. A flat or unclear manuscript result with a passed control means the drift has no
  detectable step or slope at this size, not that it is absent.

## Seeds and determinism

Seeds: 1617 (manuscript bootstrap), string seeds above (controls). No set iteration is used; the final check runs once under
PYTHONHASHSEED 0 and once under 1, and the outputs must be byte-identical. Workers: 3 processes under `nice -n 10`
(multiprocessing, one per pair).

## Exploratory (labeled as such, not part of the verdict)

* ZL3b is exploratory throughout.
* Bin shares and counts are printed for reading.
* Anything added after seeing values is listed in README.md under "After the values".
