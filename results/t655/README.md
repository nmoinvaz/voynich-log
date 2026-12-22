# T655: record gaps left open by T483 and T648

Issue #264. Plan: `plan.md`, committed before the work. Reading only, plus three reruns of scratch scripts that need only the standard library and take 2-9 s each.

**Answer.** The record was incomplete in all four places the issue named, and each gap can now be filled from a stored file:

- **Empty control cells.** All 47 are filled. Ten name a control or comparison that was run. The other 37 had none.
- **Unlogged STRUCTURE.md numbers.** No result file held them. Three early scratch scripts made them, and rerunning those scripts gives the same numbers.
- **Early ideas.** Five of the six named ideas have stored output and no task. The sixth, hex, has no stored output.

No result file contradicts a verdict outright. Three verdicts are worth a second look (see below).

## Apply

```sh
python3 -I -B scripts/t483_apply.py results/t655/corrections.csv .          # check only: 53 cells check out
python3 -I -B scripts/t483_apply.py results/t655/corrections.csv . --write
python3 -I -B scripts/t483_apply.py results/t655/corrections_beyond.csv .   # optional, 2 cells
```

The old values were read from the ledger at 7b24ac2 by `scripts/t655_build.py`, which also writes the other CSV files. If a cell changes before you apply, rebuild with `python3 -I -B scripts/t655_build.py . results/t655`. The dry-run output is in `dry_run.txt` and `dry_run_beyond.txt`.

New tasks and findings need IDs, so they go in through `log.py`. In `new_findings.csv`, a `task_id` like `new:coords` names the row with that `key` in `new_tasks.csv`. Each new row also has an `evidence` column, which `log.py` does not take.

## Counts

| Part | Delivered | Rows |
|---|---|---:|
| 1. Empty control cells | `corrections.csv`, column `controls` | 47 |
| 2. Unlogged STRUCTURE.md numbers | 3 findings under T655 in `new_findings.csv`, 5 replacements in `structure_wording.csv` | 8 |
| 3. Rows T648 flagged | `corrections.csv`, caveats and key numbers | 6 cells on 5 findings |
| 4. Early ideas | `new_tasks.csv`; findings under the new tasks, plus one under T002, in `new_findings.csv` | 6 tasks, 8 findings |
| Found beyond the four parts | `corrections_beyond.csv` | 2 |

## Part 1: empty control cells

| Outcome | Findings |
|---|---|
| Control run, passed | F008, F009, F118 |
| Control run, failed | F010, F038, F122, F123 |
| Mixed: block split and Latin verses passed, Dante failed | F133 |
| Comparison run, no pass bar | F026 (shuffled page, Macer), F138 (8-word cuts) |
| Renderings, so none recorded | F014, F018, F022, F025, F030, F031, F034, F132, F142 |
| None recorded | F011, F012, F019, F061, F084, F090, F099, F109, F110, F111, F113, F114, F117, F119, F120, F124, F125, F127, F128, F129, F130, F131, F134, F135, F136, F137, F140, F141 |

A within-page shuffle is a null, not a control, so it does not count here. Where the file shows a comparison text, the cell names it after "none recorded".

## Part 2: STRUCTURE.md numbers with no logged count

The numbers came from three scripts in `early/2026-12-18-scratchpad/` that had no stored output. `scripts/t655_rerun.py` reran each one with an import guard and a 60 s limit:

- The guard stops any import from outside the standard library and this repo's `scripts/`.
- It was tested on a planted outside module, which it blocked.
- The import tree was also checked before each run, with `modulefinder`.

| Number in STRUCTURE.md | Made by | Rerun gives | Where |
|---|---|---|---|
| 92-96% of words end in a closer (now "about 94%", T409) | `yn_facts.py` | ZL 91.8 / 95.5%, IT2a 92.2 / 95.8% | `rerun/yn_facts.txt:8,21,29,37` |
| about 99% of what follows `i` is `i n r m l` | `yn_facts.py` | the rounded shares sum to 98% in A, 99% in B (ZL) | `rerun/yn_facts.txt:2,15` |
| uncertain space after `o` 35%, after a closer 6.5% | `yn_facts.py` | 34.7% (375 / 1,080), 6.5% (1,869 / 28,540) | `rerun/yn_facts.txt:43-45` |
| word cores 1,391 / 2,220 types | `cores.py` | 1,391 / 2,220 | `rerun/cores.txt:4,7` |
| margin column ~3 bits over 9-10 symbols, Latin 3.97 | `margin_premise.py` | A 3.035 over 9, B 3.114 over 10, Pliny 3.969 | `rerun/margin_premise.txt:1-5` |

All five match, so `structure_wording.csv` keeps the numbers and replaces "not logged" with T655. It also adds the 92-96% range beside T409's 94%. Its old texts each occur once in STRUCTURE.md at 7b24ac2.

The three findings are exploratory. They are descriptive counts with no rule, and the margin comparison has no null.

## Part 3: rows T648 flagged

| Finding | Checked against | Outcome |
|---|---|---|
| F396 | `results/t384/memorized.md:6` | The classes are rests (a word minus its first glyph). A caveat now says so |
| F402 | `results/t391/t391.md:30,33,43-46` | B's 3-runs (.136 / .140) lie above the top language (.116), and A's lie inside the range. Caveat corrected |
| F346 | `results/t352_notes.md:10-13` | The file also has order 4 and 5 runs. They fail their own control, word German, at .153 / .168 against .94 at order 3. Key numbers and caveat corrected |
| F656 | `results/t549/t549.md:194` | Already corrected: its caveat cites F659. No change |
| F086 / F196 | `results/t089.md:1-9`, `results/t193_200.md:15-20` | Each now names the other. F086 counts words per line, while F196 counts glyphs against the same paragraph |

## Part 4: early ideas

| Idea | Stored output | Rule fixed before? | Verdict |
|---|---|---|---|
| Coordinates | `scripts/coords_result.md` | yes, `coords.py:1-10` | refuted, controls pass |
| Folds | `scripts/fold_result.md` | yes, `fold.py:12-15` | refuted for words and lines; the page fold is control-failed |
| Base 60 | `early/.../base60_result.md` | yes, `base60.py:2-3` | undecided |
| Marks as arithmetic | `scripts/marks_bound_result.md` | no | exploratory |
| Word as number (bases 6-24, hex among them) | `scripts/word_numbers_result.md` | no | exploratory |
| Hex, glyph pairs as bytes | none; `parity.py` and `glyphs.py` print to the screen only | | no row |
| Running key, autokey, hash (not in the issue's list) | `scripts/fingerprint_result.md` | no | exploratory |
| Rollover, first check (has a task: T002) | `early/.../modroll_result.md` | yes, `modroll.py:1-3` | control-failed, under T002 |

Creation dates are 2026-12-17, the first day. Only `coords.py` and `fold.py` state that date. For the others it is an assumption: their files were first committed on 2026-12-19 (`scripts/`) and 2026-12-21 (`early/`).

## For the coordinator: verdicts worth a second look

None of these is changed here.

1. **F133 (refuted).** Its rule also needs both verse controls below the 95th percentile, and Dante reached the 100th. The Voynich fails the rule on its own terms anyway (A 1.07, B 1.46, both under 1.5x). Under AGENTS.md, a failed control could make this control-failed. The caveat already mentions Dante.
2. **Base 60 (new, undecided).** The rule gives only a necessary condition ("only if"), and the table range also holds the Latin control. Reading the Latin control's position as a failed negative would make this control-failed.
3. **F196 (refuted).** T194's rule names squeeze (>= +5%) and filler (<= -5%). The result (+2.4%, -0.5%) is neither, so "refuted" reads the middle zone as against the squeeze.

## Unsure cells

- **F010.** The control cell reads S1 1.00 as "no clustering". The finding's "Cantus 90% moving words" points to the same failure from the marked share.
- **F118.** The file shows p .010. With 100 shuffles that is 1/101, under the rule's .01, so the cell says pass.
- **F026, F138.** These are comparison texts with no pass bar, so the cells give no pass or fail.
- **F137.** The texts tested are the "controls" in the file's heading. No separate control was run.
- **The T002 rollover finding.** Its rule is the script's own, not T002's. It could instead be a new task.

## Found beyond the four parts

`corrections_beyond.csv` covers the first codebook run, `scripts/codebook_fit_result.md`. Its control failed (line 7), and then the run crashed. F006 says the control "failed twice", but it cited only the second run. The rows add that file to F006 and `codebook_fit.py` to T006.

## Files

| File | What it is | Made by |
|---|---|---|
| `corrections.csv` | 53 cell changes, parts 1 and 3 | `scripts/t655_build.py` |
| `corrections_beyond.csv` | 2 cell changes, T006 and F006 | `scripts/t655_build.py` |
| `new_tasks.csv` | 6 proposed tasks | `scripts/t655_build.py` |
| `new_findings.csv` | 11 proposed findings: 3 for part 2, 7 for new tasks, 1 under T002 | `scripts/t655_build.py` |
| `structure_wording.csv` | 5 STRUCTURE.md replacements | `scripts/t655_build.py` |
| `dry_run.txt`, `dry_run_beyond.txt` | the apply script's check output | `scripts/t483_apply.py` |
| `rerun/yn_facts.txt` | item 10 counts | `early/2026-12-18-scratchpad/yn_facts.py` via `scripts/t655_rerun.py` |
| `rerun/cores.txt` | word-core types | `early/2026-12-18-scratchpad/cores.py` via `scripts/t655_rerun.py` |
| `rerun/margin_premise.txt` | margin column entropy | `early/2026-12-18-scratchpad/margin_premise.py` via `scripts/t655_rerun.py` |
| `plan.md` | rule and method | |
