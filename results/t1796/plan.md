# T1796 plan (issue #1404)

Does a language written with one main spelling per word and rarer variants match the Voynich's type
count, one-off share and link between neighboring words? A new test, not a recount. Measure only.

Nothing below is computed yet. Seen before this plan: the Latin forecast
(`results/uneven_spelling_forecast.md`), and T1787's values for the sections and for the languages
spelled evenly (`results/t1787/score.json`).

## Inputs

- Voynich: `~/Source/voynich-log/dl/ivtff/`, IT2a-n (deciding) and ZL3b-n (beside), read through
  `t1768_lib.voynich()`, which checks both sha256. Currier A and B apart. Units are `vx.glyphs`.
  A line is a manuscript paragraph line. A word with a character outside a-z is dropped.
- Bible texts: `~/Source/voynich-log/dl/bible/*.xml`, read through `t1768_lib.sentences()`. A unit
  is a letter. The words form one stream cut into lines of 9.
- Languages: T1787's 77, from `t1787_lib.languages()`. Latin is the control only.
- `scripts/t1787_lib.py` is imported unchanged. `uneven()` and `setting()` are imported from
  `scripts/uneven_spelling_forecast.py`, not copied.

## Tokens, pairs and statistics

As T1787:

- Tokens: the first 11,000 of each text, and of each section.
- Pairs: two neighboring tokens of one line.
- Types: distinct types among the 11,000 tokens. A type is a word with its variant number.
- One-off share: types with one token, over types.
- Link: mutual information between neighbors, in bits, less its mean over 5 shuffles of the second
  words.
- Seeds 1787 to 1791. Each run uses a fresh `random.Random(seed)`, which draws the variants first
  and the shuffles next. Each statistic is its median over the 5.
- A section's values are medians over the same 5 seeds. Only its link depends on the seed.

## Spelling

Each token draws one number. With share p it is 0, the main spelling. Otherwise it is one of 1 to
n - 1 at random. Grid: p .5, .7, .9 by n 2, 3, 4, 6, 12 settings, so 924 language settings.

## Match

A language at one setting matches a section if all three hold, bounds included:

| Statistic | Tolerance around the section's value |
|---|---|
| Types | 10% of the section's |
| One-off share | .03 |
| Link | 25% of the section's |

## Gate, on Latin only, run and committed first

`scripts/t1796_run.sh gate` computes no Voynich value and no other language's. A target is one run
of Latin at p .7, n 4, under a seed 2787 to 2791.

| Control | Bar |
|---|---|
| Positive: Latin at p .7, n 4, median of seeds 1787 to 1791 | matches each of the 5 targets |
| Negative: Latin as written | matches none of the 5 targets |
| Power: seed spread of each statistic at p .7, n 4 over seeds 1787 to 1791 | below the tolerance |

Any bar missed: **control-failed**. Nothing is scored.

The gate also asserts that the imported rule gives the forecast's Latin row at p .7, n 4: types
4106, one-off share .6740, link .1270.

## Decision

On IT2a, over the 77 languages:

| Verdict | Rule |
|---|---|
| supported | one language matches A at some setting and B at some setting; the settings may differ |
| refuted | no language matches either section at any setting |
| undecided | anything else, including A and B matched only by different languages |

Abstain, **undecided**: the two runs differ. The scripts stop, and nothing is judged, if an input
hash differs, a text gives fewer than 11,000 tokens, or a type count or one-off share as written
differs from T1776's for any language or section.

## Choices the issue leaves open

1. Power tolerance. The tolerance is taken around each target, and the narrowest of the 5 decides.
   The forecast used the first target's alone. Printed beside, not deciding: the first target's, and
   the narrower of IT2a A and B as T1776 published them.
2. Spread: the largest less the smallest of the 5 seeds.
3. Forecast check. The forecast publishes medians, no single-seed value, so the assert is on the
   median row. The value at seed 1787 alone is recorded.
4. Italian is not among the 77. It is scored beside, and the verdict with it added is printed.

## Not deciding

- Every matching language and setting per section, and the count of matches against T1787's 1 of
  462 even-spelling settings.
- How many languages match both sections, at any settings and at the same setting.
- ZL3b's matches and verdict.
- Italian.
- How many language settings fall inside each pair of bands.

A match names a main-spelling share, not a variant count: the forecast shows the bands do not
separate n 3 to 6 at one p.

## Runs

Python 3.14 standard library, at nice 10. `scripts/t1796_run.sh gate`, then
`scripts/t1796_run.sh score`. Each runs its step under `PYTHONHASHSEED` 0 and 1 and compares the
outputs byte for byte.
