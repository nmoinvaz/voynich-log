# T1097: Does T686 reproduce on a replay of its own scripts?

**Verdict: supported.** 8 of 8 output files are byte-identical to `results/t686/`.
77 of 77 hand-written entries in `report.md`, `plan.md` and row F773 match the replay.

The replay gives T686's result again: 60 powered pairs and 0 excess pairs in 4,800 generated lines, against
10, 7 and 8 excess pairs in the Voynich readings.

## Runs

The full replay ran; no subset. Inputs and the four sed edits are in `plan.md`. SCRATCH is a scratch folder.

| Step | Command | Exit | Time |
|---|---|---:|---:|
| Gate | `bash scripts/t1097_run.sh SCRATCH gate` | 0 | 22 s |
| Score | `bash scripts/t1097_run.sh SCRATCH score` | 0 | 11 s |
| Compare | `t1097_compare.py ~/Source/voynich-research SCRATCH/dl` | 0 | |

The compare command runs under `uv run -q --no-project --python python3.14 --with numpy python -I -B`.
It exits 1 if a logged entry differs.

The replayed gate was committed before the score ran. T686's own gate-before-score order also holds in the
commits of `runs/i288-t686`: plan cd2dd198, gate d88ed2c5, results after.

No replayed file exceeds 100 kB. The script stores no generated text; its hashes are in `check.json`.

## Files

| File | Bytes | cmp |
|---|---:|---|
| check.json | 1139 | identical |
| gate.json | 43138 | identical |
| gate.md | 793 | identical |
| gate.log | 1998 | identical |
| scores.json | 84094 | identical |
| scores.md | 2238 | identical |
| tables.md | 51622 | identical |
| score.log | 2245 | identical |

## Compared numbers

Rows of the tied BH-p table are matched by pair name.

| Logged at | What | Logged | Replayed | Match |
|---|---|---|---|---|
| report.md:25 | Lines | 1200 \| 1200 | 1200 \| 1200 | yes |
| report.md:26 | Words | 10832 \| 10832 | 10832 \| 10832 | yes |
| report.md:27 | Types | 2228 \| 2228 | 2228 \| 2228 | yes |
| report.md:28 | Mean word length (characters) | 4.705 \| 4.705 | 4.705 \| 4.705 | yes |
| report.md:29 | Mean line length (characters) | 50.49 \| 50.49 | 50.49 \| 50.49 | yes |
| report.md:48 | Timm 4,800 lines | 168 \| 4800 \| 116 \| 60 \| pass \| 20/20 | 168 \| 4800 \| 116 \| 60 \| pass \| 20/20 | yes |
| report.md:49 | Timm 4,800 lines, own paragraphs (beside) | 947 \| 4800 \| 90 \| 36 \| pass \| 20/20 | 947 \| 4800 \| 90 \| 36 \| pass \| 20/20 | yes |
| report.md:50 | First 1,200 lines (control) | 42 \| 1200 \| 64 \| 13 \| set aside \| 20/20 | 42 \| 1200 \| 64 \| 13 \| set aside \| 20/20 | yes |
| report.md:51 | Voynich ZL3b (control) | 712 \| 4023 \| 89 \| 51 \| pass \| 19/20 | 712 \| 4023 \| 89 \| 51 \| pass \| 19/20 | yes |
| report.md:57 | Voynich ZL3b | 89 \| 51 \| 10 \| 0 \| 4 | 89 \| 51 \| 10 \| 0 \| 4 | yes |
| report.md:58 | Voynich GC2a | 89 \| — \| 7 \| 0 \| 3 | 89 \| — \| 7 \| 0 \| 3 | yes |
| report.md:59 | Voynich IT2a | 89 \| — \| 8 \| 0 \| 3 | 89 \| — \| 8 \| 0 \| 3 | yes |
| report.md:60 | Timm 4,800 lines | 116 \| 60 \| 0 \| 2 \| 0 | 116 \| 60 \| 0 \| 2 \| 0 | yes |
| report.md:61 | Timm 4,800 lines, own paragraphs | 90 \| 36 \| 0 \| 0 \| 0 | 90 \| 36 \| 0 \| 0 \| 0 | yes |
| report.md:69 | Voynich ZL3b | ch→t 13/6.7, s→p 14/8.0, q→ch 63/37.1, q→sh 52/31.8, o→q 130/93.4, o→t 37/27.0, d→q 119/87.4, y→d 114/89.1, y→o 94/73.9, s→q 75/59.5 | ch→t 13/6.7, s→p 14/8.0, q→ch 63/37.1, q→sh 52/31.8, o→q 130/93.4, o→t 37/27.0, d→q 119/87.4, y→d 114/89.1, y→o 94/73.9, s→q 75/59.5 | yes |
| report.md:70 | Voynich GC2a | q→ch 62/38.7, q→sh 50/32.4, o→q 128/93.0, d→q 115/87.5, y→o 93/71.1, s→q 74/57.0, y→d 107/85.8 | q→ch 62/38.7, q→sh 50/32.4, o→q 128/93.0, d→q 115/87.5, y→o 93/71.1, s→q 74/57.0, y→d 107/85.8 | yes |
| report.md:71 | Voynich IT2a | ch→t 12/5.7, q→ch 62/35.8, q→sh 53/32.8, o→q 134/95.7, d→q 123/90.3, y→o 90/69.5, s→q 76/59.0, y→d 110/85.5 | ch→t 12/5.7, q→ch 62/35.8, q→sh 53/32.8, o→q 134/95.7, d→q 123/90.3, y→o 90/69.5, s→q 76/59.0, y→d 110/85.5 | yes |
| report.md:72 | Timm, both cuts | none | none | yes |
| report.md:81 | o→p | 66 \| 46.7 \| 1.41 \| .056 | 66 \| 46.7 \| 1.41 \| .056 | yes |
| report.md:82 | p→ch | 115 \| 93.2 \| 1.23 \| .056 | 115 \| 93.2 \| 1.23 \| .056 | yes |
| report.md:83 | ch→k | 103 \| 82.3 \| 1.25 \| .086 | 103 \| 82.3 \| 1.25 \| .086 | yes |
| report.md:84 | k→a | 80 \| 62.9 \| 1.27 \| .086 | 80 \| 62.9 \| 1.27 \| .086 | yes |
| report.md:95 | y→o | 1.27 [20] \| 1.31 \| 1.29 \| 0.95 [20] \| 0.98 [20] | 1.27 [20] \| 1.31 \| 1.29 \| 0.95 [20] \| 0.98 [20] | yes |
| report.md:96 | y→d | 1.28 [20] \| 1.25 \| 1.29 \| 0.69 [0] \| 0.84 [20] | 1.28 [20] \| 1.25 \| 1.29 \| 0.69 [0] \| 0.84 [20] | yes |
| report.md:97 | o→q | 1.39 [20] \| 1.38 \| 1.40 \| 1.24 [20] \| 1.17 [20] | 1.39 [20] \| 1.38 \| 1.40 \| 1.24 [20] \| 1.17 [20] | yes |
| report.md:98 | d→q | 1.36 [20] \| 1.31 \| 1.36 \| 0.99 [0] \| 1.14 [1] | 1.36 [20] \| 1.31 \| 1.36 \| 0.99 [0] \| 1.14 [1] | yes |
| report.md:99 | s→q | 1.26 [20] \| 1.30 \| 1.29 \| not eligible \| not eligible | 1.26 [20] \| 1.30 \| 1.29 \| not eligible \| not eligible | yes |
| report.md:100 | q→ch | 1.70 [20] \| 1.60 \| 1.73 \| 0.80 [20] \| 1.03 [20] | 1.70 [20] \| 1.60 \| 1.73 \| 0.80 [20] \| 1.03 [20] | yes |
| report.md:101 | q→sh | 1.63 [20] \| 1.54 \| 1.62 \| 0.95 [0] \| 1.01 [20] | 1.63 [20] \| 1.54 \| 1.62 \| 0.95 [0] \| 1.01 [20] | yes |
| report.md:118 | Voynich A | 1443 \| 0.387 \| 0.273 \| 16.15 | 1443 \| 0.387 \| 0.273 \| 16.15 | yes |
| report.md:119 | Voynich B | 2384 \| 0.579 \| 0.186 \| 15.05 | 2384 \| 0.579 \| 0.186 \| 15.05 | yes |
| report.md:120 | Timm 4,800 lines | 4632 \| 0.991 \| 0.110 \| 10.29 | 4632 \| 0.991 \| 0.110 \| 10.29 | yes |
| report.md:121 | seed 19 | 1158 \| 1.036 \| 0.143 \| 2.37 | 1158 \| 1.036 \| 0.143 \| 2.37 | yes |
| report.md:122 | seed 1 | 1158 \| 0.987 \| 0.174 \| 5.04 | 1158 \| 0.987 \| 0.174 \| 5.04 | yes |
| report.md:123 | seed 2 | 1158 \| 0.954 \| 0.180 \| 3.62 | 1158 \| 0.954 \| 0.180 \| 3.62 | yes |
| report.md:124 | seed 3 | 1158 \| 0.985 \| 0.205 \| 3.05 | 1158 \| 0.985 \| 0.205 \| 3.05 | yes |
| report.md:3 | headline verdict, lines, powered | Voynich-specific against it / 4,800 / 60 | Voynich-specific against it / 4,800 / 60 | yes |
| report.md:4 | headline excess pairs | 0 / 10 / 7 / 8 | 0 / 10 / 7 / 8 | yes |
| report.md:13 | Port check | byte for byte | byte for byte | yes |
| report.md:14 | Powered pairs | 60 / 116 | 60 / 116 | yes |
| report.md:15 | Excess pairs  7 | 0 | 0 | yes |
| report.md:37 | First 1,200 lines, coded | equal | equal | yes |
| report.md:38 | First 1,200 lines, gate | 13 | 13 | yes |
| report.md:39 | Voynich ZL3b gate | 51 | 51 | yes |
| report.md:40 | IT2a scores  T658 | 89 / 0 | 89 / 0 | yes |
| report.md:41 | Voynich same-opening | .387 / .579 | .387 / .579 | yes |
| report.md:42 | Voynich opening MI | 16.15 / 15.05 | 16.15 / 15.05 | yes |
| report.md:21 | first line where the 2,800 and 4,800 line runs differ | 1,200 | 1,200 | yes |
| report.md:74 | Shortages kept in the page-cut | k→p / 5/20.6 / p→k / 6/22.9 | k→p / 5/20.6 / p→k / 6/22.9 | yes |
| report.md:105 | seven powered on pages | y→o, o→q and q→ch | y→o, o→q and q→ch | yes |
| report.md:107 | d→q power | no power | no power | yes |
| report.md:107 | s→q eligibility | not eligible | not eligible | yes |
| report.md:108 | O/E range of y→o, y→d, o→q, d→q, s→q | 1.25 / 1.40 | 1.25 / 1.40 | yes |
| report.md:126 | Adjacent openings in the generator | 10.3 | 10.3 | yes |
| report.md:128 | (O/E .99) | .99 | .99 | yes |
| plan.md:4 | Already known for the first | 13 / 64 | 13 / 64 | yes |
| plan.md:4 | same-opening O/E 1.036 | 1.036 | 1.036 | yes |
| plan.md:45 | Voynich ZL3b gate | 51 | 51 | yes |
| plan.md:47 | Voynich same-opening | .387 / .579 | .387 / .579 | yes |
| plan.md:48 | Voynich opening MI | 16.15 / 15.05 | 16.15 / 15.05 | yes |
| findings.csv:774 | lines, page size | 4,800 / 29 | 4,800 / 29 | yes |
| findings.csv:774 | powered, excess | 60 / 0 | 60 / 0 | yes |
| findings.csv:774 | Voynich excess | 10 / 7 / 8 | 10 / 7 / 8 | yes |
| findings.csv:774 | own paragraphs excess, powered | 0 / 36 | 0 / 36 | yes |
| findings.csv:774 | Timm pages counts | 116 / 60 / 0 / 2 | 116 / 60 / 0 / 2 | yes |
| findings.csv:774 | shortages kept | 5/20.6 / 6/22.9 | 5/20.6 / 6/22.9 | yes |
| findings.csv:774 | nearest to passing | o>p / 1.41 / .056 | o>p / 1.41 / .056 | yes |
| findings.csv:774 | same-opening O/E | .991 / .387 / .579 | .991 / .387 / .579 | yes |
| findings.csv:774 | opening MI z | 10.29 / 16.15 / 15.05 | 10.29 / 16.15 / 15.05 | yes |
| findings.csv:774 | port check | 19 / 1,200 / byte for byte | 19 / 1,200 / byte for byte | yes |
| findings.csv:774 | first 1,200 control | 13 / equal | 13 / equal | yes |
| findings.csv:774 | Voynich control | 51 / 89 / equal | 51 / 89 / equal | yes |
| findings.csv:774 | seven powered on pages | y>o, o>q and q>ch | y>o, o>q and q>ch | yes |
| findings.csv:774 | five pairs' O/E range | 1.25 / 1.40 | 1.25 / 1.40 | yes |
| findings.csv:774 | page size in the script | 29 | 29 | yes |
| report.md:108 | plant size in t658_pairs.power | 1.7 | 1.7 | yes |
| findings.csv:774 | plant size in t658_pairs.power | 1.7 | 1.7 | yes |
