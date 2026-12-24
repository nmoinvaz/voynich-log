# T1752: do scribes' consecutive pages lean alike, with all manuscripts' page pairs pooled?

**Verdict: supported.** Consecutive pages of the medieval scribes lean alike in how much they abbreviate,
far beyond what page order shuffled within each manuscript gives. One manuscript, H1, holds 80% of the
pooled statistic, but the result also holds without it and with scribe and work held. Rule and choices:
[plan.md](plan.md).

![Mean product of consecutive pages' z, pooled and per manuscript, against its null](t1752.svg)

## Deciding values

11 manuscripts, 1,713 scored pages, 1,661 consecutive pairs.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Size check, page leans independent | 14 of 1,000 | at most 20 | passed |
| Size check, `z` independent | 7 of 1,000 | at most 20 | passed |
| Power forecast, AR(1) `z` at .3 | 1,000 of 1,000 | at least 970 | passed |
| Positive control | 20 of 20 | at least 18 | passed |
| Pooled `p` | .0001 | below .01 | **supported** |

The observed mean product is 7.73. The null has median -0.09 and 99th percentile 1.34, and none of the
10,000 orders reaches the observed value. Pearson's `r` over the same pairs is .850.

## Not deciding

| Reading | Pairs | Mean product | Null q99 | `p` | `r` |
|---|---:|---:|---:|---:|---:|
| All 11 (decides) | 1,661 | 7.73 | 1.34 | .0001 | .850 |
| Without H1 | 1,542 | 1.70 | 0.24 | .0001 | .560 |
| Herne only | 1,632 | 7.87 | 1.35 | .0001 | .853 |
| Herne, scribe and work held | 1,630 | 1.15 | 0.17 | .0001 | .451 |
| Herne, scribe and work held, without H1 | 1,511 | 1.14 | 0.17 | .0001 | .460 |
| Herne, hand-made pages | 227 | 4.10 | 1.16 | .0001 | .770 |
| Herne, machine-read pages | 1,346 | 7.96 | 1.47 | .0001 | .853 |
| `V` of at least 2 in place of 5 tokens | 852 | 14.85 | 2.68 | .0001 | .899 |

Leaving out any other single manuscript leaves `p` at .0001.

| ID | Pairs | Mean product | Null q99 | `p` | `r` | Share of pooled sum |
|---|---:|---:|---:|---:|---:|---:|
| H1 | 119 | 85.91 | 18.23 | .0001 | .981 | 79.6% |
| H13 | 183 | 5.21 | 1.24 | .0001 | .674 | 7.4% |
| H5 | 81 | 9.97 | 2.83 | .0001 | .857 | 6.3% |
| H12 | 441 | 1.01 | 0.26 | .0001 | .429 | 3.5% |
| H11 | 104 | 2.59 | 1.47 | .0002 | .602 | 2.1% |
| H4 | 116 | 0.50 | 0.28 | .0001 | .351 | 0.4% |
| H9 | 80 | 0.51 | 0.37 | .0009 | .323 | 0.3% |
| H7 | 404 | 0.06 | 0.12 | .086 | .065 | 0.2% |
| H3 | 104 | 0.20 | 0.23 | .022 | .183 | 0.2% |
| D4 | 9 | 0.11 | 0.42 | .240 | .230 | 0.0% |
| D1 | 20 | 0.01 | 0.70 | .372 | .005 | 0.0% |

**Planted power through labels.** With page leans of SD .6 log-odds following an AR(1) series at .3, 200
of 200 copies have `p` below .01. The test would see a lean of that size carried over the page turn.

**The Voynich.** T1701's `IT2a` pooled consecutive `r` is .459, its far-pair `r` .139 and `D` .320. These
are not the same quantity as anything above: T1701 pools five classes and holds quire and Currier
language.

## Seen after the score

H1's `r` of .981 asked for a look. H1 is two blocks with one change of both scribe and work
(`h1.json`, `scripts/t1752_h1.py`).

| Block | Folios | Pages | Mean `z` | SD `z` |
|---|---|---:|---:|---:|
| 1 | 2r to 42v | 82 | 6.34 | 1.65 |
| 2 | 44r to 63r | 39 | -13.31 | 1.83 |

The raw H1 value is therefore the gap between two hands or texts, not a habit carried over one page turn.
The plan named this risk before any value. Both readings give the same verdict: the pool without H1 has
`p` .0001, and so does the pool with scribe and work held.

The plainest single case is H4: hand-made throughout, one scribe and one work, `r` .351, `p` .0001.

## What this does not show

* That the likeness is a habit carried over the page turn in particular. The null shuffles all of a
  manuscript's pages, so a slow drift over many pages, or a block of like pages, also counts. T1701's `D`
  subtracts far pairs for this reason. No far-pair contrast was made here.
* A scribe's lean apart from a transcription's. Most Herne pages are machine readings. The hand-made
  pages pass too, but that reading does not hold scribe or work.
* Anything about Latin scribes, and little about German ones: D1 and D4 have 29 pairs and 3 twins each.
* That the Voynich is ordinary. It shows that consecutive-page likeness alone is not special to it.

## Notes on the plan and the brief

* The assignment message named the IVTFF files as the loader. The corpus is T1736's medieval
  manuscripts, so no IVTFF file is read.
* "Admitted" was read as passing T1736's forecast. It only bears on H8, with 1 pair.
* "Page leans independent across pages" was read both ways, and both pass.
* The issue's statistic does not scale a manuscript's `z`, so one manuscript with large `z` weighs most of
  it. A rule that pools correlations, or holds scribe and work, would not have this weakness.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1752_pool.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh list <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh size <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh forecast <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh control <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh score <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1752_run.sh power <dl> results/t1752 <scratch>` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1752_h1.py <dl> results/t1752` | 0 |
| `sh scripts/t1752_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1752_plot.py` | 0 |

The repeat makes `manuscripts.json`, `size.json`, `forecast.json`, `control.json`, `score.json`,
`power.json` and `h1.json` again under `PYTHONHASHSEED=1`. All seven are byte-identical. No value depends
on set order. The loader checked every hash in T1616's `SHA256SUMS` on each run that read the corpus.
