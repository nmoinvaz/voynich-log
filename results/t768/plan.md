# T768 plan: does the vertical echo follow the word above or the word with the same index? (issue #371)

Written and committed with the script and fixture before any echo rate, difference or interval. Computed before it, and only these: the fixture and seven mutations, the pair reproduction (`repro.json`, row equality only), and the power gate, which shuffles lower first glyphs and never reads an observed echo.

## Question

Item 6: a word's first glyph repeats that of the word straight above it a little more than chance (O/E 1.10). A scribe who glances up sees the word whose glyphs lie above this word's position. A process that fills word slots by number would follow the word with the same index in the line above. The two partners are often the same word. The test uses only words where they differ.

## Units (ZL3b-n primary, IT2a-n beside; section B decides, A beside)

Lines, paragraph rule, gap rule and strata are item 6's, unchanged: `t328_gap_junction.lines`, `t357_null_audit.same_para` and `ok` (both lines of a pair in one paragraph, neither with a `<->` gap), stratum (page, fifth of the lower line, line parity) as in T358. A cell is one reading and one section (layout A or B of the page).

For each mid-line word of the lower line (not first, not last; index k from 1 to n-2) two partners in the line above:

* Offset partner: `t348_vertical_avoid.cover` at the glyph offset of this word's first glyph, where offsets count glyphs and one per space (`offsets`). A position on a space belongs to the word before it. A position past the line end belongs to the last word. These are item 6's d = 0 pairs; `repro.json` checks that every non-first word's offset pair equals `t357_null_audit.collect(...)["d0"]` row for row in all four cells.
* Index partner: the word with the same index k. A word with no word k above has no index partner and drops out.

Unit: a mid-line word with both partners whose partners differ (index of the offset partner is not k).

## Statistic

Hit: the lower word's first glyph (one token, `ch` is one glyph) equals the partner's. For each partner, O/E is the hits over the exact exchange expectation, the sum over strata of n_up(g) n_lo(g) / n_stratum (T692's `fast_peak` form of T357's null). The statistic is the paired difference

d = O/E(offset partner) - O/E(index partner).

* Exchange check: 10,000 draws that exchange lower first glyphs within strata (the same as exchanging partners within line pairs on the page), `numpy.random.default_rng(768)`. It gives the null mean and sd of d, and a z and tail p. It does not set the call.
* Interval: 2,000 whole-page bootstrap draws on the units, `default_rng(768)`, percentiles 2.5 and 97.5. Each draw recomputes both O/E from page sums.

## Power gate (first)

Per cell, 20 copies (`default_rng(768000 + i)` for the exchange): each copy exchanges the cell's lower first glyphs within strata, then replaces each unit's lower glyph with its offset partner's glyph with probability q. q is found by 14-step bisection so that three calibration copies reach O/E 1.10 on the offset partner (the echo item 6 reports). The plant changes the lower glyph, so it raises the index partner's O/E wherever the two partners share a glyph. A copy is detected when the bootstrap interval of d lies above 0. Fewer than 16 of 20 detected in the deciding cell (ZL3b B) is untestable. The other cells carry their own gate.

Beside the rule, same code: false positives on 20 unplanted exchanged copies (interval above 0, and below 0), and the same plant on the index partner (interval below 0 counts as detected), which says whether an "index" call could have been seen.

## Call (ZL3b, section B)

| Call | Rule |
|---|---|
| untestable | gate detects fewer than 16 of 20 |
| glance | d interval above 0 |
| index | d interval below 0 |
| neither | interval includes 0 |

Sections A and IT2a take the same rule with their own gate and are reported beside.

## Beside

All mid-line words with both partners (partners equal or not): O/E of each partner and the difference. No call.

## Run

`scripts/t768_echo.py` phases `fixture`, `repro`, `gate`, `score`, `report` through `scripts/t768_run.sh`. Fixture mutations: `cut` (gate 16 to 15), `space` (offsets ignore spaces), `same` (keep equal partners), `last` (keep last words), `sign` (difference reversed), `plantidx` (offset plant aims at the index partner), `idxshift` (index partner one word along). Each must fail the fixture. Gate before score; the gate is committed before `score` runs.
