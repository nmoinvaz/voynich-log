# T1692 plan: independent recount of T1678 (paragraph twin lean within a page)

Issue #1295. Review only. Python standard library, one script family `scripts/t1692_*.py`, written
from the supplied plans and READMEs of T1678, T1671, T1663 and T1600 and the T1678, T1671, T1663
rows of `tasks.csv` only. No `t1678`, `t1671`, `t1663` or `t1600` script exists in this worktree,
and none is opened, imported or run. No count has been made when this file is written.

Supplied but not available: `results/t1607/pairs.json` (the twin lists). They are rebuilt here from
T1600's twin rule.

## Rule rebuilt

| Step | Reading used |
|---|---|
| Lines | IVTFF loci with type starting `P` and locator `@` or `+` (T1600) |
| Words | split at `.`, `,`, `<->`, `<~>`; `[a:b]` reads `a`; `<...>` tags, braces, apostrophes removed |
| Dropped | any word with `?` or `!` in the file's own text; GC2a words holding `?` after rendering |
| Line kept | at least 4 kept words; dropped words leave the line before positions count |
| GC2a | rendered to EVA with `results/t442/t442b_tables.json` key `GC`, one unit at a time (`@nnn;` is one unit) |
| IT2a | read as written |
| Glyphs | `cth ckh cph cfh ch sh`, one `@nnn;` code, or one character |
| Mid-line | neither first nor last kept word; rightwardness `i/(n-1)`; fifth `5i // (n-1)` |
| Twins | from GC2a mid-line type counts, each side with at least 30 tokens. ch/sh: first glyph `ch` against the same word with `sh`. o/qo: first glyph `o` against `q` + word. t/k: a word holding glyph `t` or `cth` against the same word with that one glyph read `k` or `ckh`. A is ch, o or t; B the other. |
| Same twin lists | used for both files (T1663) |
| Token | a mid-line word that is a side of a twin; a word in two pairs counts once per pair |
| Paragraph | `<%>` to `<$>` over every `P*` locus of a page, `*P` and `=P` included, though only `@`/`+` words count |
| Page | the IVTFF page id; Currier language is the file's own `$L` of the page header, missing is `?` |
| Stratum | language x pair x twin x fifth x page |
| Cell | paragraph x pair. `O`, `E = sum nK/N`, `V = sum n(N-n)K(N-K)/(N^2(N-1))`, `z = (O-E)/sqrt(V)`. Enters if `V >= 1/2` (exact fractions). Statistic: mean `z^2`. |
| Null | 10,000 label deals within strata. p = (1 + deals at or above observed)/10,001, slack 1e-9. 99th percentile = 9,900th smallest. |
| Plant | each paragraph one fair-coin sign for all its pairs. In a stratum the A labels are redealt with odds multiplied by `exp(.6 sign)`, total kept at `K`. |
| Gates | forecast: 1,000 planted copies, at least 970 above the null 99th percentile. Control: 20 planted, at least 18. Unplanted arm: 20 redeals, reported. |
| Call | supported if p < .01, refuted if p > .05, mixed otherwise; control-failed if a gate misses |

Plant sampler. Conditional on the total `K`, independent Bernoulli labels with odds `w_i` give the
same law as Fisher's noncentral hypergeometric. With two weights `e^.6` and `e^-.6` this is: draw the
number of A labels in the plus group `a` with weight `C(n+,a) C(n-,K-a) e^(1.2a)`, then deal `a` and
`K-a` uniformly inside each group. This replaces "redraw until total is K". It has the same
distribution. It cannot reproduce the target's random stream, so no draw-based value is expected to
match digit for digit.

Seeds (mine, not the target's): null 16920, forecast 16921, control 16922, unplanted arm 16923,
one `random.Random` per file and phase. Hash-order independence: all dicts and sets are sorted
before use. The full run is made twice under `PYTHONHASHSEED` 1 and 2, and the outputs compared.
The exact part (loader, twins, cells, observed) is also run under seeds 0 to 4.

## Tolerances (written before any count)

Exact: line and token counts, twin counts, cell, page and paragraph counts, memberships, `O`, `E`,
`V`, `z`, observed mean `z^2` to the printed 3 decimals, cells and mean `z^2` per group.

Draw-based values match if `|mine - target| <= 4 sqrt(SE_t^2 + SE_o^2) + half a unit of the last
printed digit`. Draw counts the target ran, from its plan: 10,000 null deals, 1,000 forecast copies,
20 control copies, 20 unplanted copies.

| Value | SE used |
|---|---|
| p from 10,000 deals | `sqrt(p(1-p)/10,001)` each, from the printed p and my p. If either sits at 0 hits (the floor), pooled: `pbar = (h_t + h_o + 1)/(n_t + n_o + 2)`, `SE = sqrt(pbar(1-pbar)/n)` for each run. Half digit: .00005. |
| Forecast count of 1,000 and control and unplanted counts of 20 | `sqrt(s(1-s)/n)` each with `s` the share, in counts after scaling by `n`. If either run is at 0 or `n`, pooled as above. Half digit: .5 count. |
| Null median | `1.2533 sd / sqrt(10,000)` of my null, both runs |
| Null 99th percentile | `sqrt(.01 .99/10,000) / f`, `f = .01/(x_9950 - x_9850)` from my null, both runs |
| Null largest | `1.28 (x_9990 - x_9900)/ln 10` from my null, both runs |
| Planted median | `1.2533 sd_planted / sqrt(1,000)` |
| Planted lowest and highest | `.4 sd_planted` |

Half a unit of the last digit is .0005 for the 3-decimal values.

Gate outcomes (forecast at least 970, control at least 18, unplanted arm reported) must equal the
target's. The call (supported) must follow from the same p.

## Rows that decide the verdict

IT2a: the paragraph, line and token counts; cells 532; pages 62; paragraphs 289; memberships 6,940
and 14,092; observed mean `z^2` 1.277; null 99th percentile 1.140; p .0001; forecast 996 of 1,000;
control 20 of 20; unplanted arm 2 of 20; the gate outcomes and the call.

GC2a: cells 596, observed 1.271 and p .0001 (named in the hypothesis).

Not deciding, judged by the same tolerances and reported: group rows (pair, language, first or
later), the other null and planted quantiles, GC2a counts other than cells, the GC2a gates.

## Verdicts

* supported: every deciding value matches and the gate outcomes and call follow.
* refuted: one deciding value fails, with the concrete case.
* undecided: a check cannot run. A paragraph mark out of order, or a counted line outside any
  paragraph, stops the recount and is reported.

## Loader convention of the time

`IT2a` and `GC2a` hold no `{`, `}`, `[`, `]` or apostrophe (counted in checks.csv). The braces
question (contents kept or deleted) cannot change a count here.

## Unstated steps

Listed in README.md after the recount, each with the reading used above, and then compared with the
reviewed code once the counts are saved.

## Commands

```
bash scripts/t1692_run.sh DL <work> <hashseed>     # cells, null, plant, then report
python3 -I -B scripts/t1692_report.py <work> results/t1692
```

`DL` is the data folder (`dl/`). The solver is not used (`git log -1 --format=%h -- solver` gives cc754e5b,
the base commit). Python 3.13 here, standard library only, `nice -n 10`, at most 4 processes.
