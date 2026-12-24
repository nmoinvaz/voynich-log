# T1764: does an ordinary scribe's page lean carry over only while the same scribe writes?

Issue #1370. Method: [plan.md](plan.md).

## Verdict: control-failed

The power forecast missed its bar: 881 of 1,000 planted copies reach `p` below .01, against at least 970. The
manuscripts are not scored. No real page `z`, product, `D` or `p` was computed or written, and the positive
control was not run. The question is still open.

The forecast would meet 97% with a lag-one of .51 within a writer's run (973 of 1,000; .50 gives 962). The
issue and plan plant .43.

## Deciding values

| Gate or value | Value | Bar | Result |
|---|---|---|---|
| Pairs by writer before the token floor, same / change | 681 / 209 | 681 / 209 | pass |
| Kept pairs, same / change | 659 / 199 | at least 3 of each | pass |
| Size check: chain carried across writers, `p` below .01 | 20 of 1,000 | at most 20 | pass, at the bar |
| Power forecast: chain restarted per writer, `p` below .01 | 881 of 1,000 | at least 970 | **miss** |
| Positive control | not run | 18 of 20 | |
| `p` of D | not computed | below .01 supported, above .05 refuted | |

![Copies with p below .01 against the planted lag-one value](power.svg)

The points are the bisection's own, on one seed. They are not strictly rising (.52 gives 980, .53 gives 975),
so read .51 as good to about .02.

## Counts

| Book | Pages | With a writer | Kept | Same pairs | Change pairs | Twin tokens on kept pages |
|---|---|---|---|---|---|---|
| 2 | 256 | 176 | 174 | 106 | 15 | 12,622 |
| 3 | 548 | 346 | 336 | 125 | 83 | 25,221 |
| 4 | 290 | 229 | 226 | 140 | 38 | 17,470 |
| 5 | 617 | 470 | 457 | 288 | 63 | 35,750 |
| All | 1,711 | 1,221 | 1,193 | 659 | 199 | 91,063 |

The twin list has 505 types. Full counts, with writers and writer pairs: [counts.json](counts.json).

## What the plan got wrong or left weak

* **The size check is lenient, and the test looks larger than its nominal size.** 20 of 1,000 passes the bar,
  but it is twice the 1% expected. A test of true size .01 gives 20 or more about 0.3% of the time. The cause
  was not tested. A rerun of this test needs that settled before a `p` just under .01 is trusted.
* **The bisection had no command in the plan.** The plan asks for the value but lists no step for it. The
  `bisect` step was added after the forecast missed. It changes no bar and no other output.
* **Only the plan's reading was forecast.** Mid-line words, page writers from the `basic` files and the page
  writer's own lines were choices. Power under the other readings was not computed.
* The 199 change pairs limit the test more than the 659 same pairs: the variance of D goes roughly as
  1/659 + 1/199.

## Data

The Nuremberg Letterbooks, books 2 to 5: Mayr et al., Sci Data 12, 811 (2025),
doi:10.1038/s41597-025-05144-z, CC-BY 4.0, Zenodo record 13881575 (v1). No corpus text is committed.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes. `<dl>` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---|
| `shasum -a 256 -c SHA256SUMS` (in the corpus folder, 4,887 files) | 0 |
| `python3.14 -B -s scripts/t1764_carry.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1764_run.sh counts <dl> results/t1764 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1764_run.sh size <dl> results/t1764 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1764_run.sh forecast <dl> results/t1764 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1764_run.sh bisect <dl> results/t1764 <scratch>` | 0 |
| `sh scripts/t1764_repeat.sh <dl> results/t1764 <scratch> counts` (hash seed 1) | 0 |
| `sh scripts/t1764_repeat.sh <dl> results/t1764 <scratch> size forecast bisect` (hash seed 1) | 0 |
| `python3.14 -B -s scripts/t1764_graph.py results/t1764` | 0 |

The first run of `check` exited 1 on a wrong expected word in the self-test itself. The expectation was fixed
before any step read the corpus.

`counts.json`, `size.json`, `forecast.json` and `bisect.json` came out byte-identical under both hash seeds.
