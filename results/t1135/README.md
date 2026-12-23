# T1135: replay of T387

**Verdict: supported.** T387's script, run unchanged, writes `t387.md` and `run.log` byte-identical to
T387's. All 22 decisive numbers in F394 reproduce. The whole task was replayed, with no subset.

![Bump z per text, T387 against the replay](t1135.svg)

## F394, quantity by quantity

| Quantity | F394 | Replay | Same | Decisive |
|---|---:|---:|---|---|
| Regimen bump z, L2 | 3.9 | 3.9 | yes | yes |
| Regimen bump z, L3 | 7.0 | 7.0 | yes | yes |
| Bible Latin bump z, L2 | 0.7 | 0.7 | yes | yes |
| Bible Latin bump z, L3 | -0.2 | -0.2 | yes | yes |
| Pliny bump z, L2 | 2.4 | 2.4 | yes | yes |
| Pliny bump z, L3 | 4.9 | 4.9 | yes | yes |
| Macer bump z, L2 | 0.7 | 0.7 | yes | yes |
| Macer bump z, L3 | 2.4 | 2.4 | yes | yes |
| Voynich ZL bump z, L2 | 0.7 | 0.7 | yes | yes |
| Voynich ZL bump z, L3 | 1.5 | 1.5 | yes | yes |
| IT2a bump z, L2 | 2.9 | 2.9 | yes | yes |
| IT2a bump z, L3 | 4.7 | 4.7 | yes | yes |
| Regimen bump lag, L2 | 4 | 4 | yes | yes |
| Regimen bump lag, L3 | 4 | 4 | yes | yes |
| Pliny bump lag, L2 | 6 | 6 | yes | yes |
| Pliny bump lag, L3 | 6 | 6 | yes | yes |
| Voynich ZL bump lag, L2 | 9 | 9 | yes | yes |
| Voynich ZL bump lag, L3 | 10 | 10 | yes | yes |
| IT2a bump lag, L2 | 10 | 10 | yes | yes |
| IT2a bump lag, L3 | 10 | 10 | yes | yes |
| usable L | none | none | yes | yes |
| verdict | control-failed | control-failed | yes | yes |
| Regimen lines | 397 | 397 | yes | no |
| Regimen words | 2,453 | 2,453 | yes | no |
| Voynich words (34k) | 34k | 34k | yes | no |
| line-end ratio ZL, L3 | 1.74 | 1.74 | yes | no |
| line-end ratio IT2a, L3 | 1.64 | 1.64 | yes | no |
| line-end ratio Macer (F394 names no L; L2) | 1.50 | 1.50 | yes | no |
| Voynich r(k) range, lags 1-12, both L | 1.00-1.12 | 0.98-1.12 | no | no |
| Regimen numbered chapters (SOURCE.md) | 103 | 103 | yes | no |

F394 also cites T109's 0.96-1.14x. No T387 script computes it, so it was not compared.

## One inexact phrase in F394

F394 says Voynich r(k) is "flat (1.00-1.12)". T387's own table gives 0.98 to 1.12 over lags 1-12
(ZL, L 3, lag 8 is 0.98; `results/t387/t387.md`, "r(k) by lag"). The replay gives the same table, so
this is a wording slip in the finding, not a replay difference. It does not bear on the verdict.

Separately, F394 says "Macer also reads 1.50x" after quoting Voynich ratios at 3 units. 1.50 is Macer
at 2 units; at 3 units it is 1.51.

## Every number in T387's result file

`compare.csv` lists all 276 table cells, T387 against the replay: 0 differ. Each cell below is therefore
both T387's value and the replay's.

| Text | Words | L | r(1) | r(2) | r(3) | Bump lag | Bump | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Regimen (rhymed, positive) | 2,453 | 2 | 0.95 | 1.05 | 1.67 | 4 | +0.471 | 3.9 |
| Regimen (rhymed, positive) | 2,453 | 3 | 0.76 | 1.09 | 1.98 | 4 | +1.170 | 7.0 |
| Bible Latin (prose, negative) | 34,190 | 2 | 0.91 | 1.04 | 0.99 | 8 | +0.071 | 0.7 |
| Bible Latin (prose, negative) | 34,190 | 3 | 0.29 | 0.98 | 0.92 | 5 | +0.076 | -0.2 |
| Pliny (prose, negative) | 34,190 | 2 | 0.81 | 1.51 | 1.22 | 6 | +0.094 | 2.4 |
| Pliny (prose, negative) | 34,190 | 3 | 0.44 | 1.60 | 1.28 | 6 | +0.228 | 4.9 |
| Macer (unrhymed verse, reported) | 13,595 | 2 | 0.84 | 1.03 | 1.33 | 4 | +0.109 | 0.7 |
| Macer (unrhymed verse, reported) | 13,595 | 3 | 0.53 | 0.66 | 1.15 | 6 | +0.304 | 2.4 |
| Voynich ZL | 34,190 | 2 | 1.10 | 1.09 | 1.06 | 9 | +0.033 | 0.7 |
| Voynich ZL | 34,190 | 3 | 1.10 | 1.12 | 1.08 | 10 | +0.058 | 1.5 |
| Voynich IT2a | 33,878 | 2 | 1.09 | 1.09 | 1.05 | 10 | +0.052 | 2.9 |
| Voynich IT2a | 33,878 | 3 | 1.09 | 1.10 | 1.08 | 10 | +0.106 | 4.7 |

| Text | L | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Regimen (rhymed, positive) | 2 | 0.95 | 1.05 | 1.67 | 1.64 | 1.17 | 1.28 | 1.12 | 0.96 | 1.08 | 0.97 | 0.93 | 1.05 | 1.02 | 0.85 |
| Regimen (rhymed, positive) | 3 | 0.76 | 1.09 | 1.98 | 2.43 | 1.30 | 1.43 | 1.03 | 1.28 | 1.17 | 0.99 | 0.72 | 0.94 | 1.24 | 0.69 |
| Bible Latin (prose, negative) | 2 | 0.91 | 1.04 | 0.99 | 1.05 | 1.07 | 1.05 | 1.02 | 1.10 | 1.00 | 1.01 | 1.10 | 1.03 | 1.06 | 1.00 |
| Bible Latin (prose, negative) | 3 | 0.29 | 0.98 | 0.92 | 1.08 | 1.05 | 1.11 | 1.03 | 1.10 | 1.04 | 1.07 | 1.14 | 1.10 | 1.12 | 1.01 |
| Pliny (prose, negative) | 2 | 0.81 | 1.51 | 1.22 | 1.26 | 1.15 | 1.27 | 1.19 | 1.08 | 1.07 | 1.09 | 1.04 | 1.10 | 0.99 | 1.11 |
| Pliny (prose, negative) | 3 | 0.44 | 1.60 | 1.28 | 1.37 | 1.19 | 1.46 | 1.33 | 1.09 | 1.07 | 1.14 | 1.12 | 1.16 | 0.96 | 1.16 |
| Macer (unrhymed verse, reported) | 2 | 0.84 | 1.03 | 1.33 | 1.21 | 1.05 | 1.18 | 1.03 | 0.96 | 0.93 | 0.98 | 1.03 | 1.04 | 1.06 | 1.00 |
| Macer (unrhymed verse, reported) | 3 | 0.53 | 0.66 | 1.15 | 1.01 | 1.11 | 1.35 | 1.12 | 1.08 | 0.99 | 0.92 | 1.10 | 1.08 | 1.21 | 0.96 |
| Voynich ZL | 2 | 1.10 | 1.09 | 1.06 | 1.04 | 1.00 | 1.03 | 1.00 | 1.01 | 1.05 | 1.05 | 1.04 | 1.03 | 0.98 | 0.98 |
| Voynich ZL | 3 | 1.10 | 1.12 | 1.08 | 1.08 | 1.01 | 1.06 | 0.99 | 0.98 | 1.06 | 1.08 | 1.07 | 1.06 | 1.03 | 0.99 |
| Voynich IT2a | 2 | 1.09 | 1.09 | 1.05 | 1.02 | 1.03 | 1.01 | 1.00 | 1.01 | 1.05 | 1.06 | 1.05 | 1.00 | 1.01 | 0.98 |
| Voynich IT2a | 3 | 1.09 | 1.10 | 1.08 | 1.06 | 1.04 | 1.04 | 0.99 | 1.00 | 1.07 | 1.11 | 1.06 | 1.02 | 1.06 | 1.00 |

| Text | Lines | L | Observed / shuffled | z |
|---|---:|---:|---:|---:|
| Regimen, its own verse lines | 397 | 2 | 2.57 | 7.4 |
| Regimen, its own verse lines | 397 | 3 | 6.93 | 14.2 |
| Macer, its own verse lines | 2,269 | 2 | 1.50 | 5.5 |
| Macer, its own verse lines | 2,269 | 3 | 1.51 | 3.1 |
| Voynich ZL | 4,023 | 2 | 1.24 | 4.7 |
| Voynich ZL | 4,023 | 3 | 1.74 | 7.7 |
| Voynich IT2a | 4,023 | 2 | 1.22 | 4.3 |
| Voynich IT2a | 4,023 | 3 | 1.64 | 6.1 |

## Commands

Run from the worktree root on the Mac mini (Apple M5 Pro, macOS 27.2.1), Python 3.14, `-I -B`.

| Command | Exit | Notes |
|---|---:|---|
| `curl` of the 104 Regimen pages into a new folder | 0 | byte-identical to an earlier session's copy |
| `t1135_time.py ~/Source/voynich-research DL/bible - dl/t1135 -` | 0 | one `test()` call, 5.2 s |
| `scripts/t1135_run.sh` | 0 | T387's script exit 0, 46 s |
| `cmp` of `t387.md` and `run.log` | 0 | both identical |
| `t1135_compare.py dl/t1135` | 0 | writes `compare.csv`, `claims.csv`, `compare.log` |
| `t1135_graph.py` | 0 | writes `t1135.svg` |
| `shasum -a 256 -c inputs.sha256` in `dl/t1135` | 0 | all OK |

`DL` is `~/Source/voynich-log/dl`. A first try of `t1135_time.py` exited 1 before any measure: T387's
imports read `sys.argv` when loaded, and the wrapper had not passed T387's argument list.

The exact replay command is in `plan.md` and `scripts/t1135_run.sh`.

## Inputs and scope

- T387's script and its imports have no commits since b0af3c30. No patched copy was needed.
- `voynich-research` at 816e49d.
- `dl/regimen` is no longer in the main `dl`. The pages were fetched again from the address in
  `results/t387/SOURCE.md`. They give 397 verse lines and 103 numbered chapters, plus an unnumbered opening page.
- No solver is called. No decoding of the manuscript.
- No replayed file is over 100 kB and no text is generated, so there is no `replay/texts.sha256`.
