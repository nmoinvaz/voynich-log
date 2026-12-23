# T1665 · Line-turn dittography (#1268): plan

Written before any value it judges. Base `55fe8698`. Python 3.14, standard
library, one process at `nice -n 10`. Measure only.

## Data and loader

- `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`. Both decide; each must agree.
- T404's loader (`t328_gap_junction.lines`): paragraph (`P`) lines of pages
  with a Currier language `$L=A` or `B`; first reading of `[a:b]`; braces
  dropped, contents kept; `,` and `<->` split words. Pages without `$L`,
  fRos included, are left out, as in T404.
- Three departures, chosen here:
  - `<~>` also splits words. T404 joins across it.
  - A token that is not plain `[a-z]+` (`?`, `@nnn;`, `'`) keeps its place as
    unreadable. T404 drops it, which would make the second-to-last word the
    "last word".
  - A line with no readable word stays in the list, so it is not bridged.

## Units and statistics

- Turn: lines `i`, `i+1` adjacent in the loader's list, same page, `i` not
  paragraph-end, `i+1` not paragraph-start, last word of `i` and first word of
  `i+1` both readable.
- Turn repeat: the two EVA strings are equal. O is their count.
- Null, as T404: each turn's next-line first word is drawn from the readable
  first words of the other non-paragraph-first lines of the page (itself, if it
  is the only one). Draws are independent per turn, so the null count is
  exactly Poisson-binomial with `p_i` = share of the pool equal to the last
  word. It is computed by dynamic programming; the 10,000 draws are taken from
  that distribution with `random.Random(1665)`. E = sum of `p_i`.
- `p = (1 + draws >= O) / 10001`, one-sided. The exact tail is printed beside
  it and does not decide.

## Controls, run first

1. Positive and negative, Latin: T404's pour (`t356_vertical_word.pour`, Latin
   Bible, `t231_naibbe_hybrid.clean`) into each transcription's lines;
   unreadable slots stay unreadable. Copy `k` of 20 starts at word
   `k * (len // 20)` and wraps, so neighboring stretches overlap.
   - Planted: `round(0.01 T)` turns, chosen without replacement, get the next
     line's first word replaced by the previous line's last word. Pass: p < .01
     in at least 18 of 20.
   - Unplanted: p < .01 in at most 1 of 20.
   - Both bars must hold in both transcriptions' line layouts. T404 poured into
     ZL only; this is stricter.
2. Power forecast from the null alone: 1,000 copies per transcription. In each,
   the readable first words of non-paragraph-first lines are shuffled within
   the page (no real turn adjacency survives), then 1% is planted as above and
   the full test runs on the copy. Pass: p < .01 in at least 970 copies, in
   both transcriptions. The share without the plant is printed and does not
   decide.

The controls script computes no observed count on the manuscript's own order.
Its outputs, with the turn counts, are committed before the score runs.

## Decision rule

- control-failed: any bar above fails. The manuscript is not scored.
- supported: O/E > 1 and p < .01 in both transcriptions.
- refuted: p > .05 and O/E <= 1.5 in both.
- mixed: otherwise.
- undecided (abstain): a transcription does not load, a bug stops the run, or
  two runs differ.

## Not deciding, only if scored

O/E and p by Currier language; near repeats (same glyph count, one glyph
substituted; glyphs are `cth ckh cph cfh ch sh` or a letter), with their own
O/E under the same null; within-line adjacent repeat O/E on the same pages
(expected from a shuffle of all the page's readable words); every turn repeat
with its locus.

## Risk noted before running

Running Latin seldom repeats a word at once. Its real turn repeats should sit
far below the shuffled-first-word E, so a 1% plant may only lift O back to
about E and the planted arm may fail. The bar stays as the issue fixed it.

## Commands

    sh scripts/t1665_run.sh controls   # controls and forecast
    sh scripts/t1665_run.sh score      # refuses unless the gates passed

Each runs twice (`PYTHONHASHSEED` 0 and 1) and compares bytes. No value depends
on set order.
