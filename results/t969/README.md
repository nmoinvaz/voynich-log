# T969: supported

Every decisive number of T533 (F602) reproduces exactly on a full replay of its committed scripts. No subset was used.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| F602 median misses B | 1 | 1 | yes |
| F602 median misses A | 2 | 2 | yes |
| F602 traits matched B / A of 12 | 11 / 10 | 11 / 10 | yes |
| F602 B misses per seed | 1,3,1,1,1 | 1,3,1,1,1 | yes |
| F602 A misses per seed | 4,2,2,3,2 | 4,2,2,3,2 | yes |
| F602 B missed traits | [wordmi] [wordmi,near,types] [types] [types] [types] | [wordmi] [wordmi,near,types] [types] [types] [types] | yes |
| F602 A missed traits | [edge,R,near,types] [near,types] [near,types] [wordmi,near,types] [near,types] | [edge,R,near,types] [near,types] [near,types] [wordmi,near,types] [near,types] | yes |
| F602 drift B / A, median | +.271 / +.226 | +.271 / +.226 | yes |
| F602 drift Voynich B / A | +.255 / +.267 | +.255 / +.267 | yes |
| F602 near B, median / Voynich | +31.4% / +29.4% | +31.4% / +29.4% | yes |
| F602 near A, median / Voynich | +45.7% / +24.9% | +45.7% / +24.9% | yes |
| F602 edge B / A, median | +.243 / +.124 | +.243 / +.124 | yes |
| F602 edge Voynich B / A | +.250 / +.138 | +.250 / +.138 | yes |
| F602 slot-regular types B / Voynich | 50.7 / 49.6 | 50.7 / 49.6 | yes |
| t533.md slot-regular types A / Voynich | 59.8 / 50.4 | 59.8 / 50.4 | yes |
| F602 lowest reader | 99.43% | 99.43% | yes |
| F602 types missed B / A | 4/5 / 5/5 | 4/5 / 5/5 | yes |
| F602 split B, median / Voynich | 24.6% / 41.2% | 24.6% / 41.2% | yes |
| F602 split A, median / Voynich | 9.3% / 33.2% | 9.3% / 33.2% | yes |
| F602 h2 chars B, median / Voynich | 2.229 / 1.996 | 2.229 / 1.996 | yes |
| F602 fit near, h .25/.33/.4 | +9.9% / +16.8% / +21.8% | +9.9% / +16.8% / +21.8% | yes |
| F602 chosen h | 0.4 | 0.4 | yes |
| F602 h 0 = T530 B seed 590, lines and layout | identical | identical | yes |
| F602 h .5 r 0 = T525 card B seed 560, lines and layout | identical | identical | yes |
| F602 shared spellings, edge edits (10 texts) | 0, 0 | 0, 0 | yes |
| F602 verdict | favored | favored | yes |
| t533.md near matched B / A | 4/5 / 0/5 | 4/5 / 0/5 | yes |
| t533.md T530 B seeds matching types | 5/5 | 5/5 | yes |
| t533.md median B misses, T530 | 3 | 3 | yes |
| t533.md median B misses, T525 card h .5 | 3 | 3 | yes |

All 570 numeric positions in `t533.md` and `controls.md` match (`cells.csv`: file, line, position, logged, replayed).

## Compared files (`files.csv`, SHA-256 prefixes)

| File in `results/t533/` | Result |
|---|---|
| 20 text files (`*.lines.jsonl`, `*.layout.json`) | byte-identical |
| `t533.md`, `controls.md`, `t533.svg` | byte-identical |
| `t533.json` | same content, other key order (`jq -S` output is identical) |
| `t533.log` | same lines, other order |

The two order differences follow from the order in which workers finish jobs. The replay used one worker, the old run two.

## Commands

From the worktree root at `ff4589cb` plus the plan commit. Research checkout at `816e49d8`. `D=~/Source/voynich-log/dl`.
`W` is a scratch folder outside the repo; `W/res/t530` and `W/res/t525` link to the committed `results/t530` and `results/t525`.

```sh
A=(~/Source/voynich-research $D/bible $W/work $D $W/res/t533 $D)
PYTHONHASHSEED=0 gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
  scripts/t969_run.py scripts/t533_edge_card.py "${A[@]}" > $W/res/t533/t533.log 2>&1
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t533_report.py "${A[@]}"
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t533_graph.py "${A[@]}"
python3 -I -B scripts/t969_compare.py results/t533 $W/res/t533 results/t969
```

| Command | Exit code |
|---|---:|
| `t533_edge_card.py` | 0 |
| `t533_report.py` | 0 |
| `t533_graph.py` | 0 |
| `t969_compare.py` | 0 |

## Scripts

- No old script was changed, and no patched copy was needed.
- `scripts/t969_run.py` runs `t533_edge_card.py` unchanged with its pool held to one worker.
- `scripts/t969_time.py` timed one step for the plan.
- `scripts/t969_compare.py` writes the three CSV files.

`replay/` holds the replayed reports, JSON, log and graph. The replayed text files are not committed, since they are byte-identical.

## Limits

This is a replay. It reruns the same code and seeds on the same inputs, so it says nothing about whether T533's model or its trait
bands are right.
