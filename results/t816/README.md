# T816 · How stable is the bar from 20 shuffles?

[Issue 419](https://github.com/nmoinvaz/voynich-log/issues/419) · [Plan](plan.md) ·
[All cells](tables.md) · [Batch values](batches.csv) · [Draws](draws/)

**Supported by the registered rule.** Both original B readings are draw-dependent.
With a new batch of 20 shuffles the same text sometimes fails to clear the threshold.
With 1,000 shuffles, every B count exceeds the estimated 95th percentile. Each also
exceeds the upper end of its bootstrap interval.

The most striking reversal is V1 in ZL3b. It was the only B miss in T813. Its original
bar exceeded the observed count, while every fresh batch puts the bar below that count.
V4 has the same observed count. The long-run thresholds for the two layouts differ
by only one window. A single batch can make the difference between layouts look
much larger. The registered calls in T790 and T813 stay as recorded.

![Batch spread and long-run thresholds in B](spread.svg)

| B layout | X | Original bar | Median of 25 bars | Batch 5th–95th | Long bar | Bootstrap 90% interval | X above | Label |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL V0 | 120 | 114.50 | 113.80 | 107.35–120.72 | 116.05 | 116–118 | 23/25 | Draw-dependent |
| ZL V1 | 122 | 129.35 | 111.45 | 106.49–118.31 | 116.00 | 115–117 | 25/25 | Stable above |
| ZL V2 | 120 | 110.20 | 110.20 | 106.29–119.93 | 115.00 | 114–117 | 23/25 | Draw-dependent |
| ZL V3 | 120 | 111.70 | 113.35 | 107.10–119.91 | 114.00 | 113–116 | 23/25 | Draw-dependent |
| ZL V4 | 122 | 114.25 | 116.05 | 107.45–124.84 | 117.00 | 115–118 | 22/25 | Draw-dependent |
| IT V0, V1 | 112 | 109.20 | 107.05 | 102.01–115.35 | 110.00 | 109–111 | 19/25 | Draw-dependent |
| IT V2, V3, V4 | 112 | 105.25 | 106.40 | 101.29–113.85 | 110.00 | 108–111 | 22/25 | Draw-dependent |

V0 is the original. V1 selects all second branches. V2 treats dropped question-mark
words as barriers. V3 treats all omitted words as barriers. V4 selects second branches
before adding question barriers. X counts three-word windows whose exact words also
occur on another page in the same cell. A bar is the linear 95th percentile of shuffled
counts. We require X strictly above the unrounded bar.

## What the uncertainty means

The batch range describes the spread of the short-run threshold. The bootstrap
interval describes uncertainty in the long-run threshold for that fixed input.
It uses the 5th and 95th percentiles of 2,000 resampled estimates, each from
1,000 counts sampled with replacement. Neither interval describes variation
between manuscripts.

A stable-above label requires at least 24 successful batches out of 25. Stable
below permits at most one. The share measures sensitivity to the random draws.
It gives no probability for a manuscript hypothesis. Even 25 successes cannot rule
out a further miss. These runs cannot partition the original reversal exactly
between layout and simulation effects.

## Reproduction

The [timing pilot](pilot.txt) ran T790's null with no observed statistic. It fixed
the batch count before the full run. [Frozen inputs](frozen.json) record the original
JSON hashes, seeds and layout keys. Each cell row gives the variant, reading,
cell, observed X, SHA-256 of its ordered streams and the draw file stem.

All 21 archived V0 outputs matched byte for byte, including controls. The six original
null arrays also matched at seed 790 through the new sampling loop. Each T813
manifest, cell size and observed count matched. The 30 requested cells reduce
to 21 distinct ordered inputs after equality checks. Equal IT2a streams use the same
file. Equal seeds across different layouts make the comparisons dependent.

Each draw file contains 25 independent batches of 20 and one separate run of 1,000
with a continuous random stream. The seeds in order are the batch seeds, long-run
seed and bootstrap seed. The run uses the unedited T790 null and T813 input wrapper.
The batch and long-run files were regenerated from scratch and compared by byte.
The deliberate failures check broken random-stream continuity and the strict tie rule.

From the root of a checkout with T813 merged, using the local input cache, run
the following. At the task's original branch point the T813 files are read from
the sibling main checkout. Keep the recorded pilot fixed on a replay.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t816_bar.py "$DATA" check
nice -n 10 python3 -I -B scripts/t816_bar.py "$DATA" sample all
nice -n 10 python3 -I -B scripts/t816_bar.py "$DATA" verify all
nice -n 10 python3 -I -B scripts/t816_summary.py
nice -n 10 python3 -I -B scripts/t816_graph.py
```

For separate workers use `pooled` and `split` in place of `all`. To repeat the
intentional failures, replace `check` with `--mutate=rng` or append `--mutate=tie`
to the summary command. Each must exit nonzero. To time the pilot separately use
`nice -n 10 python3 -I -B scripts/t816_pilot.py "$DATA"`.
