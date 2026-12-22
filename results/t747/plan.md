# T747 plan: do full paragraph-final lines end like crowded lines?

Manuscript statistics only. No reading or decoding is attempted. Written before any observed odds. Code: `scripts/t747_final.py`.

## Hypothesis

A scribe who reaches the right edge of a line with words left squeezes them in. Crowded B lines end in -m and in one-glyph words more often (F086, F170). Paragraph-final lines as a whole use -m far less (F127). Full final lines carry extra doubtful marks per gap (T740, F832). If those marks come from crowding, the last word of a full final line should end in m or be one glyph more often than the last word of a middle line with the same word count on the same page. If the marks come from something else, it should not.

Favored over the strongest alternative (the excess marks come from the page, the hand or the line length, not from crowding): only an excess that survives stratifying by page and word count favors crowding. Refuted for this outcome: an interval that includes 1 and ends under 1.5.

## Data

ZL3b-n primary, IT2a-n beside. Both read with the archive's IVTFF reader (`t442_ivtff.read`) from `voynich_20261028/data/`. Page language (A or B) comes from the ZL3b page header for both readings. B decides. A and all pages are reported beside.

- Paragraph lines: loci whose type starts with P and that hold at least one word. Word count = number of words on the line, readable or not (a word split by `,`, `.` or a `<~>` break counts twice, as in T735 and T740; only the reproduction joins `<~>` pieces, as t089 does).
- Roles by T735's `positions` over all P loci of the reading: First, Final, single (both), Middle. Single-line paragraphs are excluded from every group. First lines are excluded from the main contrast and shown in the descriptive table.
- Page median = median word count over the page's paragraph lines (all roles).
- Full final line: Final line with word count >= its page's median. Short final line: Final line below it.
- Readable last word: the last word on the line matches `[a-z]+` after cleaning. Lines without one are dropped from outcome counts but still count in the page median.
- Outcome (primary): the last word ends in `m`, or is one glyph (`vx.glyphs`). Beside: ending in `m` alone and one glyph alone.

## Statistic

Mantel-Haenszel odds ratio, full final lines (exposed) against middle lines, strata = (page, word count). Per stratum a,b = exposed with, without the outcome; c,d = middle with, without; n = a+b+c+d. OR = sum(a d / n) / sum(b c / n). Interval: resample pages with replacement 2,000 times, `Random(747)`, ratio of the page sums, 2.5th and 97.5th percentiles; empty draws are dropped and counted. The same statistic for short final lines against middle lines.

## Gate (fixed first)

On the decider (ZL, B) and beside on IT2a B, ZL A and IT2a A. 20 copies each. A copy keeps every stratum's lines and exchanges the outcome labels among the full final and middle lines of the stratum (odds 1 by construction). It then plants crowded endings: each full final line without the outcome gains it with the probability that lifts the stratum's odds for full final lines by 1.5 (p1 = 1.5 p0 / (1 + .5 p0), p0 = the stratum's pooled rate). A copy is detected when the interval's lower end is above 1. A reading and sample is testable when at least 16 of 20 copies are detected. Controls: 20 unplanted exchanged copies, reporting how many have the lower end above 1 (false alarms) and how many have the upper end under 1.5 (whether "not crowded" can be reached at all; diagnostic, not a gate). The gate uses the lines' outcome margins per stratum and no observed final-against-middle odds. The score phase stops and computes nothing if ZL B is not testable. Gate output, script and plan hashes are written to `gate_lock.txt` before scoring.

## Decision (ZL, B, full final against middle, primary outcome)

- Crowded: interval lies above 1.
- Not crowded: interval includes 1 and its upper end is under 1.5.
- Mixed: anything else (this includes an interval wholly below 1, which would be read as the opposite sign).
- Untestable: gate below 16.

IT2a B is reported beside and does not change the verdict.

## Beside (descriptive, no decision)

- Same odds for short final lines.
- Samples A and all pages for both readings.
- Outcome split into ends-in-m and one-glyph.
- Doubtful marks: among full final lines (ZL only), lines with a doubtful comma gap against lines without, read through T735's loader (`t735_lines.read`; lines with no usable gap are absent there). Stratified by page and word count, and by page only (chosen now because word-count strata will be sparse). Not gated.
- Outcome shares by group (first, middle, full final, short final).

## Reproduction first

F086 through this script's loader: line-final -m share of B lines of 3-6 words against 10+ words, readable words only (the `t089_end_forms.py` convention). Target 7.7% and 23.5% on 378 and 1,353 lines (F086). A rerun of t089 on the current archive gives 7.9% and 23.6% on 381 and 1,341, so the loader must match the rerun exactly and the drift to F086 is stated.

## Anything else

Any grouping, cut or outcome added after seeing a result is labeled exploratory.

## Outputs

`results/t747/`: `plan.md`, `repro.md`, `fixture.log`, `gate_*.json`, `gate_lock.txt`, `score_*.json`, `tables.md`, `README.md`, `t747.svg`.
