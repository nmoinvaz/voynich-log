# T1787 plan (issue #1393)

Which languages, written with a few free spellings per word, match the Voynich's type count, one-off
share and link between neighboring words? A new test, not a recount. Measure only.

Nothing below is computed yet. Seen before this plan: ZL3b, Latin and Italian values in
`results/t1776/explore.md`, and the IT2a and language values at n 1 that T1776 printed in
`results/t1776/score.json`.

## Inputs

- Voynich: `~/Source/voynich-log/dl/ivtff/`, IT2a-n (deciding) and ZL3b-n (beside), read through
  `t1768_lib.voynich()`, which checks both sha256. Currier A and B apart. Units are `vx.glyphs`.
  A line is a manuscript paragraph line. A word with a character outside a-z is dropped.
- Bible texts: `~/Source/voynich-log/dl/bible/*.xml`, commit
  44e5fca1bfb369a5da2ee23ebc6f421c88489c5c, read through `t1768_lib.sentences()`. A unit is a
  letter. The words form one stream cut into lines of 9.
- Languages: the 77 of T1776, read as the keys of `results/t1776/score.json` and checked against
  T1768's counted list less Italian. Latin is the control only.

## Tokens and pairs

- Tokens: the first 11,000 of each text, by `take` of `scripts/t1776_explore.py`.
- Pairs: two neighboring tokens of one line.
- Spellings: with n spellings, every token gets a number `randrange(n)` appended to its word, n from
  1 to 6. A type is a word with its number.

## Statistics

- Types: distinct types among the 11,000 tokens.
- One-off share: types with one token, over types.
- Link: `link` of `scripts/t1776_explore.py`: mutual information between neighbors, in bits, less
  its mean over 5 shuffles of the second words.
- Seeds 1787 to 1791, the same for every text and n. Each run uses a fresh `random.Random(seed)`,
  which draws the spellings first and the shuffles next. Each statistic is its median over the 5.
- A section's values are medians over the same 5 seeds. Only its link depends on the seed.

## Match

A language and n match a section if all three hold, bounds included:

| Statistic | Tolerance around the section's value |
|---|---|
| Types | 10% of the section's |
| One-off share | .03 |
| Link | 25% of the section's |

## Controls, on Latin only, run and committed first

`scripts/t1787_run.sh gate` computes no Voynich value. Its section values are those T1776 printed.

| Control | Bar |
|---|---|
| Positive: 5 targets, Latin with 3 spellings under seeds 2787 to 2791 | Latin n 3 matches each target, Latin n 1 matches none |
| Negative: Latin at n 1 | matches neither IT2a A nor IT2a B |
| Power: seed spread of each statistic, Latin at n 3 | below the tolerance, the narrower of A and B |

Any bar missed: **control-failed**. No language is scored.

## Choices the issue leaves open

1. Positive control. The issue names a gate and no positive control. The recovery control above is
   added. It can only stop the run, never turn a verdict.
2. Match band. The band is the whole interval, the section's value plus or minus the tolerance, so
   "under half its match band" means the spread is below the tolerance. The other reading, below
   half the tolerance, is printed beside and does not decide.
3. Seed spread: the largest less the smallest of the 5 seeds.
4. Section values for the gate: T1776's, so the gate computes no IT2a value. Their link used shuffle
   seed 1776 alone; the score uses the median of seeds 1787 to 1791.
5. Italian is not among T1776's 77. The runner's brief calls the 77 "the 78 of T1768's names() less
   Latin and Coptic-NT", but the 78 already leave those two out; the 77 are the 78 less Italian.
   Italian is scored beside, and the verdict with it added is printed.
6. Vocabulary: a language's types at n 1. A matching language counts once, whatever its number of
   matching n. Medians by `statistics.median`.

## Decision

| Verdict | Rule |
|---|---|
| supported | at least one language and n match IT2a A, and at least one match IT2a B |
| refuted | no language matches either IT2a section at any n |
| undecided | anything else |

Abstain, **undecided**: the two runs differ; an input hash differs; a text gives fewer than 11,000
tokens; or a type count or one-off share at n 1 differs from T1776's for any section or language.
The script stops on the last three.

## Not deciding

- ZL3b's matches and verdict.
- Italian.
- How many language and n pairs fall inside each band alone and in twos.

## Loader

`t1768_lib` imports `t392_cv_language` for `names()` alone, and that import chain does not parse on
Python 3.10. `scripts/t1787_lib.py` replaces that one module with an empty stand-in. `sentences()`,
`voynich()`, `take` and `link` run as written. The n 1 check against T1776, which ran on Python 3.14,
tests that both versions read the same words.

## Runs

Python 3.10 standard library, one process at below-normal priority. `scripts/t1787_run.sh gate`,
then `scripts/t1787_run.sh score`. Each runs its step twice, with `PYTHONHASHSEED` 0 and 1, and
compares the outputs byte for byte. No value depends on set order.
