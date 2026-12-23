# T1601: do the generators reproduce the mid-line glyph drifts?

Issue #1204. A new test, not a recount. Rule and choices: [plan.md](plan.md).

## Verdict: control-failed

The hypothesis is neither supported nor refuted.

- Only `ch`/`sh` passed its control. On it, neither Naibbe nor Timm reproduces GC2a's drift: both D are
  near 0 and under their own null's 99th percentile.
- `o`/`qo` and `t`/`k` failed their controls. No text was scored for them.
- Gaskell's gibberish has no twin pairs, and junction model 3 is not available. Neither is covered.
- Closest text, as the rule defines it: **Timm**. It reproduces nothing, and is nearer only by
  0.054 against Naibbe's 0.058 from GC2a's `ch`/`sh` D.

![ch/sh D per text against GC2a's interval](score.svg)

## Positive and negative controls

20 planted and 20 unplanted within-line shuffled copies of the cut Timm text.

| Pair | Value | Bar | Seen | Result |
|---|---|---|---:|---|
| ch / sh | Timm twin pairs | at least 5 | 6 | passes |
| ch / sh | planted copies that reproduce | at least 18/20 | 18/20 | passes, at the bar |
| ch / sh | unplanted copies that pass T1600's bar | at most 1/20 | 0/20 | passes |
| o / qo | Timm twin pairs | at least 5 | 10 | passes |
| o / qo | planted copies that reproduce | at least 18/20 | 9/20 | **fails** |
| o / qo | unplanted copies that pass T1600's bar | at most 1/20 | 1/20 | passes |
| t / k | Timm twin pairs | at least 5 | 0 | **fails** |

## Scored: ch / sh

GC2a D is +0.0567, 95% interval +0.0422 to +0.0712 from 1,000 resamples of lines.

| Text | Twin pairs (bar 5) | D | D above text null q99 | Strata above 0 | Twins ahead (bar 2/3) | D in interval | Outcome |
|---|---:|---:|---|---|---|---|---|
| Naibbe | 8 | -0.0013 | no, q99 +0.0215 | no, -0.0024 | no, 2/8 | no | does not |
| Timm | 6 | +0.0024 | no, q99 +0.0203 | yes, +0.0023 | yes, 4/6 | no | does not |
| Gaskell | 0 | - | - | - | - | - | untestable |
| Timm uncut (not deciding) | 8 | -0.0079 | no, q99 +0.0205 | no, -0.0075 | no, 3/8 | no | does not |
| Timm poured (not deciding) | 8 | -0.0087 | no, q99 +0.0214 | no, -0.0085 | no, 2/8 | no | does not |

The target, +0.0542, is over 2.5 times Naibbe's and Timm's q99. Both had the power to show it.

## Line edges

| Text | How cut to the template | Line edges of its own |
|---|---|---|
| Naibbe | poured into GC2a's lines | **none** |
| Timm | its own lines, each cut to the template's word count | starts yes; an end only where not cut |
| Timm uncut | its own lines, whole | yes |
| Timm poured | poured into GC2a's lines | **none** |
| Gaskell | as written, lines as given | yes |

D leaves out each line's first and last word. In a poured text the words left out are arbitrary ones.
Naibbe is 162 words short of the template, so the last 15 template lines are left out.

## What the plan got wrong

- **The control rested on Timm's own twins.** Timm has no `t`/`k` twins, while Naibbe has 16 and 18 for
  `o`/`qo`. Timm's `o`/`qo` null q99 is +0.0294, so the +0.0335 target is only 1.14 times it, under
  T1607's 1.5 power rule. A gate that could measure those two pairs needs a different carrier for the
  plant. The bar was not changed.
- **"Stop the scored part" has two readings.** The plan, pushed before any value, stops scoring pair by
  pair, so `ch`/`sh` was scored. Read strictly, one failed control stops all scoring and the `ch`/`sh`
  rows would not count. The verdict is control-failed either way.
- **The issue says "a copy", the plan used 20.** With the first copy alone, the gates come out the same:
  `ch`/`sh` reproduces (D +0.0588), `o`/`qo` does not (D +0.0278), `t`/`k` has no twins.
- **Wrapper name.** The plan calls it `scripts/t1601.py`. It was renamed to `scripts/t1601_run.py` to fit
  the `t1601_*` pattern. Only its usage line changed.

Junction model 3: `results/t213.md` names neither its script nor its seed, so it was not generated.
`tasks.csv` and `README.md` do name `scripts/t213_model3.py`, with seeds as code defaults. A later task
could score it.

## Commands

Python 3.14, standard library, `nice -n 10`, `PYTHONHASHSEED=0`. `<dl>` is the repository's `dl`,
`<research>` the voynich-research checkout.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1601_run.py check` | 0 |
| `python3.14 -B -s scripts/t1601_run.py texts <dl> <research>` | 0 |
| `python3.14 -B -s scripts/t1601_run.py pairs <dl> <research>` | 0 |
| `python3.14 -B -s scripts/t1601_run.py control <dl> <research>` | 0 |
| `python3.14 -B -s scripts/t1601_run.py score <dl> <research>` | 0 |
| `python3.14 -B -s scripts/t1601_graph.py` | 0 |
| `bash scripts/t1601_repeat.sh <dl> <research> <scratch>` | 0 |

The repeat remade the texts, pairs, control and score files under `PYTHONHASHSEED` 0 to 4. All 20 runs
exited 0 and every file matched byte for byte (`differences: 0`), so there is no spread to report.
