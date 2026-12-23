# T1124: T460 replay (issue #727)

**Verdict: supported.** Every decisive number in T460's results and F543 reproduces exactly. `h2.json` is byte-identical, `h2.md` is byte-identical over its 40 generated lines, and `h2_h1.svg` differs only in the host-spec footer.

Replayed on origin/main `fdeca2a4` with the data in `~/Source/voynich-research` (REPO) and `~/Source/voynich-log/dl` (BIBLES, DL). The full replay took 28 s, so no subset was declared. No script in the chain calls the solver, so no solver build was needed.

## File comparison

| File | Result |
|---|---|
| `h2.json` | byte-identical (`cmp`) |
| `h2.md` | first 2018 bytes (the 40 lines the script writes) byte-identical. T460's file has 15 more lines (Verdict, Limits) written by hand, checked below |
| `h2_h1.svg` | identical except the footer host string (`Apple M5, 32 GB, macOS 27.0.1` there, `Intel(R) Core(TM) i7-7700 CPU @ 3.60GHz` here) |
| `score` tables | no stored copy; match the prose (below) |

## Currier A/B statements (`score`, exploratory)

| Claim in h2.md / F543 | Replayed (`replay/score.md`) | Match |
|---|---|---|
| Naibbe fails against Currier A, glyph tokens .17 off | 2.152 vs 2.324 = .172, fail | yes |
| Naibbe passes against Currier B | .069 single, .069 glyph off, pass | yes |
| Timm fails against Currier A | glyph 2.172 vs 2.323 = .151, fail | yes |
| Timm passes against Currier B | .073 single, .138 glyph off, pass | yes |

The score inputs came from `scripts/t1124_inputs.py` (T460 stored none); hashes are in `replay/texts.sha256`. Naibbe against ZL all (2.080/2.165, pass) and Timm (2.023/2.172, fail) match the study table as well.

## Compared numbers

Every float and token count in `h2.json` (135 values) is identical. The table below lists the ones F543 and `h2.md` quote.

| Source | Claim | Logged | Replayed | Match |
|---|---|---:|---:|---|
| h2.json | Voynich ZL H1 single | 3.871 | 3.871 | yes |
| h2.json | Voynich ZL h2 single | 2.107 | 2.107 | yes |
| h2.json | Voynich ZL H1 glyph | 3.858 | 3.858 | yes |
| h2.json | Voynich ZL h2 glyph | 2.234 | 2.234 | yes |
| h2.json | Naibbe H1 single | 3.883 | 3.883 | yes |
| h2.json | Naibbe h2 single | 2.080 | 2.080 | yes |
| h2.json | Naibbe H1 glyph | 3.852 | 3.852 | yes |
| h2.json | Naibbe h2 glyph | 2.165 | 2.165 | yes |
| h2.json | Timm H1 single | 3.794 | 3.794 | yes |
| h2.json | Timm h2 single | 2.023 | 2.023 | yes |
| h2.json | Timm H1 glyph | 3.727 | 3.727 | yes |
| h2.json | Timm h2 glyph | 2.172 | 2.172 | yes |
| h2.json | Latin Bible plain H1 single | 3.954 | 3.954 | yes |
| h2.json | Latin Bible plain h2 single | 3.313 | 3.313 | yes |
| h2.json | Latin Bible plain h2 glyph | 3.313 | 3.313 | yes |
| h2.json | Latin Pliny plain H1 single | 3.998 | 3.998 | yes |
| h2.json | Latin Pliny plain h2 single | 3.412 | 3.412 | yes |
| h2.json | Latin Pliny plain h2 glyph | 3.412 | 3.412 | yes |
| h2.json | GC2a (v101) H1 single | 4.052 | 4.052 | yes |
| h2.json | GC2a (v101) h2 single | 2.550 | 2.550 | yes |
| h2.json | GC2a (v101) h2 glyph | 2.550 | 2.550 | yes |
| F543 | Voynich ZL h2 single 2.107 | 2.107 | 2.107 | yes |
| F543 | Voynich ZL h2 glyph 2.234 | 2.234 | 2.234 | yes |
| F543 | Voynich ZL H1 3.871 | 3.871 | 3.871 | yes |
| F543 | Naibbe h2 single 2.080 | 2.080 | 2.080 | yes |
| F543 | Naibbe h2 glyph 2.165 | 2.165 | 2.165 | yes |
| F543 | Timm h2 single 2.023 | 2.023 | 2.023 | yes |
| F543 | Timm h2 glyph 2.172 | 2.172 | 2.172 | yes |
| F543 | Timm glyph off .169 | 0.169 | 0.169 | yes |
| F543 | Bible plain h2 3.313 | 3.313 | 3.313 | yes |
| F543 | Pliny plain h2 3.412 | 3.412 | 3.412 | yes |
| F543 | GC2a v101 h2 2.550 | 2.550 | 2.550 | yes |
| h2.md Limits | GC2a .44 above ZL single | 0.440 | 0.443 | yes |
| h2.md Limits | ZL B .17 from ZL all, glyph | 0.170 | 0.173 | yes |
| h2.md Verdict | Timm fails by .019 on glyph | 0.019 | 0.019 | yes |

## Commands and exit codes

All run from the worktree, `SCRATCH` set to a scratchpad folder, each under `nice -n 10 python3.14 -I -B`. Wrapper: `scripts/t1124_run.sh` (also `t1124_inputs.py`, `t1124_compare.py`).

| Step | Command | Exit |
|---|---|---:|
| study | `t460_h2.py $R $DL/bible $SCRATCH/work $DL study results/t1124/replay/h2.md` | 0 |
| graph | `t460_graph.py results/t1124/replay/graph_wt` (staged tree; staging and the out-of-scope `gates.svg` moved to `~/.Trash`) | 0 |
| inputs | `t1124_inputs.py $R $DL/bible $SCRATCH/work $DL $SCRATCH/inputs` | 0 |
| score | `t460_h2.py $R $DL/bible $SCRATCH/work $DL score naibbe.lines.jsonl timm.lines.jsonl` | 0 |
| compare | `t1124_compare.py $PWD` | 0 |

with `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`.

## Caveats

- T460 recorded no argument line; the paths follow the script's usage string. Byte-identical output makes a different pairing unlikely.
- The data checkouts were not hashed at T460 time, so "same data" rests on the identical output.
