# T1653 plan: do the e-run and i-run lengths, pooled, drift along the line?

Issue #1256. A new test, not a recount. T1639 took the two classes one at a time and could not decide
either: its +.03 plant passed 14 of 20 copies for `e` and 5 of 20 for `i`. This pools them into one
statistic. GC2a decides. IT2a is exploratory. No decoding: positions of words are measured.

Committed and pushed before any observed D. "Choice" marks a step the issue leaves open.

## What has been seen

- T1639's twin lists and mid-line token counts, its null widths, and its planted and unplanted shuffled
  copies. No observed D of either class, in either file.
- For this plan: the pooled null of GC2a from 10,000 shuffles, and the forecast from it. No observed D, no
  planted copy.

## Power forecast, from the null alone

| Item | Value |
|---|---:|
| Twins pooled (12 `e`, 9 `i`) | 21 |
| Pooled null mean | -.00011 |
| Pooled null SD | .00733 |
| Largest abs(D) that does not pass p below .01 | .01900 |
| Share of +.035 copies expected to pass | .9847 |
| The same from a normal curve | .9860 |
| Bar | .97 |

The share is at or above the bar, so the test goes on ([forecast.md](forecast.md)).

Choice: the share is the fraction of the 10,000 null values that pass once .035 is added. This holds the
plant to a pure shift. A planted copy also varies with which words are moved, so its spread is somewhat
wider than the null's. The control measures that.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t1639.py` | `aa11ca5a0a8e108df1fd3e592c51f41b8231645a6acc5e635fbbcf6258b1281a` |
| `results/t1639/pairs.json` | `44fddeafb9db5c3e6ba92f32096d1d5c5add9828f2a3d1e06c08edd74cb19dcb` |

## Units, twins and statistic

T1639's, unchanged: T1600's loader (paragraph lines, GC2a read in EVA through T442's table, words with `?`
or `!` dropped, at least 4 words a line), its committed twins (GC2a 12 `e` and 9 `i`), rightwardness as
index / (words - 1) over mid-line words, and D as the longer form's mean minus the shorter form's in each
twin. The pooled D is the mean of the 21 twins' D weighted by each twin's tokens. **D above 0: the longer
run sits further right.**

## Null

10,000 shuffles of mid-line words within each line, first and last words fixed, `random.Random(1653)`.
Two-sided p = (1 + shuffles with abs(D) at or above the observed abs(D)) / 10001.

## Positive control, scored first

20 copies of GC2a shuffled within each line, with +.035 planted in every twin of both classes. A copy
passes with p below .01 (choice: and D above 0). At least 18 of 20 must pass, or the verdict is
`control-failed` and no observed D is computed.

- Choice: the plant moves words, as T1600's does, but with one move probability per longer form, so that
  each of the 21 twins gets +.035 and not only each class total. A moved word swaps with a word further
  right that is no longer form of any twin. With equal probabilities this is T1600's `copy_of`; `check`
  asserts it.
- `aiin` is the longer form of `ain` and the shorter of `aiiin`. It is moved, and `aiiin` further, so both
  twins get +.035.
- Choice: each probability is set by 20 steps of bisection, all forms at once, until the twin's mean D over
  200 copies has risen by .035 against the same 200 shuffles with nothing moved. Calibration seeds are
  `1653:calibrate:<k>`, control seeds `1653:planted:<k>`.
- There is no unplanted arm: the issue fixes one arm.

## Decision

| Pooled GC2a p, all lines | Verdict |
|---|---|
| below .01 | supported (the free run lengths drift) |
| above .05 | refuted |
| otherwise | mixed |

Either sign counts. Abstain: `control-failed` as above. A twin list that differs from the committed one
stops the run. Runs that do not give the same bytes are reported and no verdict is given.

## Reported, not deciding

D and sign of each class, the pooled D by Currier language (A, B, unmarked), and for each the mean of each
twin side, the length-stratified difference and the twins in each direction. All p are unadjusted and read
from the same shuffles. IT2a has the same values, with no control.

## Code and commands

`scripts/t1653.py` imports `scripts/t1639.py` and `scripts/t1600.py`, which stay unedited. It sets the
seed. Python 3.14, standard library, `nice -n 10`, one process. `<dl>` is the download folder.

```
python3.14 -I -B scripts/t1653.py check
bash scripts/t1653_run.sh forecast <dl> <scratch> 1
bash scripts/t1653_run.sh control <dl> <scratch> 1
bash scripts/t1653_run.sh score <dl> <scratch> 0 1 2 3 4
```

`t1653_run.sh` makes a phase under `PYTHONHASHSEED` 0, makes it again under each seed given and compares
the outputs byte for byte. The control is committed before `score`.
