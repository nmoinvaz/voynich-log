# T1098: does T701 reproduce on a replay of its own scripts?

**Verdict: supported.** T701's committed scripts, run unchanged on the current data, gave byte-identical output files and every F780 number.

Rule: issue #701 (fixed before running). Plan: `plan.md` (committed at 34368814 before any run). Replay output: `replay/`. No subset was needed; the full replay took 80 s.

## Commands and exit codes

| Step | Command | Exit |
|---|---|---:|
| Copy T668 input | `cp results/t668/score_ZL3b.json results/t1098/t668/` (cmp equal) | 0 |
| Copy notes | `cp results/t701/notes.md results/t1098/replay/` (cmp equal) | 0 |
| Fixture | `sh scripts/t701_run.sh ~/Source/voynich-research ~/Source/voynich-log/dl $PWD/results/t1098/replay fixture` | 0 |
| Gate | same script, phase `gate` (ZL3b and IT2a in two processes, nice 10) | 0 |
| Score | same script, phase `score` | 0 |
| Report | same script, phase `report` | 0 |
| Compare | `python3.14 -I -B scripts/t1098_compare.py results/t701 results/t1098/replay results/t1098/compare.md` | 0 |

The four phases ran in one call (`fixture gate score report`); `replay/done.txt` has each phase's exit and time (18:40:01 to 18:41:20).

## Changes to the replay

No script was changed or patched. Two files T701 reads next to its output folder were copied in (listed in `plan.md`): T668's `score_ZL3b.json` (read by the score phase at `OUT/../t668/`) and `notes.md` (appended by the report phase). `scripts/t1098_compare.py` is the only new script and only compares.

`t701_run.sh` keeps its own interpreter flags (`python -P -s -B`, `PYTHONHASHSEED=0`), not `-I`, which would ignore the hash seed. Not needed for numpy: the script's own `uv run --with numpy` is used.

## Byte-for-byte

All ten files compared with `cmp` are identical to `results/t701/`: `gate_ZL3b.json`, `gate_IT2a.json`, `score_ZL3b.json`, `score_IT2a.json`, `t701.md`, `report.log`, `gate-a.log`, `gate-b.log`, `score-a.log`, `score-b.log`. Leaf values compared: 191 + 191 (gate) and 235 + 235 (score), all equal.

## Compared numbers

| File | Leaf values | Equal | Byte-identical |
|---|---:|---:|---|
| gate_ZL3b.json | 191 | 191 | True |
| gate_IT2a.json | 191 | 191 | True |
| score_ZL3b.json | 235 | 235 | True |
| score_IT2a.json | 235 | 235 | True |

F780 numbers (findings.csv line 781) and the T701 notes, against the replayed JSON:

| F780 / notes number | Stated | Replay | Match |
|---|---|---|---|
| ZL 1|H O/E | 1.37 | 1.37 | yes |
| ZL 1|P O/E | 1.42 | 1.42 | yes |
| ZL 2|B O/E | 1.5 | 1.5 | yes |
| ZL 2|H O/E | 1.41 | 1.41 | yes |
| ZL 1|H O | 239 | 239 | yes |
| ZL 1|H E | 174.4 | 174.4 | yes |
| ZL 1|P O | 38 | 38 | yes |
| ZL 1|P E | 26.8 | 26.8 | yes |
| ZL 2|B O | 158 | 158 | yes |
| ZL 2|B E | 105.2 | 105.2 | yes |
| ZL 2|H O | 31 | 31 | yes |
| ZL 2|H E | 22.0 | 22.0 | yes |
| ZL 3|S O | 116 | 116 | yes |
| ZL 3|S E | 99.3 | 99.3 | yes |
| ZL 3|S O/E | 1.17 | 1.17 | yes |
| ZL 3|S p | 0.0002 | 0.0002 | yes |
| ZL 2+3|H-B O/E | 1.45 | 1.45 | yes |
| ZL p, hand groups 1|H, 1|P, 2|B (floor) | 0.0001 | 0.0001 | yes |
| ZL 2|H p | 0.0006 | 0.0006 | yes |
| ZL hand groups gated 20/20 | 5 | 5 | yes |
| ZL false calls in 1|P | 1 | 1 | yes |
| ZL false calls, all other groups | 0 | 0 | yes |
| ZL verdict | hand 1 across sections; hand 2 across sections; hand 3 untestable | hand 1 across sections; hand 2 across sections; hand 3 untestable | yes |
| IT2a verdict (notes.md: agrees) | hand 1 across sections; hand 2 across sections; hand 3 untestable | hand 1 across sections; hand 2 across sections; hand 3 untestable | yes |

Every group, both readings (O, E, p and gate detections; the last column compares the whole group record, counts and per-pair expectations included, with T701's):

| Reading | Group | O | E | O/E | p | Gate detected | Old = replay |
|---|---|---:|---:|---:|---:|---:|---|
| ZL3b | 1|H | 239 | 174.4 | 1.371 | 0.0001 | 20 | yes |
| ZL3b | 1|P | 38 | 26.8 | 1.420 | 0.0001 | 20 | yes |
| ZL3b | 2|B | 158 | 105.2 | 1.502 | 0.0001 | 20 | yes |
| ZL3b | 2|H | 31 | 22.0 | 1.411 | 0.0006 | 20 | yes |
| ZL3b | 3|S | 116 | 99.3 | 1.168 | 0.0002 | 20 | yes |
| ZL3b | *|B | 158 | 105.2 | 1.502 | 0.0001 | 20 | yes |
| ZL3b | *|H | 282 | 204.3 | 1.381 | 0.0001 | 20 | yes |
| ZL3b | *|P | 38 | 26.8 | 1.420 | 0.0001 | 20 | yes |
| ZL3b | *|S | 116 | 99.3 | 1.168 | 0.0002 | 20 | yes |
| ZL3b | *|T | 41 | 26.6 | 1.544 | 0.0001 | 20 | yes |
| ZL3b | 2+3|H-B | 37 | 25.5 | 1.453 | 0.0001 | 20 | yes |
| IT2a | 1|H | 239 | 173.3 | 1.379 | 0.0001 | 20 | yes |
| IT2a | 1|P | 39 | 28.4 | 1.375 | 0.0002 | 18 | yes |
| IT2a | 2|B | 160 | 106.6 | 1.501 | 0.0001 | 20 | yes |
| IT2a | 2|H | 31 | 21.1 | 1.467 | 0.0006 | 20 | yes |
| IT2a | 3|S | 114 | 95.7 | 1.191 | 0.0001 | 20 | yes |
| IT2a | *|B | 160 | 106.6 | 1.501 | 0.0001 | 20 | yes |
| IT2a | *|H | 282 | 202.3 | 1.394 | 0.0001 | 20 | yes |
| IT2a | *|P | 39 | 28.4 | 1.375 | 0.0002 | 18 | yes |
| IT2a | *|S | 114 | 95.7 | 1.191 | 0.0001 | 20 | yes |
| IT2a | *|T | 40 | 25.9 | 1.546 | 0.0001 | 20 | yes |
| IT2a | 2+3|H-B | 36 | 24.3 | 1.482 | 0.0002 | 20 | yes |

p = .0001 is the floor of 10,000 shuffles, as T701's notes say. The per-pair O/E tables in `t701.md` are covered by the byte comparison.

## Data

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

The ledger has no earlier hash of these files, so identical output is the evidence that the data did not change. No replayed file is over 100 kB; no texts.sha256 is needed. No graph: replay and original are identical, so a plot would be a diagonal.
