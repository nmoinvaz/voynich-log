# T1232: replay of T799

**Supported.** Every decisive number of T799 and F893 reproduces. Full replay, no subset, 85 s on the coordinator Mac.

## Files

Compared by bytes, `results/t1232/replay/` against `results/t799/`.

| File | Result |
|---|---|
| calib_ZL3b.json, calib_IT2a.json | identical |
| gate_ZL3b.json, gate_IT2a.json | identical |
| score.json | identical |
| REPORT.md | identical |
| plan.md, plan.sha256 | identical (copied in, not regenerated) |
| t799.svg | one line differs: the host footnote (line 73), `Intel(R) Core(TM) i7-7700 CPU @ 3.60GHz` in the original, `Apple M5, 32 GB, macOS 27.0.1` here |

## F893

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL local plant detected (of 20) | 15 | 15 | yes |
| IT2a local plant detected | 5 | 5 | yes |
| ZL book-wide plant detected | 5 | 5 | yes |
| IT2a book-wide plant detected | 8 | 8 | yes |
| gates passed | none | none | yes |
| call | untestable | untestable | yes |
| same-quire share of null recurrences | 75% | 74.6% (73.024 of 97.824) | yes |
| ZL same-quire E | +26.0 | +25.976 | yes |
| ZL same-quire null mean | 73.0 | 73.024 | yes |
| IT2a same-quire E | +23.8 | +23.804 | yes |
| IT2a same-quire null mean | 72.2 | 72.196 | yes |
| same-quire E against bar, both | above | above (99 > 90; 96 > 89) | yes |
| ZL other-quire E | -3.8 | -3.8 | yes |
| IT2a other-quire E | -2.9 | -2.850 | yes |
| ZL same sheet X / bar | 28 / 28 | 28 / 28 | yes |
| IT2a same sheet X / bar | 31 / 26 | 31 / 26 | yes |
| other quire, same hand or section | at null | none above its bar (ZL 18, 6; IT2a 15, 6 against 28, 12, 20, 12) | yes |
| ZL class total (T790) | 120 | 99 + 21 = 120 | yes |
| IT2a class total (T790) | 112 | 96 + 16 = 112 | yes |
| null bases per reading | 1,000 | 1,000 | yes |

The F893 order claim (plan, then rates, then gates, then score) agrees with the commits on runs/i402-t799: e5f5448c, df1f1904, b71f0feb, 7ef92787. Its "rerun here: ZL score identical" is covered by the identical score.json, for both readings.

## Numbers stated only in text

`scripts/t1232_counts.py` (output in `counts.txt`) confirms: 59 B pages; 9,425 slots in ZL3b; quire M holds 20 pages, 19 of section B and one of section T; quires D, E, F, G, H and Q hold 32 section-H pages; every B quire has at least 3 pages.

The other numbers in REPORT.md and score.json are covered by the byte match. The timings in plan.md (12.3 s, 12.6 s for 200 bases) were not replayed.

## Disagreements with the text

No rounding slip found.

* `results/t799/REPORT.md:63` says "other quire with the same hand, and within the same section, are at or below their nulls". In IT2a, other quire with the same hand is above its null mean: X 15 against 12.9, E +2.1 (`results/t799/REPORT.md:54`). It is below its bar of 20. The script's note is fixed text. F893's "at null" holds only in the sense of not above the bar. Not decisive.

Beside, not a T799 error: the plant sizes (ZL +24, IT2a +15) come from T790's 20-base null. Under T799's 1,000 bases the two classes sum to an excess of +22.2 (ZL) and +21.0 (IT2a). The IT2a plant was therefore smaller than the excess this run measures. This replay does not test whether a larger plant would pass the gate.

## Commands

`scripts/t1232_run.sh` (log in `run.log`, home folder written as `~`; the sed line that does this was added after the run and applied to the log by hand). I = `~/Source/voynich-log/dl/ivtff`, O = `results/t1232/replay`.

| Command | Exit |
|---|---|
| t799_quire.py I O selftest | 0 |
| t799_quire.py I O calibrate ZL3b | 0 |
| t799_quire.py I O calibrate IT2a | 0 |
| t799_quire.py I O gate ZL3b | 0 |
| t799_quire.py I O gate IT2a | 0 |
| t799_quire.py I O score | 0 |
| t799_report.py O | 0 |
| t1232_counts.py I | 0 |

No old script was changed or copied. Python 3.14.7, no extra packages, no solver.
