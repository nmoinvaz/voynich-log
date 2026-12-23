# T1070: does T514 reproduce on a replay of its own scripts?

**Verdict: supported.** Every output of T514's scripts reproduces byte for byte, except the graph's host footnote.
Every number in F580 reproduces, so T514's refutation stands as logged.

The replay was full, with no subset, at most 2 workers at nice 10. It took about 90 s. No old script was changed or
patched. `plan.md` was committed before any replay run.

`results/t514/plan.md` is an input and is not compared. `t514.md` ends with hand-written "Run history" and "Reading"
sections that no script writes. Their T514 numbers were read against the replayed `t514.md` and `beyond.md`, and agree.

## Files

| File in `results/t514/` | Numbers | Result |
|---|---:|---|
| `beyond.json` | 202 | byte-identical |
| `beyond.md` | 37 | byte-identical |
| `common_r020_v020_A_seed455.layout.json` | 1,722 | byte-identical |
| `common_r020_v020_A_seed455.lines.jsonl` | 1,722 lines | byte-identical |
| `common_r020_v020_A_seed456.layout.json` | 1,712 | byte-identical |
| `common_r020_v020_A_seed456.lines.jsonl` | 1,712 lines | byte-identical |
| `common_r020_v020_A_seed457.layout.json` | 1,710 | byte-identical |
| `common_r020_v020_A_seed457.lines.jsonl` | 1,710 lines | byte-identical |
| `common_r020_v020_A_seed458.layout.json` | 1,716 | byte-identical |
| `common_r020_v020_A_seed458.lines.jsonl` | 1,716 lines | byte-identical |
| `common_r020_v020_A_seed459.layout.json` | 1,701 | byte-identical |
| `common_r020_v020_A_seed459.lines.jsonl` | 1,701 lines | byte-identical |
| `common_r020_v020_B_seed460.layout.json` | 2,626 | byte-identical |
| `common_r020_v020_B_seed460.lines.jsonl` | 2,626 lines | byte-identical |
| `common_r020_v020_B_seed461.layout.json` | 2,647 | byte-identical |
| `common_r020_v020_B_seed461.lines.jsonl` | 2,647 lines | byte-identical |
| `common_r020_v020_B_seed462.layout.json` | 2,656 | byte-identical |
| `common_r020_v020_B_seed462.lines.jsonl` | 2,656 lines | byte-identical |
| `common_r020_v020_B_seed463.layout.json` | 2,652 | byte-identical |
| `common_r020_v020_B_seed463.lines.jsonl` | 2,652 lines | byte-identical |
| `common_r020_v020_B_seed464.layout.json` | 2,645 | byte-identical |
| `common_r020_v020_B_seed464.lines.jsonl` | 2,645 lines | byte-identical |
| `diag.txt` | 6 | byte-identical |
| `failed_run.log` | 124 | byte-identical |
| `failed_run.md` | 12 | byte-identical |
| `slips_v.svg` | 1,127 | only the host footnote differs (line 112) |
| `t514.json` | 1,017 | byte-identical |
| `t514.log` | 521 | byte-identical |
| `t514.md` | 412 | generated part byte-identical; lines 96-122 are hand-written |

## F580

| Quantity | Ledger | Replay |
|---|---|---|
| verdict | refuted | refuted |
| chosen v (grid top) | .2 | .2 |
| A singletons at v .2 | .603 | .603 |
| Voynich A singletons | .688 | .688 |
| the bar, 10% below | .619 | .619 |
| A types gap at v .2 | +11.8% | +11.8% |
| B singletons at v .2 | .520 | .520 |
| Voynich B singletons | .679 | .679 |
| B types gap at v .2 | +43% | +43% |
| B traits missed at v .2 | 6 | 6 |
| once-only share of slipped words | 44-48% | 44-48% |
| A singletons v 0/.1/.2 | .518/.568/.603 | .518/.568/.603 |
| A types v 0/.1/.2 | 2,621/2,969/3,316 | 2,621/2,969/3,316 |
| A misses v 0/.1/.2 | 3/3/4 | 3/3/4 |
| B types at v .2 | 3,303 | 3,303 |
| A singletons at v .3 | .617 | .617 |
| control: Timm misses A/B | 7/4 | 7/4 |
| control: v 0 against T503 | 10/10 | 10/10 |
| control: legal slips after the fix | pass | pass |
| first run's illegal slips | 103 of 2,229 | 103 of 2,229 |

20 of 20 the same

F580's numbers are also in `f580.csv`. The T514 line in `STRUCTURE.md` states no number; the replayed landing shares
(more than half of slipped words stand elsewhere) agree with it.

`diag_current.txt` is the committed `t514_diag.py` against the fixed script: 0 illegal slips of 2,229. T514 saved no
such output, so it is not compared.

## Commands and exit codes

    sh scripts/t1070_run.sh ~/Source/voynich-log-wt/replay/t1070
    sh scripts/t1070_prefix.sh ~/Source/voynich-log-wt/replay/t1070     # the rerun; the line above now calls it
    python3.14 -I -B scripts/t1070_compare.py ~/Source/voynich-log-wt/replay/t1070

The scripts ran from `~/Source/voynich-research` (816e49d) as `PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B`.
`-I` is not used, since the scripts assert that `PYTHONHASHSEED` is honored. `plan.md` lists each script's arguments.

| Step | Script | Exit | Note |
|---|---|---:|---|
| pen_slips | `t514_pen_slips.py` | 0 | |
| beyond | `t514_beyond.py` | 0 | |
| graph | `t514_graph.py` | 0 | |
| diag_current | `t514_diag.py` | 0 | |
| prefix_pen_slips, first | `t514_pen_slips.py` at b8495298 | 0 | |
| prefix_diag, first | `t514_diag.py` at b8495298 | 0 | wrong import, see below |
| prefix_pen_slips, rerun | `t514_pen_slips.py` at b8495298 | 0 | `control-failed`, as logged |
| prefix_diag, rerun | `t514_diag.py` at b8495298 | 0 | |
| compare | `t1070_compare.py` | 0 | |

## One wrapper error

The first `prefix_diag` reported 0 illegal slips against the logged 103. The wrapper had set `PYTHONPATH=scripts`, and
`mx` puts its own folder first on the path, so the diagnosis imported the fixed script instead of the pre-fix one. The
fix takes the whole `scripts/` tree of b8495298 (`plan.md`, amendment). The fault was in T1070's wrapper, not in T514.

## Changed or added files

| File | What it does |
|---|---|
| `scripts/t1070_run.sh` | runs T514's four scripts into `results/t1070/replay/` |
| `scripts/t1070_prefix.sh` | runs the first failed run and its diagnosis from the tree of b8495298 |
| `scripts/t1070_time.py` | the timing step of the plan |
| `scripts/t1070_compare.py` | builds the two tables above and `f580.csv` |

The scripts read T503's saved texts from beside their output folder, so the wrappers link `results/t503` there. The
links are not committed.
