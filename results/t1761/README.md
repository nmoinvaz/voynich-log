# T1761: do an ordinary scribe's different abbreviable words lean together on a page?

**Verdict: supported.** A page on which a scribe abbreviates one set of words more also abbreviates a
disjoint set more. The mean product of the two sets' page `z` is .846. None of 10,000 permutations reaches
it (p = .0001).

Issue #1367, T1755's test with a planted correlation of .4 in place of .3. Method and rule:
[plan.md](plan.md), pushed before any value it judges. Only real manuscripts are counted. Nothing is
decoded.

![Each manuscript's mean product against its null](t1761.svg)

## Deciding values

11 manuscripts, 1,455 scored pages of 1,815, in 16 manuscript, scribe and work groups.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Sets and page counts | byte-identical to T1755's | | |
| Size check, set leans independent | 11 of 1,000 | at most 20 | passed |
| Power forecast, set leans correlating at .4 | 989 of 1,000 | at least 970 | passed |
| Positive control | 20 of 20 | at least 18 | passed |
| Pooled `p` | .0001 | below .01, above .05 | **supported** |

The observed mean product is .846. The null's 99th percentile is .134 and its largest value .244.
Pearson's `r` between `z1` and `z2` over the pages is .43.

## Reported, not deciding

| Reading | Pages | Mean product | Null 95th | `r` | `p` |
|---|---:|---:|---:|---:|---:|
| Pooled (decides) | 1,455 | .846 | .095 | .43 | .0001 |
| Without H1 | 1,334 | .765 | .098 | .40 | .0001 |
| Herne hand-made pages | 242 | .589 | .214 | .32 | .0001 |
| Herne machine-read pages | 1,183 | .856 | .107 | .44 | .0001 |
| Manuscript only as the stratum | 1,456 | 4.534 | .538 | .80 | .0001 |
| Manuscript-wide shares, scribe and work held in the null | 1,456 | 4.534 | 3.885 | .80 | .0001 |

The last two rows share one observed value. Its null mean is 3.80 once scribe and work are held, so most
of the 4.53 is the difference between scribes and works. The plan holds them for that reason.

With the correlation planted on `z` itself, 1,000 of 1,000 copies have `p` below .01 (`zplant.json`).

## Each manuscript

| ID | Pages | Mean product | `r` | `p` | Share of pooled sum |
|---|---:|---:|---:|---:|---:|
| H13 | 184 | 2.183 | .59 | .0001 | 32.6% |
| H12 | 441 | .718 | .42 | .0001 | 25.7% |
| H1 | 121 | 1.737 | .65 | .0001 | 17.1% |
| H11 | 107 | 1.738 | .59 | .0001 | 15.1% |
| H5 | 81 | 1.069 | .36 | .0006 | 7.0% |
| H4 | 116 | .253 | .21 | .0109 | 2.4% |
| H9 | 64 | .202 | .16 | .1003 | 1.0% |
| D1 | 18 | .572 | .39 | .0997 | 0.8% |
| H7 | 247 | -.038 | -.04 | .8112 | -0.8% |
| H3 | 75 | -.150 | -.13 | .8618 | -0.9% |
| D4 | 1 | | | | |

Five of ten testable manuscripts are below .01. H3 and H7 show no shared lean. T1755's page counts gave
them 1.9% and 0.7% of the expected signal (`../t1755/weight.json`), so their zeros say little. The result
does not show that every scribe does this.

## What this means for the Voynich

A shared page lean across different words is found in ordinary scribal abbreviation. The Voynich's lean
across different twins (T1712, T1716) is therefore no evidence, by itself, of something special to this
manuscript.

It does not show that the Voynich's twins are abbreviations. The Voynich's mean products (.41 to 1.04)
pair single twins or classes under another null, so their size cannot be compared with .846.

## What this does not show

* Why a page leans. A habit about words and one about room on the page both give a shared lean, and so does
  a change of exemplar over a few pages.
* That transcription plays no part. Most Herne pages are machine readings. The hand-made pages also pass,
  but their expansions are not hand-checked.
* Anything about Latin scribes, who are not tested.

## Notes on the plan and the brief

* The assignment message says to run the positive control first. The issue puts the size check and the
  forecast ahead of it, so they ran first. The control still came before any manuscript was scored.
* The assignment message names the IVTFF files as the loader. The corpus is T1736's medieval manuscripts,
  so no IVTFF file is read.
* The plan moved all five seeds to the 1761 family, since the issue names one seed.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1761.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh counts <dl> results/t1761 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh size <dl> results/t1761 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh forecast <dl> results/t1761 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh control <dl> results/t1761 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh score <dl> results/t1761 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1761_run.sh zplant <dl> results/t1761 <scratch>` | 0 |
| `python3.14 -B -s scripts/t1761_plot.py` | 0 |
| `sh scripts/t1761_repeat.sh <dl> <scratch>` | 0 |

The repeat makes `sets.json`, `pages.json`, `size.json`, `forecast.json`, `control.json`, `score.json` and
`zplant.json` again under `PYTHONHASHSEED=1`. All seven are byte-identical. No value depends on set order.
The loader checked every hash in T1616's `SHA256SUMS` on each run that read the corpus.
