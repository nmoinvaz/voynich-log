# T1626 plan: does fading ink toward the line's end make the drift?

Issue #1229. A new test, not a recount. T1607 found that mid-line `ch`, `o` and `t` words sit further
right than their `sh`, `qo` and `k` twins. The competing cause tested here: the pen fades along the line,
so a transcriber reads the fine strokes (sh plume, q tail, k loop) less often toward the right.
No decoding: readings and word positions are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- T1607: the twin lists and, for all words of each file, D per pair in GC2a and ZL3b (ZL3b +0.0542,
  +0.0335, +0.0389). ZL3b's D on all words is therefore roughly known.
- F812: only 14-22% of lines are clean in all three readers. T1452: ZL3b has 695 doubt events.
- For this plan: notation counts in the three files (marks, brackets, 41 GC2a `!` words). No position,
  no clean-word count and no doubt rate has been computed.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `results/t1607/pairs.json` | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |

## Loader

- Lines: paragraph loci with locator `@` or `+` in ZL3b. IT2a and GC2a are matched on page and locus
  number, whatever their locator.
- Words: `t1600.load` with `keep_places=True`, so T1607's splitting (`.`, `,`, `<->`, `<~>`), its
  v101-to-EVA rendering of GC2a and its drop rule (`?`, and `!` in GC2a) apply.
- Choice: an unreadable word keeps its place. T1607's deciding loader removed it, but a `?` is one of the
  doubt marks counted here. A line needs 4 word places.
- Rightwardness r = index / (places - 1). Mid-line: neither first nor last. Thirds: index
  `min(2, floor(3 * index / (places - 1)))`.
- Twin lists: ZL3b's lists in `results/t1607/pairs.json` (17 ch/sh, 24 o/qo, 23 t/k), made from type
  counts alone. Not remade.

## Doubt marks and clean words

- A ZL3b doubt mark is an alternative reading `[a:b]` or a `?`. Uncertain spaces (`,`), ligature braces
  and comments are not doubt marks. ZL3b's first alternative is the reading.
- An aligned line has its locus in all three readers with equal word counts, and 4 places or more.
- A clean word has no `?` and no bracket in ZL3b, and the same EVA string in all three readers at the
  same index of an aligned line.
- All words: every ZL3b word without `?`, on the aligned lines. Both D use these same lines.

## Statistics

**Power (first).** Per pair, the clean mid-line tokens of the A twins and of the B twins, on aligned
lines. A pair with fewer than 30 in either is `undecided` and goes no further. No position is read.

**(1) Doubt slope.** Choice of glyph occurrences, as T1607 defines the pairs: word-initial `ch` or `sh`;
word-initial `o` or `qo`; every `t` or `k`, benched ones included. Mid-line words of all ZL3b paragraph
lines (not only aligned ones, since the statistic needs ZL3b alone).

- Choice: an occurrence is touched when a bracket's span overlaps it, or a `?` stands right beside it.
- The slope is the least-squares slope of the touched indicator (0/1) on the third's midpoint (1/6, 1/2,
  5/6), over all occurrences. Unit: change in the share touched per line length.
- Interval: 1,000 bootstraps of lines, `random.Random(1626)`, percentile 95% (25th and 975th smallest).

**(2) Clean ratio.** T1600's D (mean r of A minus B within twin pairs, weighted by n(A) + n(B)) on clean
words, divided by D on all words. A twin pair counts where both twins have a mid-line token in that set.

- Interval: the same 1,000 line bootstraps of the aligned lines, both D from each draw.
- Choice: a draw with D(all) at or below 0, or no D(clean), counts as minus infinity for the low end and
  plus infinity for the high end. If D(all) itself is at or below 0, the pair is neither kept nor faded.

## Controls, scored before the manuscript

**Positive.** One planted copy per draw, 20 draws, seeds `1626:plant:K`. Each pair occurrence in a
mid-line word is altered with probability 0.10 x r: `sh` to `ch`, `qo` to `o`, `k` to `t` (`ckh` to
`cth`). Each altered word then gets a doubt mark with probability 0.5, on its altered glyphs.

The issue does not say which readers the altered copy changes. Both readings are run.

- **Shared (deciding).** All three readers see the faded stroke. ZL3b takes the altered reading and,
  where IT2a and GC2a agreed with it before, they agree still. Only the added mark removes a word from
  the clean words. Choice made because fading is on the page, and because under the other reading the
  agreement rule removes planted words by construction.
- **ZL-only (reported).** Only ZL3b is altered, and agreement is recomputed.

A draw passes for a pair when its slope interval is above 0 and its clean ratio interval is below 1.
Bar: at least 18 of 20.

**Negative.** Choice, two shams on the unplanted manuscript, 20 draws each.

- Slope: mid-line words are shuffled among the mid-line places of their line, keeping their marks. Bar:
  slope interval above 0 in at most 2 of 20. Seeds `1626:slope:K`.
- Ratio: clean flags are shuffled among the readable mid-line words of each aligned line. Bar: ratio
  interval below 1 in at most 2 of 20. Seeds `1626:ratio:K`.

The sham ratio does not show the real clean D. The planted copies do carry the manuscript's own drift and
marks, as the issue's "a copy" requires, so they give a rough sight of the real values. No bar moves.

## Verdict

Choice: each pair has its own gate, as in T1607.

| Pair status | Condition |
|---|---|
| undecided | fewer than 30 clean twin tokens in either form |
| control-failed | positive under 18 of 20, or either negative over 2 of 20 |
| kept | ratio interval includes 1 and excludes 0.5 |
| faded | ratio interval below 1 and doubt slope interval above 0 |
| neither | otherwise |

| Verdict | Condition, first that holds |
|---|---|
| supported (the drift is the scribe's choice) | at least 2 pairs kept |
| refuted (fading makes part of it) | at least 2 pairs faded |
| control-failed | at least 2 pairs ungraded, any of them control-failed |
| undecided | at least 2 pairs ungraded |
| mixed | otherwise |

If fewer than 2 pairs pass their control, no manuscript value is scored. Otherwise only the passing pairs
are scored. The issue's words "the test is control-failed" could also mean that any one failing pair sinks
the test; the README will give the result under that reading too.

If the deciding (shared) control passes, the ZL-only control has no say. If it fails and the ZL-only one
passes, the verdict stays control-failed.

## Reported, not deciding

- The share of ZL3b `ch`/`sh`-initial mid-line words that IT2a, and GC2a, read with the other of the two,
  and the share they read differently at all, by third, on aligned lines.
- The doubt share by third, brackets and `?` apart, and the slope on aligned lines only.
- Counts: aligned lines, clean words, lines clean throughout.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1626.py check
python3.14 -B -s scripts/t1626.py counts  <dl>
python3.14 -B -s scripts/t1626.py control <dl>
python3.14 -B -s scripts/t1626.py score   <dl>
bash scripts/t1626_repeat.sh <dl> <scratch>
```

The counts are committed before `control`, and the control before `score`. Outputs are then made again
under `PYTHONHASHSEED` 0 to 4 and compared byte for byte.
