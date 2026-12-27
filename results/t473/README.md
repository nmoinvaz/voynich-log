# T473: variant and shared signs in the key (#89)

**Verdict: mixed.** Merging the free-variant glyph pairs (Part 1) gives no candidate: the four configurations with 8 or more solvable controls are refuted, and `lr` is undecided (6 solvable). The shared-sign mode (Part 2) is control-failed, so its Voynich phase was not run. Scope: only ciphers whose word splits the mdl segmenter finds (F666, F1881).

Plan: `plan.md` (hash in `plan.sha256`), with `plan_amendment.md` for one no-bar diagnostic added after the smoke run. The coordinator ruled that the plan's chosen reading of the second control (ii) clause stands and that the literal overall figure is reported beside it.

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| Part 1 control (i), 4 glyphs split then merged back, median of 3 seeds | >= .60 | .917 (.914-.918) | pass |
| Part 1 control (i), 1 glyph split then merged back | >= .60 | .905 (.901-.918) | pass |
| Part 2 control (ii), (a) shared text, two-value mode, overall | >= .60 | .142 (.128-.146) | **fail** |
| (ii), (a) shared-unit tokens | >= .60 | .246 | **fail** |
| (ii), (b) shared text, standard solve, overall | < .60 (literal) | .162 (.141-.860) | holds, by luck (below) |
| (ii), (b) shared-unit tokens | < .60 | .249 | holds |
| (ii), (a) shared-unit tokens minus (b) | >= .15 | -.003 | **fail** |
| Solvable controls, all four merged | >= 8 of 16 | 13 | enough |
| Solvable controls, k/t | >= 8 of 16 | 9 | enough |
| Solvable controls, l/r | >= 8 of 16 | 6 | **undecided** |
| Solvable controls, ch/sh | >= 8 of 16 | 9 | enough |
| Solvable controls, a/o | >= 8 of 16 | 9 | enough |
| Best non-Arabic share, all four, layout A / B | >= .5 with a .2 lead | .035 Spanish / .084 Turkish | refuted |
| Best share, k/t, A / B | >= .5 with a .2 lead | .047 Hungarian / .092 Hungarian | refuted |
| Best share, l/r, A / B | >= .5 with a .2 lead | .042 Turkish / .066 Turkish | undecided |
| Best share, ch/sh, A / B | >= .5 with a .2 lead | .059 French / .082 Hungarian | refuted |
| Best share, a/o, A / B | >= .5 with a .2 lead | .091 Polish / .075 Hungarian | refuted |
| Timm false-alarm check | runs only for a candidate | not run, no candidate | n/a |
| Rerun, PYTHONHASHSEED=0, 32 rows | byte-identical | 32 of 32 | pass |
| Rerun, PYTHONHASHSEED=1 to 4, 7 rows each | byte-identical | 7 of 7 at each | pass |

T538's unmerged best was .099 (layout B, Polish). No merged configuration beats it: the best merged shares are .092 (k/t, B) and .091 (a/o, A).

![Best share per merge configuration](t473.svg)

## Part 1: merges

Naibbe control, median accuracy of 3 seeds (T538 read it at .903 to .909 unmerged):

| Arm | Median | Range |
|---|---:|---|
| 4 most frequent glyphs split at random, merged back (control) | .917 | .914-.918 |
| 1 most frequent glyph split, merged back (control) | .905 | .901-.918 |
| 4 glyphs split, left split (diagnostic) | .091 | .072-.097 |
| The real four pairs merged into unsplit Naibbe (diagnostic) | .090 | .081-.115 |
| The k/t merge into unsplit Naibbe (diagnostic) | .159 | .157-.195 |

The merge-back control returns the original glyph text, so it checks the merge path and the segmenter, not the Voynich pairs. The diagnostics show the cost of a wrong merge: merging glyphs that are not variants takes a readable cipher from about .9 to .09-.16. A wrong merge on the Voynich would therefore look like these refuted rows. A right merge would be expected to raise the shares toward the .5 bar, and none moved off the T538 level.

The Voynich rows are in `control1.jsonl` and `voynich1.jsonl` (field `cfg`).

## Part 2: shared signs

Naibbe with 4 pairs of plaintext letters sharing one unit (pairs: P k = i with P ch = e; U ol = a with U qokain = u; U qokeey = s with U qokaiin = t; U qokeedy = r with U daiin = n), 3 seeds:

| Arm | Overall | Shared-unit tokens | Standard solve overall, per seed |
|---|---:|---:|---|
| (a) shared text, two-value mode, blind units | .142 | .246 | .162, .860, .141 |
| (c) unshared text, two-value mode | .911 | n/a | .896, .913, .913 |
| Diagnostic: shared text, true units and second letters given | .126 | .218 | not run |

The standard solve on the shared text read at .86 on one seed and .14 to .16 on the other two. The two-value mode read .128 on that same seed as the standard solve's .86, so at the same move budget it did not keep the solution the plain solve found. Both readings of the bar agree on the outcome: the literal clause (a overall >= .60) fails at .142, and the shared-token clauses fail as well. The literal "below .6 without it" clause holds only because the plain solver found the basin on 1 of 3 seeds; the plan expected about .86 there.

The oracle arm also fails, so the failure is in the search with a second value per unit, not only in the blind choice of units. No Voynich phase was run for Part 2.

## Plan notes

- The plan reading of the second control clause (shared-unit tokens) was kept. On the literal reading the control fails as well, so both readings give control-failed.
- The shared-oracle arm was added after the smoke run and is a diagnostic with no bar (`plan_amendment.md`).
- The plan asked for the hash-seed spread on the same subset as the rerun. That would take about 13 hours, so K=0 ran the full subset (gates and the first 4 jobs of each `all4` phase, 32 rows) and K=1 to 4 ran 7 rows (two gate1, two gate2, two `all4` control, one `all4` voynich).
- `lr` has 6 solvable controls, below the plan's 8, so it abstains. The other four run on 9 to 13.
- The one-pass solver check that `solver_t473` matches `solver` byte for byte on single-valued input ran in scratch (score, key and shift equal on a Naibbe job) and is not committed. The two-value mode's score was checked by recomputing it from the returned letters (equal to 10 digits).
- The solver commit for `solver/` is `73d38a1cb`. `0edb968c1` named in T538's notes is not an ancestor here, but the code it added is present.

## Commands and exit codes

| Command | Exit |
|---|---:|
| `cd solver_t473 && cargo build --release` | 0 |
| `scripts/t473_smoke.sh` (full-budget job of each kind; output `smoke.log`) | 0 |
| `scripts/t473_phases.sh 4 gate1 gate2 report` | 0, 0, 0 |
| `scripts/t473_phases.sh 4 control1:C voynich1:C timm1:C` for C in all4, kt, lr, chsh, ao, then `report` | 0 for all 16 |
| `scripts/t473_rerun.sh 4 <scratch>` (hash seeds 0 to 4) | 0, 0, 0, 0, 0 |
| `python3.14 -B scripts/t473_graph.py results/t473` | 0 |

Workers: 4 at `nice -n 10`, one phase at a time. Settings: mdl segmenter, order 5, 128 restarts of 1,000,000 moves, noise 1e-3, units seen 5+ times.

## Raw folder

`results/t473/`: `gate1.jsonl`, `gate2.jsonl` (commit 07c83497e), `control1.jsonl`, `voynich1.jsonl` (commit e38ee18b7), `t473_rows.md`, `rerun.md`, `smoke.log`, run logs.

## Recommended tasks

- Start the two-value solve from the standard solve's key and let only the bits and second letters move, to test whether the mode can keep a solution the plain solve finds.
- Rerun Naibbe control (ii) at more seeds, since the plain solve found the shared text on 1 of 3.
- Test a merge on a cipher that has true variant glyphs, to see whether the share rises when a merge is right.
