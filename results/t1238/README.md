supported

# T1238: replay of T805 (F898)

T805 reproduces. Its committed scripts, rerun on the current data, give 8 of 9 result files byte for byte and all 31 numbers checked against F898. The full replay ran, with no subset.

Base: origin/main at 0cfb7ab6. Coordinator Mac, one process at nice -n 10. Python through `uv run` with no extra packages. No solver.

## The one file that differs

`t805.svg`: one line, the host footnote (line 129). The original says `Intel(R) Core(TM) i7-7700 CPU @ 3.60GHz`; the replay says `Apple M5, 32 GB, macOS 27.0.1`. The footnote comes from `data_graphs.host_specs()`. Nothing else differs.

## Disagreements with the text

None. No rounding slip found between F898 and T805's files. REPORT.md is byte-identical, so its numbers follow from the replayed JSON.

## Commands and exit codes

`gtimeout 3600 bash scripts/t1238_run.sh` exited 0, then `python3 -I -B scripts/t1238_compare.py` exited 0. Steps, from `run.log`:

| Step | Exit | Seconds |
|---|---|---|
| selftest | 0 | 1 |
| calibrate_ZL3b | 0 | 8 |
| calibrate_IT2a | 0 | 6 |
| gate_ZL3b | 0 | 33 |
| gate_IT2a | 0 | 35 |
| placebo_ZL3b | 0 | 604 |
| placebo_IT2a | 0 | 555 |
| score | 0 | 1 |
| report | 0 | 0 |

The exact command of each step is in `plan.md`.

## Scripts

- `scripts/t1238_run.sh`: runs the steps and commits after each.
- `scripts/t1238_serial.py`: runs `t805_strings.py` unchanged with its 4-worker pool replaced by a serial one (placebo steps only).
- `scripts/t1238_compare.py`: writes `compare.md` and `replay/texts.sha256`.

No old script was edited or patched. `replay/plan.md` and `replay/plan.sha256` are copies of T805's, needed by the script's freeze check; they are inputs, not replayed output. The 20 Timm texts read from `results/t795/texts` match the hashes in `results/t795/texts.json`.

## Files

| File | Byte-identical |
|---|---|
| calib_ZL3b.json | yes |
| calib_IT2a.json | yes |
| gate_ZL3b.json | yes |
| gate_IT2a.json | yes |
| placebo_ZL3b.json | yes |
| placebo_IT2a.json | yes |
| score.json | yes |
| REPORT.md | yes |
| t805.svg | NO |

## F898 numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| call | many-strings | many-strings | yes |
| ZL3b R | 2.222 | 2.222 | yes |
| ZL3b mean | 2.150 | 2.150 | yes |
| ZL3b bar | 2.250 | 2.250 | yes |
| ZL3b X | 120 | 120 | yes |
| ZL3b D | 54 | 54 | yes |
| ZL3b top5 | 19 | 19 | yes |
| ZL3b top5bar | 18 | 18.0 | yes |
| ZL3b rep | 3 | 3 | yes |
| ZL3b repbar | 4 | 4.0 | yes |
| ZL3b conc | 20 | 20 | yes |
| ZL3b spread | 20 | 20 | yes |
| ZL3b Timm texts above bar, of 20 | 1 | 1 | yes |
| ZL3b A above bar | False | False | yes |
| ZL3b observed R above all 20 spread plants | True | True | yes |
| IT2a R | 2.240 | 2.240 | yes |
| IT2a mean | 2.140 | 2.140 | yes |
| IT2a bar | 2.244 | 2.244 | yes |
| IT2a X | 112 | 112 | yes |
| IT2a D | 50 | 50 | yes |
| IT2a top5 | 18 | 18 | yes |
| IT2a top5bar | 18 | 18.0 | yes |
| IT2a rep | 3 | 3 | yes |
| IT2a repbar | 4 | 4.0 | yes |
| IT2a conc | 17 | 17 | yes |
| IT2a spread | 20 | 20 | yes |
| IT2a Timm texts above bar, of 20 | 1 | 1 | yes |
| IT2a A above bar | False | False | yes |
| IT2a observed R above all 20 spread plants | True | True | yes |
| IT2a observed R inside concentrated-plant range | True | True | yes |
| IT2a R under its bar by | 0.004 | 0.004 | yes |
