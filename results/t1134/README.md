# T1134 · Does T929 reproduce?

**Supported.** T929's committed scripts, unchanged, give the same numbers. All 8 CSVs in
results/t929 are byte-identical in the replay, and all 36 numbers or statements rebuilt from the
replay are found in T929's README, F1018, the F736 caveat and T929's rule. F1018 stands: six of
21 witnesses move more than 5% of later lines.

![Share of later lines that move, per witness](t1134.svg)

## Files

| file | rows | numeric cells | byte-identical |
|---|---:|---:|---|
| call.csv | 1 | 0 | yes |
| causes.csv | 3 | 3 | yes |
| changes.csv | 3,320 | 16,600 | yes |
| fixtures.csv | 7 | 14 | yes |
| gate.csv | 36 | 360 | yes |
| summary.csv | 21 | 336 | yes |
| totals.csv | 2 | 32 | yes |
| transitions.csv | 164 | 492 | yes |

[compare.csv.gz](compare.csv.gz) lists all 17,837 numeric cells, old against new. The
`gate.csv` frozen at 73172d79 also equals the replayed one. The largest replayed file is 86,556
bytes, so no `texts.sha256` was needed. T929 saves no transcription text.

## Commands

Run by `scripts/t1134_run.sh DL` from the worktree root, one process at `nice -n 10`. `PY` is
`uv run -q --no-project --with numpy==2.5.5 python -I -B` (CPython 3.14.10).
`ARGS` is `~/Source/voynich-research $DL/bible scripts $DL`.

| # | command | exit | seconds | result |
|---:|---|---:|---:|---|
| 1 | `PY scripts/t929_gate.py ARGS --verify` | 0 | 3 | gate and fixtures match results/t929 |
| 2 | `PY scripts/t929_score.py ARGS --verify` | 0 | 4 | all score tables match; refuted |
| 3 | `PY scripts/t929_gate.py ARGS --mutate=join` | 1 | 1 | `ValueError: external join`, as required |
| 4 | `PY scripts/t1134_run.py gate ARGS` | 0 | 3 | 21 witnesses, 84,556 later lines |
| 5 | `PY scripts/t1134_run.py score ARGS` | 0 | 4 | writes replay/; refuted |
| 6 | `python3.14 -I -B scripts/t1134_compare.py` | 0 | | [compare.out](compare.out) |
| 7 | `python3.14 -I -B scripts/t1134_graph.py` | 0 | | [t1134.svg](t1134.svg) |

No script of T929 was patched. `t1134_run.py` imports them and only moves the output folder. No
seed is used and no solver is called.

## Data

`~/Source/voynich-log/dl` has no `t641_*` or `t652_*` manuscript sources. `DL` was a session
scratchpad: links to `dl`, plus a copy of those seven folders from an earlier session's
scratchpad under /private/tmp. All 162 T641 and 202 T652 source hashes match. A reboot can
remove both copies. The URLs to refetch them are in results/t641 and results/t652 sources.md.

`voynich-research` was at 816e49d. None of the 95 repo modules the gate imports, nor
results/t641, t652 or t929, changed since 91673f21.

## Every compared number

| witness | later lines | T929 moves | replay moves | T929 share | replay share |
|---|---:|---:|---:|---:|---:|
| F1 | 5,829 | 81 | 81 | 1.389604% | 1.389604% |
| B2 | 1,022 | 28 | 28 | 2.739726% | 2.739726% |
| B3 | 1,669 | 76 | 76 | 4.553625% | 4.553625% |
| V06 | 1,396 | 0 | 0 | 0.000000% | 0.000000% |
| VA | 1,157 | 0 | 0 | 0.000000% | 0.000000% |
| VC | 1,523 | 0 | 0 | 0.000000% | 0.000000% |
| D1 | 1,519 | 0 | 0 | 0.000000% | 0.000000% |
| D2 | 1,341 | 0 | 0 | 0.000000% | 0.000000% |
| D3 | 2,216 | 0 | 0 | 0.000000% | 0.000000% |
| D4 | 1,356 | 0 | 0 | 0.000000% | 0.000000% |
| P1 | 1,711 | 0 | 0 | 0.000000% | 0.000000% |
| H1 | 11,337 | 371 | 371 | 3.272471% | 3.272471% |
| H2 | 1,335 | 124 | 124 | 9.288390% | 9.288390% |
| H3 | 2,776 | 227 | 227 | 8.177233% | 8.177233% |
| H4 | 6,438 | 340 | 340 | 5.281143% | 5.281143% |
| H5 | 5,598 | 300 | 300 | 5.359057% | 5.359057% |
| H7 | 9,513 | 263 | 263 | 2.764638% | 2.764638% |
| H9 | 1,580 | 106 | 106 | 6.708861% | 6.708861% |
| H11 | 5,216 | 333 | 333 | 6.384202% | 6.384202% |
| H12 | 9,494 | 473 | 473 | 4.982094% | 4.982094% |
| H13 | 10,847 | 383 | 383 | 3.530930% | 3.530930% |

Each row below is a sentence or table row rebuilt from the replayed CSVs, then searched for in the
old text. Table pipes are shown as `·`.

| source | item | rebuilt from the replay | in old text |
|---|---|---|---|
| README | breaching witnesses | on more than 5% of later lines in six of T652's 21 admitted manuscripts | yes |
| README | all Herne | All six belong to the Herne collection. | yes |
| README | highest share | H2 has the highest share. | yes |
| README | crossings | No witness crosses the 1,000 retained-line threshold. | yes |
| README | table row H2 | H2 · 1,335 · 124 · 9.29% · 1,327 · 1,320 | yes |
| README | table row H3 | H3 · 2,776 · 227 · 8.18% · 2,759 · 2,741 | yes |
| README | table row H4 | H4 · 6,438 · 340 · 5.28% · 6,427 · 6,417 | yes |
| README | table row H5 | H5 · 5,598 · 300 · 5.36% · 5,583 · 5,578 | yes |
| README | table row H9 | H9 · 1,580 · 106 · 6.71% · 1,577 · 1,575 | yes |
| README | table row H11 | H11 · 5,216 · 333 · 6.38% · 5,195 · 5,189 | yes |
| README | H12 | It has 473 moves among 9,494 later lines, one below the largest passing count of 474. | yes |
| README | panel share | is 3.66%. | yes |
| README | First token to second | First token to second · 2,918 | yes |
| README | Second token to first | Second token to first · 84 | yes |
| README | Loss of a one-token line | Loss of a one-token line · 102 | yes |
| README | Recovery of a one-token line | Recovery of a one-token line · 1 | yes |
| README | total moves | **Total moves** · **3,105** | yes |
| README | reason change only | Same slot, different exclusion reason · 215 | yes |
| README | cause keep to rare | Kept before, excluded as rare with own vocabulary · 2,584 | yes |
| README | cause keep to joined | Kept before, excluded by the join comparison · 436 | yes |
| README | cause joined to keep | Excluded by the join comparison before, now kept · 85 | yes |
| README | explicit splits | Explicit split · 11,517 · 11,517 | yes |
| README | Inferred join | Inferred join · 3,205 · 3,341 | yes |
| README | Rare token excluded | Rare token excluded · 5,962 · 8,761 | yes |
| README | Nonempty later lines | Nonempty later lines · 84,556 · 84,455 | yes |
| README | denominator | The denominator is 84,873 alphabetic physical later lines | yes |
| README | unchanged collections | For each of those three collections, the two passes agreed on every line. | yes |
| README | explicit precedence | Explicit marks take precedence in both passes across the entire panel. | yes |
| README | join mutation | `ValueError: external join` | yes |
| F1018 | finding | more than 5% of later lines move in six of the 21 admitted witnesses, all from the Herne collection (H2 9.29%, H3 8.18%, H11 6.38%, H9 6.71%, H5 5.36%, H4 5.28%) | yes |
| F1018 | moves | 3,105 moves over 84,873 physical later lines (3.66% of the panel): 2,918 first to second token, 84 second to first, 102 one-token losses, 1 recovery | yes |
| F1018 | rare and H12 | 2,584 kept to rare decisions; H12 473 of 9,494, one below the largest passing count; no witness crosses 1,000 retained lines | yes |
| F1018 | gate | native gate reproduces 21 witnesses and 84,556 later lines | yes |
| F736 caveat | T929 note | over 5% of later lines change their first retained token in six Herne witnesses (up to 9.3%) | yes |
| T929 rule | admitted | Freeze T652's 21 admitted IDs | yes |
| T929 rule | selected total | the selected later total 84,556 | yes |

Not rebuilt: the slot labels 1, 2 and 0, the commit 73172d79 (checked above by its `gate.csv`),
and the 4.888 in T929's note on a reader bug fixed during development.

## Deviation

The plan says 7 CSVs. There are 8, and all 8 were compared.
