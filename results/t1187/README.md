# T1187: replay of T790

**Verdict: supported.** Every number T790's scripts wrote reproduces exactly on macmini (arm64); T790 ran on dh170 (x86).

* 27 of the 28 replayed files are byte-identical to `results/t790/`, including every JSON, the old logs and `REPORT.md`.
* `t790.svg` differs on line 63 only, the host footnote: `Intel(R) Core(TM) i7-7700 CPU @ 3.60GHz` became `Apple M5 Pro, 48 GB, macOS 27.2.1`.
* 204 table values and 600 raw null and planted draws are equal. The call is again **one language's**.

## Two wording errors in the old record

Neither changes a number or the call. Nothing outside `results/t1187/` was edited.

1. F884 (`findings.csv:885`) says the gates were 20 of 20 "in all 12 cells". There are 6 gate cells (2 readings by 3 cells), all 20 of 20. The 12 are the control cells.
2. `results/t790/REPORT.md`, typed at `scripts/t790_report.py:52`, says the gate shows the test would have seen a plant of .002. The gate planted .005 only. No run tested .002.

## Numbers in F884, the T790 row and the report text

| Source | Number | Logged | From the replay | Holds |
|---|---|---|---|---|
| F884 | ZL3b pooled X | 195 | 195 | yes |
| F884 | ZL3b pooled null mean | 166.3 | 166.300 | yes |
| F884 | ZL3b pooled bar | 184.5 | 184.500 | yes |
| F884 | IT2a pooled X | 172 | 172 | yes |
| F884 | IT2a pooled null mean | 140.6 | 140.550 | yes |
| F884 | IT2a pooled bar | 169.0 | 169.000 | yes |
| F884 | ZL3b B X | 120 | 120 | yes |
| F884 | ZL3b B bar | 114.5 | 114.500 | yes |
| F884 | IT2a B X | 112 | 112 | yes |
| F884 | IT2a B bar | 109.2 | 109.200 | yes |
| F884 | ZL3b A X | 48 | 48 | yes |
| F884 | ZL3b A null mean | 47.3 | 47.300 | yes |
| F884 | ZL3b pooled excess % | 17 | 17.258 | yes |
| F884 | IT2a pooled excess % | 22 | 22.3764 | yes |
| F884 | Latin Bible ZL3b pooled excess % | 18 | 18.3088 | yes |
| F884 | Pliny ZL3b pooled excess % | 22 | 21.7361 | yes |
| F884 | excess slots, ZL3b pooled | about 28 | 28.70 | yes |
| F884 | slots, ZL3b pooled | 17512 | 17512 | yes |
| F884 | plant rate equal to the excess | 0.0016 | 0.001582 | yes |
| F884 | that rate over .005 | a third | 0.316 | yes |
| F884 | ZL3b pooled margin over bar, % of null mean | 6 | 6.31389 | yes |
| F884 | IT2a pooled margin over bar, % of null mean | 2 | 2.13447 | yes |
| F884 | control pooled margins, % of null mean | 15-21 | 15.18 to 20.70 | yes |
| F884 | IT2a pooled margin in slots | 3 | 3 | yes |
| F884 | call | one language's, B | one language's; held: B | yes |
| F884 | gates | 20 of 20 in all 12 cells | 20 of 20 in all 6 gate cells | **no** |
| F884 | controls above their bars | all 12 cells | 12 of 12 | yes |
| F884 | within-page pooled above its bar | neither reading | [False, False] | yes |
| T790 row | ZL3b pages, slots | 173, 17512 | 173, 17512 | yes |
| report text | ZL3b pooled within-page repeats | 10 | 10 | yes |
| report text | ZL3b pooled within-page bar | 11.15 | 11.1500 | yes |
| report text | IT2a pooled within-page repeats | 9 | 9 | yes |
| report text | IT2a pooled within-page bar | 9.15 | 9.1500 | yes |
| report text | within-page B above | ZL3b only | ['ZL3b'] | yes |
| report text | A pages | 114 | 114 | yes |
| report text | B pages | 59 | 59 | yes |
| report text | B slots | 9425 | 9425 | yes |
| report text | ZL3b A excess % | 1.5 | 1.480 | yes |
| report text | IT2a A excess % | 7.7 | 7.672 | yes |

Not compared:

* The seed 788 pilot in `plan.md` (20 of 20 in every cell). Its script and output were not committed.
* T686's 4,800 lines in `REPORT.md`. That is another task's number.
* Drift rho and p: T790 has none.

No replayed file is over 100 kB and T790 writes no text or layout files, so there is no `texts.sha256`.

## Every compared value

One value per cell means old and replay are equal.

### Counts

| Reading | Cell | Pages | Words | Slots |
|---|---|---|---|---|
| ZL3b | pooled | 173 | 23370 | 17512 |
| ZL3b | A | 114 | 11194 | 8087 |
| ZL3b | B | 59 | 12176 | 9425 |
| IT2a | pooled | 173 | 23205 | 17347 |
| IT2a | A | 114 | 11081 | 7974 |
| IT2a | B | 59 | 12124 | 9373 |

### Gates

| Reading | Cell | Bar | Null mean | Planted median | Detected | Gate | Within bar | Within null mean |
|---|---|---|---|---|---|---|---|---|
| ZL3b | pooled | 184.5 | 166.3 | 257 | 20 | True | 11.15 | 7.05 |
| ZL3b | A | 56.4 | 47.3 | 99 | 20 | True | 2.05 | 0.95 |
| ZL3b | B | 114.5 | 96.15 | 154 | 20 | True | 8.05 | 6 |
| IT2a | pooled | 169 | 140.55 | 247 | 20 | True | 9.15 | 5.8 |
| IT2a | A | 42.6 | 37.15 | 92 | 20 | True | 1.15 | 0.75 |
| IT2a | B | 109.2 | 96.6 | 156 | 20 | True | 9.05 | 5.4 |

### Latin controls

| Reading | Text | Cell | Start | Words | X | Within | Bar | Null mean | Within bar | Above |
|---|---|---|---|---|---|---|---|---|---|---|
| ZL3b | bible | pooled | 304609 | 23370 | 1241 | 140 | 1066.45 | 1048.95 | 128.05 | True |
| ZL3b | bible | A | 304609 | 11194 | 360 | 49 | 301.25 | 286.05 | 44.05 | True |
| ZL3b | bible | B | 304609 | 12176 | 463 | 73 | 370.05 | 349.15 | 53.05 | True |
| ZL3b | pliny | pooled | 38076 | 23370 | 345 | 7 | 301.4 | 283.4 | 7 | True |
| ZL3b | pliny | A | 38076 | 11194 | 147 | 1 | 139.4 | 129.35 | 3 | True |
| ZL3b | pliny | B | 38076 | 12176 | 188 | 2 | 168.2 | 157.6 | 5 | True |
| IT2a | bible | pooled | 304609 | 23205 | 1237 | 133 | 1077.25 | 1052.2 | 117.05 | True |
| IT2a | bible | A | 304609 | 11081 | 363 | 52 | 315.15 | 305.4 | 41 | True |
| IT2a | bible | B | 304609 | 12124 | 411 | 72 | 346.15 | 329.6 | 56.15 | True |
| IT2a | pliny | pooled | 38076 | 23205 | 346 | 6 | 289.25 | 274.2 | 6 | True |
| IT2a | pliny | A | 38076 | 11081 | 164 | 3 | 150.1 | 142.25 | 5 | True |
| IT2a | pliny | B | 38076 | 12124 | 184 | 2 | 174.6 | 157.7 | 3 | True |

### Observed

| Reading | Cell | X | Null mean | Bar | Above | Within | Within null mean | Within bar | Within above |
|---|---|---|---|---|---|---|---|---|---|
| ZL3b | pooled | 195 | 166.3 | 184.5 | True | 10 | 7.05 | 11.15 | False |
| ZL3b | A | 48 | 47.3 | 56.4 | False | 1 | 0.95 | 2.05 | False |
| ZL3b | B | 120 | 96.15 | 114.5 | True | 9 | 6 | 8.05 | True |
| IT2a | pooled | 172 | 140.55 | 169 | True | 9 | 5.8 | 9.15 | False |
| IT2a | A | 40 | 37.15 | 42.6 | False | 1 | 0.75 | 1.15 | False |
| IT2a | B | 112 | 96.6 | 109.2 | True | 8 | 5.4 | 9.05 | False |

## Commands

`scripts/t1187_run.sh` from the worktree root, then `python3.14 -I -B scripts/t1187_compare.py` (exit 0). Old scripts ran unchanged; no patched copy.
It first copied `plan.md` and `plan.sha256` from `results/t790/`, which `score` needs. Those two match by construction and are not evidence.

```
exit  step  command
0  selftest  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay selftest
0  gate_ZL3b  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay gate ZL3b
0  gate_IT2a  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay gate IT2a
0  control_ZL3b  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay control ZL3b
0  control_IT2a  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay control IT2a
0  score  python3.14 -I -B scripts/t790_phrase.py ~/Source/voynich-log/dl/ivtff ~/Source/voynich-log/dl results/t1187/replay score
0  report  python3.14 -I -B scripts/t790_report.py results/t1187/replay
```

`git log` shows T790's counts, gates and controls (0626f7ab) committed before its score (e01e8b86), as F884 says.

Solver built at task start from 73d38a1c; no script calls it.
