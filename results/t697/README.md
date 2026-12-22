# T697 · The early rise depends on including word 2

**Exploratory.** Both ZL sections meet the [word 2 rule](plan.md). On the same lines,
the first-third slope is positive with word 2 included. Both page intervals include
zero when the fit starts at word 3. The paired change is negative in each section
with its entire interval below zero. Using the original T688 baselines leads to the
same classification.

| ZL | Original | Lost | Matched | From word 2 (95% interval) | From word 3 (95% interval) | Paired change (95% interval) |
|---|---:|---:|---:|---|---|---|
| A | 525 | 91 | 434 | +0.807 (+0.387 to +1.228) | +0.029 (−0.532 to +0.530) | −0.778 (−1.512 to −0.134) |
| B | 1,043 | 44 | 999 | +0.566 (+0.267 to +0.865) | −0.246 (−0.553 to +0.057) | −0.812 (−1.221 to −0.388) |

![First-third slopes with two starting positions for all six readings](t697.svg)

[All tables](tables.md) cover the frozen 17 comparison manuscripts and the six readings.
They include original slopes, losses, matched slopes, changes and the second-word
length contrasts on both samples. See also [T688](../t688/README.md) and
[the manuscript sources](../t652/sources.md).

## How short is word 2?

On the matched ZL lines, word 2 averages about a quarter of a glyph shorter than the
interior mean in A and about a sixth shorter in B. The comparison averages each
line's difference equally. Its original interior includes word 2 and ends at the
penultimate word.

| ZL | Glyphs (95% interval) | Text SDs (95% interval) |
|---|---|---|
| A | −0.240 (−0.359 to −0.126) | −0.154 (−0.230 to −0.081) |
| B | −0.149 (−0.243 to −0.058) | −0.094 (−0.153 to −0.037) |

All six matched Voynich intervals for that difference are below zero. The same
holds for H7, H11 and H12 among the comparison manuscripts. Some manuscripts lose
many lines. For example, H4 retains only 63. These are descriptive comparisons.
All readings describe the same pages.

## Scope

The question followed T688's secondary result. Keep its texts and fixed standard
deviations. A valid fit requires four interior words, so lines with only six
retained words drop from both matched fits. No new text-level minimum applies.
For each fit, scale the interior from zero to one and fit positions up to and
including one third. Length is measured in text SDs. A slope is the fitted change
per unit of relative position. Average line slopes equally, and take percentile
intervals from 2,000 whole-page resamples. For the paired change, resample the
line differences on the same pages.

Removing word 2 also moves the first-third boundary. The fit may cover different
words, sometimes just two. These data support a short second word and a weaker
early rise when the fit starts later. They cannot establish that the remaining
slope is zero or that word 2 alone causes the pattern.

## Controls and reproduction

Before any new measurement, the imported T688 code reproduced its frozen gate and
complete tables byte for byte. The local reporting path also matched every original
first-third slope and interval at published precision. Artificial lines distinguished
a dip at word 2 from a continuing rise. Each deliberate error exited nonzero.

| Option | Check |
|---|---|
| `--mutate=minimum` | Insufficient remaining words |
| `--mutate=retain` | Second word erroneously retained |
| `--mutate=mean` | Word 2 missing from its reference mean |
| `--mutate=touch` | Interval touching zero |
| `--mutate=tables` | Complete T688 table reproduction |
| `--mutate=baseline` | First-third baseline and interval |

Run from the worktree root with the T688 cache and NumPy. A fresh process
reproduced the tables byte for byte.

```sh
nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t697_second.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t697/tables.md -
nice -n 10 python3 -I -B scripts/t697_graph.py
```
