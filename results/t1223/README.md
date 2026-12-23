# T1223 · T756 replays byte for byte

**Supported.** T756's committed scripts, rerun unchanged, give `gate.md` and
`tables.md` byte-identical to the originals. Every number in T756's README and
in F848 matches. All six planted faults stop the run.

[Issue 826](https://github.com/nmoinvaz/voynich-log/issues/826) · [Plan](plan.md) ·
[Every compared number](compare.md) · [Replayed files](replay/)

## Files

| File | Numbers | Result |
|---|---:|---|
| gate.md | 756 | byte-identical |
| tables.md | 64 | byte-identical |
| t756.svg | — | differs only in the host footnote (line 76) |

The replayed `gate.md` is also byte-identical to the one frozen at 8fca067f.
The original graph was drawn on an Apple M5 with 32 GB and macOS 27.0.1.
This one was drawn on an M5 Pro with 48 GB and macOS 27.2.1.

## Numbers in the README and F848

| Comparison | Reader | Detections (of 20, 16 needed) | Odds ratio | 95% interval | T756 | Replay |
|---|---|---:|---:|---|---|---|
| Older joins | FG2a | 12 | 42.176572 | 19.635762 to 146.317000 | matches | equal |
| Older joins | CD2a | 4 | 86.398332 | 33.965254 to 499.273357 | matches | equal |
| Length | ZL | 20 | 1.852730 | 1.486960 to 2.373011 | matches | equal |
| Length | GC2a | 18 | 2.295347 | 1.873255 to 2.863413 | matches | equal |

| Other number | T756 | Replay |
|---|---|---|
| FG2a joins at two commas, at two periods, denominator strata | 67/118, 61/5,270, 11 | same |
| CD2a joins at two commas, at two periods, denominator strata | 46/71, 39/3,490, 6 | same |
| Currier infinite bootstrap draws | 5 | 5 |
| Planted faults that stop the run | 6 | 6 |

Numbers quoted from earlier tasks were checked against their committed tables,
not rerun.

| Quoted claim | Source | Value there |
|---|---|---|
| "just one stratum" in the FG2a denominator | results/t755/tables.md | 1 |
| "none for Currier" | results/t755/tables.md | 0 |
| ZL odds smaller than T749's | results/t749/tables.md:7 | 4.585509, against 1.852730 here |
| GC2a odds smaller than T749's | results/t749/tables.md:8 | 6.500267, against 2.295347 here |

## Commands

From the worktree root.

| Command | Exit |
|---|---:|
| `bash scripts/t1223_run.sh` | 0 |
| ↳ `t756_section.py … gate` | 0 |
| ↳ `t756_section.py … score` | 0 |
| ↳ `… score --mutate=section` (ValueError: section pooling) | 1 |
| ↳ `… score --mutate=page` (ValueError: page fixture) | 1 |
| ↳ `… score --mutate=plant` (ValueError: conditional probability) | 1 |
| ↳ `… score --mutate=unit` (ValueError: native compound units) | 1 |
| ↳ `… score --mutate=local` (ValueError: off-page counts) | 1 |
| ↳ `… score --mutate=gate` (ValueError: frozen gate) | 1 |
| ↳ `t1223_graph.py` | 0 |
| `python3.14 -I -B scripts/t1223_compare.py` | 0 |

The six exits of 1 are the expected result. [exits.txt](replay/exits.txt) records
them. `…` stands for the four path arguments in `scripts/t1223_env.sh`.

## Changes from the old commands

* Python 3.14.10 with NumPy 2.5.5 through `uv run`, since T756's
  `negative-mass/.venv` is not on this machine.
* `scripts/t1223_graph.py` writes into `replay/` instead of `results/t756/`.
* No old script was edited.
