# T1723: recount of T555's two-way chart

## Verdict: supported

All 13 deciding values match to their printed digits, the controls pass and the call follows. k 1 is the only k with A's
word-pair MI and edge excess both within 25%. At k 1 the favored marks are met: favored.

| Id | Value (median of 5 seeds) | Target | Recount |
|---|---|---:|---:|
| D1 | MI excess, A k 0 | +0.010 | +0.010 |
| D2 | MI excess, A k .5 | +0.018 | +0.018 |
| D3 | MI excess, A k .75 | +0.037 | +0.037 |
| D4 | MI excess, A k 1 | +0.058 | +0.058 |
| D5 | Edge excess, A k 1 | +0.139 | +0.139 |
| D6 | Near-repeat excess, A k 1 | +25.8% | +25.8% |
| D7 | Median misses, A k 1 | 1 | 1 |
| D8 | Median misses, B k 1 | 2 | 2 |
| D9 | MI excess, B k .75 | +0.072 | +0.072 |
| D10 | Drift matched, A k 1 | 0 of 5 | 0 of 5 |
| D11 | Voynich A MI excess | +0.060 | +0.060 |
| D12 | Voynich A edge excess | +0.138 | +0.138 |
| D13 | Voynich A near-repeat excess | +24.9% | +24.9% |

## Controls

The chart equals chart.json (891 entries). Byte for byte: k 0 equals T501's texts (A and B, 5 of 5 each), k 1 with the
prefix-less chart off equals T510's (5 of 5 each), and k 1 equals T555's committed texts (5 of 5 each). Every control word
is legal. 9,939 prefix-less words followed the chart and none changed its first glyph.

## Everything else

checks.csv holds 440 comparisons; 4 do not match, all on drift and none deciding. Over 800 per-seed floats, everything but
drift agrees with t555.json to 1e-9.

- Two printed drift p medians fall one permutation hit outside my spread over hash seeds 0 to 4: A k 0 (.358 against .363)
  and B k .75 (.522 against .517). See drift_hash.csv. They are far inside 4 standard errors, but the plan judges order
  effects by the spread, so they are marked as mismatches.
- The other two rows count per-seed values outside the spread: 15 rho (differences up to .0004) and 2 p.
- Not recounted: T595's comparison table in t555.md, which T555 copies from another run.

## What the reports did not state

The blind stage could compute none of the 13 values: the sheet, walk details, junction chart, line rule, loader and trait
definitions are not in the T555 or T513 files. unstated.csv lists each step and the reviewed function it came from. The
blind stage (blind.csv) checked only the arithmetic of the printed tables. The numbers above therefore test the code's
conventions in an independent implementation, not the reports alone.

## Slips and limits in the target

1. **Drift depends on PYTHONHASHSEED.** The page-pair distance sums over a set. In a generated text 2,119 of 2,849
   neighboring sorted distances are equal but for rounding, and ties are ranked by rounding noise, then position. The
   printed p cannot be reproduced to the last digit. No miss changes.
2. **The favored rule does not isolate the ending.** T555's exploratory null ignores the previous ending. At k 1 it meets
   the whole rule: A MI +0.047 (-22%, band floor +0.045), near-repeat +27.1% (+9%), edge +0.137 (-1%), median misses 2 on A
   and 2 on B. So "favored" does not show that the ending does the picking. The two-way chart is closer on MI (+0.058) and
   has fewer misses on A (1). This is read after the fact, and the MI margin is thin. The null's near-repeat value is mine;
   t555_null.md does not report it.
3. **B's MI at the chosen k is out of band** (+0.126 against +0.082). The plan leaves it out of the rule, and t555.md marks it.
4. **t555.log labels control runs (seeds 455-459) and B grid runs alike.** The first B k 0 line is not a grid run.

## Commands

Python 3.14, standard library, `nice -n 10 python3.14 -B -s`, one process at a time. `<data>` is a checkout holding
voynich_20261028/data/ZL3b-n.txt.

| Command | Exit |
|---|---:|
| scripts/t1723_blind.py | 0 |
| PYTHONHASHSEED=0 scripts/t1723_recount.py `<data>` `<scratch>`/h0 (run.log), and again into h0r | 0, 0 |
| PYTHONHASHSEED=0..4 scripts/t1723_hash.py `<data>` `<scratch>`/drift0.json to drift4.json | 0 |
| scripts/t1723_compare.py `<scratch>`/h0/mine.json out `<scratch>`, twice | 0, 0 |

The two recount runs gave byte-identical mine.json. The two compare runs gave byte-identical checks.csv and drift_hash.csv.
Full reruns at hash seeds 1 to 4 were started, then stopped by me on a loaded machine: only drift depends on set order, so
t1723_hash.py recomputes that alone.

## Exposure

- Before the blind push: the md, log and plan files in results/t555 and results/t513, the T555, T513 and T1723 rows, the
  issue, and the file names in those two folders. No script or JSON output was read. One command that would have printed the
  start of chart.json, a layout and a text file was refused by a permission check before it ran.
- The reports print every target value, so the recount was not blind to the answers.
- After the blind push: the reviewed code and its dependencies, and the committed texts and JSON used as controls.
- My own error: the first comparison read the log's control runs as grid runs. Fixed before any verdict.
