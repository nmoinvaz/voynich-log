# T1342 · Independent recount of T678 (#945)

Written and committed before any count.

## Sources read before counting

`results/t678/t678.md`, `results/t678/plan.md`, T678's row of tasks.csv, F779. No T678 script or log
was opened, and no T375, T389 or T668 script or report. This session has no memory of T678's code.
Issue #945 itself was read.

The grep for T678's row also printed the rows of T689 to T692, which name T678 as parent. They say
T668's loader leaves out f115r. T678's own sources do not say so.

## What is counted

Per reading (ZL3b-n, IT2a-n) and hand (1, 2, 3, 5, A-1): lines, tokens, line-end tokens, m excess, z,
page-bootstrap 95% interval. Also the pooled ZL3b excess and z. The gate is out of scope and not rerun.

## Parse steps

1. Files `dl/ivtff/ZL3b-n.txt` (sha256 bf5b6d4ac1e3...) and `IT2a-n.txt` (7f27a8b0feed...).
2. Hand: `$H=` in the ZL3b page header, used for both readings. Pages without `$H` are dropped. A-1 is
   pages with `$L=A` and a hand other than 1, also from ZL3b.
3. Lines: loci whose type letter is P (`@P0`, `+P0`, `*P0`, `=Pt` and so on).
4. Cleaning: `<->` and `<~>` become a word break. All other `<...>` are removed. `[a:b]` keeps the
   first choice. `{` and `}` are removed. `@nnn;` becomes one glyph. `?` is kept.
5. Tokens: split on `.` and `,`, empty ones dropped. A line with no token is not a line.
6. Line-end token: the last token of a line. Mid-line: tokens neither first nor last. A one-token
   line counts as line-end.
7. Head: the token without its last EVA character. An empty head is a head.

Steps 3 to 7 are my own choice. The allowed sources leave them to `t375_final_forms.side`.

## Statistic

k = line-end tokens, obs = those ending in m. Within each head, line-end and mid labels are shuffled
500 times. excess = (obs - mean) / k, z = (obs - mean) / sd (sample sd). p = one-sided normal of z.
Each shuffle draws the count of line-end m per head, which is the same distribution as shuffling the
labels. Seeds derive from 1342, not 375. The exact hypergeometric excess and z are printed beside as a
check and decide nothing.

Bootstrap: 200 resamples of the hand's pages with replacement. Each is centered on a 20-draw shuffle
mean. Bounds are sorted values 5 and 194 (0-based). The run is repeated 20 times with independent
seeds. The first run is the recount's value, and the sd of each bound over the 20 is its SE.

## Tolerances

The issue's rule: exact counts match exactly. A draw-based value matches within
4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit. Target and own draws are equal here
(500 shuffles, 200 resamples), so SE_target = SE_own and the tolerance is 4 sqrt2 SE_own + half digit.

| Value | SE_own | Half digit |
|---|---|---:|
| excess | sd / k / sqrt(500) | 0.0005 |
| z | sqrt((1 + z^2 / 2) / 500) | 0.05 |
| interval bound | sd of that bound over the 20 bootstrap runs | 0.0005 |
| lines, tokens, line-end tokens, planted | exact | none |

p is not compared on its own digits. The reported p is converted back to z and checked with the z
tolerance.

## Deciding rows

The numbers in the hypothesis and F779:

- ZL3b hands 1, 2, 3: line-end tokens, excess, z, interval low, interval high (15 rows).
- IT2a hands 1, 2, 3: excess (3 rows).
- The call: ZL3b hands 1 to 3 (testable as reported) each have z >= 2.326, so the verdict is shared.

Everything else is compared and shown but decides nothing: IT2a z, intervals and line-end tokens,
lines, tokens, planted, hand 5, A-1 and the pooled values.

## Decision

- supported: every deciding value matches and the call follows.
- refuted: a deciding value fails, or the call does not follow, with a concrete case.
- undecided: a deciding check cannot run.

A step the allowed sources leave open is fixed from the reviewed code after the first counts are
committed, listed in `unstated.csv`, and judged under the code's convention.
