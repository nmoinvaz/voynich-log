# T1507: recount of T711

**Supported.** All 453 deciding values match, both gates pass (20/20 hits, no unplanted call) and the
call is mixed. The 240 per-trial gate values, not deciding, match too.

| Reading | Openers marked | Internal marked | Informative pages | OR | 95% interval | Upper p |
|---|---:|---:|---:|---:|---|---:|
| ZL3b | 20/248 | 28/536 | 34 | 1.318 | 0.660-2.561 | .2273 |
| GC2a | 21/227 | 20/528 | 32 | 1.944 | 0.891-4.403 | .0365 |

The match is under the reviewed code's conventions (unstated.csv). With its sampler, every table
value agrees at the printed digits. With this recount's own samplers, all 142 compared draw-based
values are within tolerance.

The blind first pass (blind_keep.tsv) did not reproduce the counts. It had 2537 ZL and 2470 GC lines
against 1759 and 1631, because the line sample is not written out in T711's files.

## Exploratory: the opening slot after split removal

Found after the counts. Not part of the verdict.

The sample drops the first word of a continuing line as a presumed split fragment, including any
word never seen mid-line. The key is the first comma piece. An opener written `y,xxx` has the piece
`y`, which is common, so it stays. An unmarked `yxxx` seen only at line starts is removed. None of
the removed y or t openers has the mark: 0/154 in ZL and 0/134 in GC. The next word then counts as
the opener, which adds 20 and 18 unmarked eligible openers.

Taking the physical first word on the same lines (fragments.tsv):

| Reading | Openers marked | Internal marked | OR | 95% interval | Upper p |
|---|---:|---:|---:|---|---:|
| ZL3b | 20/382 | 28/556 | 1.03 | 0.50-2.00 | .48 |
| GC2a | 21/343 | 20/545 | 1.40 | 0.66-3.08 | .20 |

Both gates still give 20/20. Under T711's rule these rows would read no gap. The removal is biased
with respect to the outcome, so GC2a's p below .05 should not be taken as support for a gap. Some
removed words may be real fragments; this run does not sort them.

The call also moves with other inherited filters (ablate.tsv). Keeping paragraph-final lines gives
ZL OR 1.58 (p .0499) and GC 2.48 (p .0015). Dropping the next-line condition gives 1.58 (p .053) and
2.39 (p .003).

## Text slips

1. results/t711/README.md:44-45 says a missing first slot is never replaced by an internal word.
   After a split removal the second word takes the opening slot.
2. findings.csv:802 (F801) says there are too few informative pages after the second glyph. That holds
   for y and t only; o has 50 (ZL) and 38 (GC).

## What ran

Sources before the blind pass: T711, T704 and T680 reports and rows, F801, F765, F786, and the
one-line docstrings of the three scripts. No code of theirs was imported or run at any point.
The code of t711_gaps.py, t704_first.py, t680_spaces.py and their readers was read after the blind
counts were pushed.

From the worktree root, each under `nice -n 10`, all exit 0:

```sh
D=~/Source/voynich-log/dl/ivtff; T=results/t442/t442b_tables.json
python3 -I -B scripts/t1507_recount.py $D > results/t1507/blind_keep.tsv
python3 -I -B scripts/t1507_recount.py $D delete > results/t1507/blind_delete.tsv
python3 -I -B scripts/t1507_reviewed.py $D $T > results/t1507/reviewed.tsv
python3 -I -B scripts/t1507_fragments.py $D $T > results/t1507/fragments.tsv
python3 -I -B scripts/t1507_ablate.py $D $T > results/t1507/ablate.tsv
python3 -I -B scripts/t1507_checks.py
```

The blind keep pass, reviewed.tsv, fragments.tsv, ablate.tsv and checks.csv were each produced twice
and compared with cmp: identical. No value depends on set order, so no hash-seed sweep was run.
