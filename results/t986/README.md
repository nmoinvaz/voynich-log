# T986: supported

Every number in `results/t524/t524.md` and in row F591 reproduces on a full replay of T524's committed scripts. No subset was
used. F591's own verdict (undecided) reproduces with it.

## Files

| File | Against `results/t524/` |
|---|---|
| 20 text and layout files | byte-identical (`texts.sha256`) |
| `controls.md` | byte-identical |
| `t524.json` | byte-identical |
| `t524.svg` | byte-identical |
| `t524.md` | generated part identical; the hand-written Reading and Exploratory sections are not written by the script |

The tables of `t524.md` are in the generated part, so they match as a whole.

## Compared numbers

Numbers in row F591 and in the hand-written sections, computed from the replayed `t524.json` (`numbers.csv`):

| Number | Logged | Replayed | Match |
|---|---|---|---|
| F591 split share A / B, % | 26.7 / 38.6 | 26.7 / 38.6 | yes |
| F591 split share Voynich, % | 33.2 / 41.2 | 33.2 / 41.2 | yes |
| F591 singletons A / B, % | 72.7 / 72.3 | 72.7 / 72.3 | yes |
| F591 singletons Voynich, % | 68.8 / 67.9 | 68.8 / 67.9 | yes |
| F591 edge excess A / B | +.127 / +.238 | +.127 / +.238 | yes |
| F591 edge excess Voynich | +.138 / +.250 | +.138 / +.250 | yes |
| F591 reader, lowest and highest, % | 99.38 / 99.50 | 99.38 / 99.50 | yes |
| F591 median misses A / B | 6 / 5 | 6 / 5 | yes |
| F591 traits missed by all ten seeds include | wordmi, near, drift | wordmi, near, drift | yes |
| F591 h2 glyphs A / Voynich | 2.173 / 2.324 | 2.173 / 2.324 | yes |
| F591 h2 glyphs A, past the .15 bar, bit | .001 | .001 | yes |
| F591 B types per 10k / Voynich | 3118 / 2307 | 3118 / 2307 | yes |
| F591 B word-length CV / Voynich | .478 / .354 | .478 / .354 | yes |
| F591 B seed 550 misses | wordmi, near, drift, types, CV | wordmi, near, drift, types, CV | yes |
| Reading: seeds passing split, singletons and edge | 10 | 10 | yes |
| Reading: B seeds passing h2 | 5 | 5 | yes |
| Reading: A h2 glyphs difference, bit | -.151 | -.151 | yes |
| Reading: A seeds passing h2 | 2 | 2 | yes |
| Reading: fewest misses on any seed above 4 | yes | yes | yes |
| Reading: A alone, missed on all five A seeds | R, halves, Rlast | R, halves, Rlast | yes |
| Reading: B alone, missed on all five B seeds | types, CV | types, CV | yes |
| Exploratory: T509 median misses (logged t509.json) | 3 | 3 | yes |
| Exploratory: types per 10k, T509 (logged t509.md) to T524 | 2383 / 3118 | 2383 / 3118 | yes |
| Exploratory: word-length CV, T509 to T524 | .384 / .478 | .384 / .478 | yes |

The T509 side of the three Exploratory rows is read from T509's logged files, not replayed. T524's control rescored T509's B
seed 480 only, with a largest gate difference of 0.

## Commands

From the worktree root at plan commit 2d527c79, `W` a scratch folder, research checkout at 816e49d8.

| Command | Exit |
|---|---:|
| `sh scripts/t986_replay.sh $W` | 0 |
| ... `scripts/t524_one_cipher.py` (inside it, 1 worker) | 0 |
| ... `scripts/t524_graph.py` (inside it) | 0 |
| `python3 -I -B scripts/t986_compare.py $W` | 0 |

The replay took 2.5 minutes.

## Changes to old scripts

None, and no patched copy. `scripts/t986_run.py` runs `t524_one_cipher.py` unchanged and holds its two-worker pool to one.
`$W/res/t515` and `$W/res/t509` are links to the committed folders, which the script reads.

## Disagreements with the text

None found. `replay/` holds the replayed `controls.md`, `t524.json`, `t524.md`, `t524.svg`, the run log and the graph's table.
