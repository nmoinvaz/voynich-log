# T1124: replay of T460 (issue #727)

Rule from the issue: run T460's committed scripts unchanged on the current data; compare every number in
`results/t460/` and in F543. Supported if every decisive number reproduces exactly (or files are
byte-identical); refuted if one differs; undecided if a script cannot run.

## Source of the commands
T460's results and tasks.csv row give no argument line. The usage line in `scripts/t460_h2.py` is
`t460_h2.py REPO BIBLES WORK DL study OUT.md`. `WORK` is unused by the script. Paths chosen here:

| Arg | Value |
|---|---|
| REPO | `~/Source/voynich-research` (holds `voynich_20261028/`, `voynich_phase6/`) |
| BIBLES | `~/Source/voynich-log/dl/bible` |
| DL | `~/Source/voynich-log/dl` |
| WORK | scratchpad dir (unused) |

No script in the chain seeds a random generator; the study is deterministic by construction (confirmed by the
byte comparison, not assumed). No script calls the solver (`repeat_screen.py` only mentions it in a docstring),
so step 4a does not apply. Last solver commit, for the record: `71c3a35b`.

## Commands (all `nice -n 10 python3.14 -I -B`, one process at a time, run by `scripts/t1124_run.sh`)
1. `t460_h2.py REPO BIBLES WORK DL study results/t1124/replay/h2.md` writes `h2.md` and `h2.json` (T460's tables).
2. `t460_graph.py results/t1124/replay/graph_wt`: the graph script writes into `WT/results/t460/` and
   `WT/results/t456/`, so it runs on a staged tree under `replay/graph_wt/` holding the replayed `h2.json` and
   the committed `results/t456/gates.md`. It draws `h2_h1.svg` (T460) and `gates.svg` (T456, out of scope, not kept).
3. `scripts/t1124_inputs.py` (new, listed below) writes the Naibbe and Timm texts as `.lines.jsonl`.
4. `t460_h2.py REPO BIBLES WORK DL score naibbe.lines.jsonl timm.lines.jsonl` prints the Currier A/B tables
   behind the "Limits" paragraph of `h2.md` and the F543 text (exploratory; no stored copy exists, so these
   are checked against the prose only).

## Wrapper files
- `scripts/t1124_run.sh`: runs the four steps, records exit codes in `replay/exit_codes.txt`.
- `scripts/t1124_inputs.py`: builds the score inputs from `T.panel`. T460 has no stored input files, so this is an
  assumption about what was scored. It is not a change to any T460 script.

## Run time
One small step, building the panel (`T.panel`, which dominates the study): 9.4 s. The full replay is expected
to take under 5 minutes. No subset is needed (limit: 1 hour of one process).

## Comparison (done after the run, in README.md)
- `h2.md`, `h2.json`, `h2_h1.svg`: `cmp` against `results/t460/`. Decisive numbers: every table cell, the
  controls verdict, and the F543 numbers (ZL 2.107/2.234 and H1 3.871; Naibbe 2.080/2.165; Timm 2.023/2.172,
  off .169; Bible 3.313; Pliny 3.412; GC2a 2.550).
- Limits paragraph (Currier A/B statements, B .17 from ZL all, GC2a .44 above EVA): checked against `score` output
  and the tables; exploratory, reported but not decisive.
- Generated texts over 100 kB are not committed; `texts.sha256` lists them.
