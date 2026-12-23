# T1059: replay of T485 (F555)

**supported.** Every number in results/t485 and in the F555 row reproduces. Nine of the ten output
files are byte-identical. The tenth, t485.md, differs in one column header and in no number.

Full replay, no subset, run as in [plan.md](plan.md). About 6 minutes wall on the coordinator Mac.

## Files (results/t485 against results/t1059/replay)

| File | Match |
|---|---|
| controls.md | byte-identical |
| capacity.md | byte-identical |
| t485.json | byte-identical |
| t485.svg | byte-identical |
| r2_q050_m025_v025_latin_A.lines.jsonl | byte-identical |
| r2_q050_m025_v025_seed01..05_latin_B.lines.jsonl (5 files) | byte-identical |
| t485.md | one header cell differs, all numbers equal |

The difference is at line 31 of both copies of t485.md, in the ceiling table's last column header:

- results/t485/t485.md:31 reads "Words no table reads".
- results/t1059/replay/t485.md:31 reads "Words changed", which is what the committed
  scripts/t485_inside.py writes.

The repository holds one commit of the script and of the result (8628090e), so the logged header was
not written by the committed script as it stands. The column's values are the same.

## F555 row

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Singletons on A, v = .25 | 59.9% | 59.9% | yes |
| Needed on A | 61.9% | 61.9% | yes |
| Singletons on B, v = .25, median of 5 seeds | 50.7% | 50.7% | yes |
| Single stroke changes that are readable (A) | 3.2% | 3.2% (B 3.5%) | yes |
| Changes that give another table word | 86% | A 85.6%, B 85.2% | yes |
| Voynich A singletons, runs as written to cut | 68.8% to 68.0% | 68.8% to 68.0% | yes |
| Voynich B singletons, runs as written to cut | 67.9% to 66.3% | 67.9% to 66.3% | yes |
| T448 traits missed on B, v = .25, median | 5 | 5 | yes |
| Near-repeat excess, v = .25 against Voynich B | -12.6% vs +29.4% | -12.6% vs +29.4% | yes |
| Highest singletons without the readability check | 62.5% | 62.5% | yes |
| Letters recovered without the readability check | 60-96% | 59.8-95.8% | yes |
| Controls: decrypts; v = 0 reproduces T466 | pass | pass | yes |
| Verdict of T485 | refuted | refuted | yes |

The row's note that the 56,000 letters end at about Latin Genesis 24:53 comes from T483. No T485
script writes it, and it was not checked.

## Commands

R = ~/Source/voynich-research, D = ~/Source/voynich-log/dl, S = scratch folder with links
S/replay/t466 and S/replay/t484 to the committed results.
PY = nice -n 10 uv run -q --no-project --with numpy python -I -B

| Command | Exit |
|---|---:|
| PY scripts/t1059_run.py scripts/t485_inside.py R D/bible S/work D S/replay/t485 | 0 |
| PY scripts/t1059_run.py scripts/t485_capacity.py R D/bible S/work D S/replay/t485 | 0 |
| PY scripts/t1059_run.py scripts/t485_graph.py S/replay/t485 | 0 |

The outputs were then copied from S/replay/t485 to results/t1059/replay. No old script was patched.
scripts/t1059_run.py only holds the multiprocessing pool to one worker.
