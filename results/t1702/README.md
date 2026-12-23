# T1702: recount of T1688

**Verdict: supported.** A recount written from the stated rules reproduces every deciding value of
T1688. Both gates pass and the call follows: `p` below .01, `x0` above 0, and `x / x0` of .777 against a
bar of .5. T1688's run-length page lean with neighbors held stands as logged.

The counts were committed and pushed (`b433bd90`) before any T1688, T1669, T1679 or T1639 script or
JSON was opened. The target was read at `fe990ca9` afterwards. All 2,904 rows of `checks.csv` match.

## Deciding values (`ZL3b` unless said)

| Id | Value | Target | Recount, blind | Tolerance | Result |
|---|---|---:|---:|---:|---|
| D1 | cells with keyed `V` >= 1 | 143 | 143 | exact | pass |
| D2 | `x` | 2.780 | 2.78007 | .0005 | pass |
| D3 | `x0` | 3.576 | 3.57569 | .0005 | pass |
| D4 | `x / x0` | .777 | .77749 | .0005 | pass |
| D5 | `p` with keys | .0001 | .0001 | .00074 | pass |
| D6 | `p0` without keys | .0001 | .0001 | .00074 | pass |
| D7 | keyed null 99th percentile | 1.278 | 1.2777 | .034 | pass |
| D8 | forecast copies above, of 1,000 | 1000 | 1000 | 4.5 | pass |
| D9 | control copies above, of 20 | 20 | 20 | 4.4 | pass |
| D10 | null arm copies above, of 20 | 0 | 0 | 4.4 | pass |
| D11 | calibration ratio | .805 | .816 | .041 | pass |
| D12 | `x / x0`, `e` runs | .862 | .86197 | .0005 | pass |
| D13 | `x / x0`, `i` runs | .726 | .72586 | .0005 | pass |
| D14 | `IT2a` `x / x0` | .774 | .77449 | .0005 | pass |

D11's blind value is the median of the per-copy ratios. T1688 reports the ratio of the mean excesses.
Under that convention the recount gives .80471.

## After the blind push

The permutation null was already bit-identical blind: same seeds, same strata order. The plant differs
only in how each page's sign is drawn. With T1688's draw, the forecast, control, null arm and
calibration also come out bit-identical. So do every group of the three key variants, the z of every
cell with and without keys, the neighbor classes and type counts, neighbors alone and T1679's statistic,
in both files. No mismatch needed a cause.

## Steps the rule leaves open

`unstated.csv` lists them. Three change a printed or stored number: the calibration's summary, how a
plant draws its page signs, and the median of an even number of draws. None changes a gate or the call.

## Text slips in the target

* The report says the observed excess with keys is far above any neighbors-only redeal "(largest
  1.76)". 1.76 is a mean z², not an excess. As an excess it is .76, against 2.78.
* "Calibration ratio .805" is the ratio of mean excesses, which neither the report nor the plan says.
  The "q05 to q95" printed beside it are quantiles of per-copy ratios, whose median is .804.

## Gaps in the issue's rule

* The cell, z, null and plant rules are in `results/t1663/plan.md`, which the list of files to read
  omits. T1679's plan only points to it.
* The issue names another runner and Python 3.10. This ran on a Mac under Python 3.14.

## Exposure

Before the blind push: T1688's `README.md` and `plan.md` and a short summary of its values, so every
target was known. `README.md` and `plan.md` of T1669 and T1679, `results/t1639/pairs.md` and `plan.md`,
`results/t1600/plan.md`, `results/t1663/plan.md` (beyond the list), and three rows of `tasks.csv`. The file names
in `results/t1688/` were listed at the start. No script or JSON of the four tasks was opened or run
before the push.

## Commands

From the repository root, `nice -n 10`, one process, Python 3.14 standard library. `DL` is
`~/Source/voynich-log/dl`, `<scratch>` an empty folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1702_recount.py DL ZL3b results/t1702/recount_ZL3b.json` | 0 |
| `python3.14 -I -B scripts/t1702_recount.py DL IT2a results/t1702/recount_IT2a.json` | 0 |
| `python3.14 -I -B scripts/t1702_blind.py` | 0 |
| `python3.14 -I -B scripts/t1702_checks.py DL` (needs `fe990ca9` fetched) | 0 |
| `sh scripts/t1702_repeat.sh DL <scratch>` | 0 |

The repeat made each recount file again in two `-I` runs and under each of `PYTHONHASHSEED` 0 to 4:
14 runs, all byte-identical to the committed files. `-I` ignores that variable, so the seeded runs use
`-B -s -P`. A string hash printed under each seed confirms that it took. `blind.csv` and `checks.csv`
came out byte-identical too. No graph: a recount adds no new data.

## Files

* `plan.md`: deciding values and tolerances, pushed before any count.
* `blind.csv`, `recount_*.json`: the blind counts.
* `checks.csv`: every number compared. `unstated.csv`: the open steps.
