# T1657 plan: does the sh-then-q link cross a line break?

Issue #1260. A new test, not a recount. No decoding: word counts are measured.

Written and pushed before any letter of a next line's first word is used. "Choice" marks a step the
issue leaves open.

## What has been seen

- Within the line: T619 (F689), and T1652, a gap of +14.12 points in IT2a with place held fixed.
- Line openings: T775, later lines of a paragraph open on `q` 17.6% of the time (ZL3b).
- This task: the counts and power in [forecast.md](forecast.md). No q share across a break is known.

## Inputs

`dl/ivtff/IT2a-n.txt` (deciding), `dl/ivtff/GC2a-n.txt` (exploratory), T1652's
`results/t1652/twins.json`, `scripts/t1600.py`, `scripts/t442_ivtff.py`, `scripts/t442_load.py`.

## Units

- Choice: a paragraph line is any P locus except a title (`Pt`), with any locator, first lines included.
- A break joins two such lines in file order on one page, with no `<$>` on the first and no `<%>` on
  the second.
- Choice: the unit needs the line's last written word to be kept and to be a twin, the line to hold
  4 or more kept words, as T1607's loader asks, and the next line's first written word to be kept.
  A word with `?` or `!` is not kept.

## Statistic

- The q-next gap: share of next-line first words starting with `q` after sh minus after ch.
- Choice: "token-weighted over twins" is one gap per twin, averaged with the twin's units as weight,
  over twins that have both forms. The share that twin types give by themselves drops out. The other
  reading, pooled shares, is reported and does not decide.
- 95% interval: 1,000 bootstraps of the paragraphs that hold a unit, `random.Random(1657)`,
  2.5th and 97.5th percentiles.

## Power forecast (before any next word)

A planted gap of +.07. Normal approximation, paragraphs ignored. Choice: the q share after ch is taken
as .176 from T775. T1652's within-line share, .265, is shown beside it.

| Reading | Units | Standard error | Expected share of copies above 0 (bar .95) | Units needed |
|---|---:|---:|---:|---:|
| IT2a (deciding) | 135 | .0858 | .126 | 2,140 |

**The forecast is under 95%. The test stops here: control-failed.** The control is not run, no next
word is read and no gap is computed. No other form of the counts comes near the bar
([forecast.md](forecast.md)).

## Rule that would have applied

| Condition (IT2a) | Verdict |
|---|---|
| forecast under .95, or fewer than 18 of 20 planted copies above 0 | control-failed |
| interval above 0 | supported |
| interval includes 0 and lies within -.035 to +.035 | refuted |
| otherwise | mixed |

## Commands

Python 3.14, standard library, one process, `nice -n 10`.

```
python3.14 -I -B scripts/t1657_forecast.py <dl>
```
