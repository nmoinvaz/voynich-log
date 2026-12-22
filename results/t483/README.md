# T483: record repairs

`corrections.csv` holds 203 cell changes for `tasks.csv` and `findings.csv`. No verdict changes. Its old values match the ledger at a6ccd68.

## Apply

Merge this branch first, since 24 of the new result paths are in it. Then:

```sh
python3 -I -B scripts/t483_apply.py results/t483/corrections.csv .          # check only
python3 -I -B scripts/t483_apply.py results/t483/corrections.csv . --write  # all cells or none
```

If a listed cell has changed since, the script names it and writes nothing. Rebuild the list with `python3 -I -B scripts/t483_corrections.py . results/t483/corrections.csv`, which also picks up tasks finished since. The script passes its 10 tests on temporary copies (`apply_test.md`).

`new_findings.csv` proposes three control-failed findings under T002. They need new IDs, so they go in through `log.py finding add`.

## Defects from the issue and the review

| Defect | Outcome | Cells |
|---|---|---:|
| F001-F041 have no result file | Corrected. 17 had one in `scripts/`, 12 come from scripts rerun or recomputed now, 12 are recovered output | 41 |
| F001 does not point to F544 | Corrected | 1 |
| T002 names no script; F002 has no numbers | Corrected from `scripts/PROTOCOL.md` and the saved JSON files | 4 |
| Control failures of the mod idea not logged | Added to F002's caveats and proposed as new findings: stage 1, word sum, and Hebrew in alphabetical order, which the issue did not list | 0 |
| T013, T023, T041 name no script | Corrected. The code was inline and never saved, so the cell says so and names the script that recomputes the numbers | 3 |
| T265, T352 name no script | Corrected: `t265_dials.py` and `t347_design_sweep.py` | 2 |
| T013, F013, F023, F041 show no rule or control | The record has none, so the cells say none was recorded | 4 |
| F319-F321 lack a correction note | Corrected with F324, F325, F339, F685, F710 | 3 |
| T381, T399, T400 use a segmenter that cannot read verbose ciphers | Corrected on F393, F424, F425. Not rerun | 3 |
| "Latin Bible" means the first 60,000 words | Corrected on 17 findings. See below | 17 |
| F131 points to F133 | Already fixed | |
| F454 on the Sworn Book | Already fixed (F688) | |
| STRUCTURE.md date and the 108-language line | Already fixed | |
| Previous-word tables, word sum never retried | Since done: T474 (F574), T479 (F701) | |
| `t156_161.js` depends on the hash seed | Measured. Diff below, script not edited | |
| F117, F221 point into `dl/` | By design, `dl/` is not committed | |
| F132, F142 point into `audio/` | The files exist on this Mac, but `audio/` is ignored by git | |
| Early ideas with no task (hex, base 60, folds, coordinates, marks as arithmetic, word as number) | Not corrected. They need new rows. Results are in `early/2026-12-18-scratchpad/` and `scripts/*_result.md` | |

## Found beyond the audit

| Defect | Outcome | Cells |
|---|---|---:|
| Script is the literal `scripts/tNNN*.py`, or empty, on done tasks | Corrected: 93 placeholders, 11 empty. Each task's own file was found on main and names the task | 104 |
| T499, T563 name a missing or wrong script | Corrected | 2 |
| F683, F693 name result files that do not exist | Corrected to `controls.md`, which shows their numbers | 2 |
| F562, F585, F594, F610 name the plan, which has no results | Corrected to the logs that show them | 4 |
| 11 done tasks have no completion date | Corrected from the first commit that shows them done | 11 |
| F362, F455 lack a note from a later finding | Corrected | 2 |
| 50 findings still have an empty control cell | Not corrected, listed below | |
| 11 done tasks from the first day have no rule: T014, T015, T018, T019, T022, T025, T026, T027, T030, T031, T034 | Not corrected. The record shows none. Eight are renderings | |

The placeholder comes from how tasks are filed. Running and queued tasks carry it too, so it will return unless the filing step fills it in.

| Verdict | Empty control cell |
|---|---|
| refuted | F008 F009 F011 F012 F099 F111 F114 F119 F124 F127 F129 F130 F133 F134 F135 |
| supported | F090 F113 F128 F131 F136 F137 F242 |
| undecided | F109 F110 F118 F120 F125 F138 F140 |
| control-failed | F010 F038 F122 F123 F226 |
| exploratory | F019 F026 F061 F084 F141 |
| made or blocked | F014 F018 F022 F025 F030 F031 F034 F117 F132 F142 F221 |

An empty cell does not prove that no control was run. F009's result file shows one, for example.

## Is the audit's list complete?

No. The plan (`plan.md`) fixed the sample before it was drawn: 15 findings the audit does not name, seed 483.

| Sampled finding | Defect |
|---|---|
| F127 | no control recorded |
| F610 | result file is the plan, and does not show p .739 |
| F659 | script is the placeholder |
| F049 F086 F126 F167 F277 F284 F323 F368 F376 F414 F593 F691 | none found |

That is 3 of 15, or 20% (95% interval 4% to 48%). A mechanical count over the 653 findings the audit does not name, up to F720, gives 21%:

| Defect | Findings | Share |
|---|---:|---:|
| script missing or a placeholder | 107 | 16.4% |
| no control recorded | 29 | 4.4% |
| result file missing, or only the plan | 6 | 0.9% |
| any of these | 140 | 21.4% |

## The 60,000-word limit

`scripts/slot_types.py:43` stops reading at 60,000 words, and `vx.bible` wraps it. Where that falls depends on the language:

| Bible | Words in full | First 60,000 words end at |
|---|---:|---|
| Latin | 534,301 | Numbers 2:18 |
| Finnish | 543,629 | Leviticus 22:16 |
| German | 699,678 | Exodus 40:4 |
| Italian | 679,735 | Exodus 39:10 |
| Vietnamese | 904,628 | Exodus 22:6 |

So "Genesis to early Exodus" in the issue is too short for Latin. The cipher models from T461 on use less, the first 56,000 letters (Latin Genesis 1 to about 24:53).

`bible_cap.csv` lists all 237 findings whose task can reach this loader, with the calls that lead there. 17 got a note. Another 11 name a Bible and need none, because they state their sample or read the whole text. The remaining 209 say "Latin" or name no text, so nothing in them is wrong. They are listed, not changed. The scripts of the other findings do not reach this loader. Not covered: `repeat_screen.py` has its own limit of 240,000 words.

T448's B layout did start at the same word as A. Its offset needs more than 200,000 words (`t448_abbreviated_latin.py:125`).

## Hash seed

`js` adds its terms in set order, so the last bits of a distance change between runs. `drift` ranks the distances, and many tie. Over 10 seeds rho moves by at most .0004 and no text crosses the .1 bar (`hash_seed.md`). The nearest is Timm in A's layout, at .088.

Proposed fix, not applied:

```diff
--- a/scripts/t156_161.py
+++ b/scripts/t156_161.py
@@ def js(a, b):
-    for k in set(a) | set(b):
+    for k in sorted(set(a) | set(b)):
```

With it, rho is the same under both seeds tried and stays inside the range of the 10 seeds. Two limits remain:

- `ranks` in `t177_183.py` gives tied distances different ranks, by position. Averaging them would be more correct, but would shift logged numbers. Exact sums (`math.fsum`), which make the ties exact, already move rho by up to .0011.
- `t130_133.py`, `t392_cv_language.py`, `t405_last_lines.py`, `t441c_invented_roots.py` and `t452_mix.py` have their own copies of the same loop. Their effect was not measured.

## Corrections to check first

1. **T013, T023, T041.** The original inline code is not in the repo. `t483_early_inline.py` is new code that gives the same numbers.
2. **F014, F015, F018, F022, F025-F027, F029-F031, F034, F038.** Their only record is output from the first session's log, kept outside the repo. The scripts were not rerun.
3. **F019.** `glyph_dist.json` holds the counts by glyph. Its total matches 152,256, but the word count is not in it.
4. **F540, F542, F543, F550, F554, F555.** They say "Latin" rather than "Latin Bible". The issue names most of them, so they got the note.
5. **F319-F321.** The note says the line-start link is a habit, not an acrostic. That rests on F324, F325, F339 and STRUCTURE item 5. T319 (F322) alone could not decide it.
6. **Completion dates.** They are commit dates, so the work may have ended earlier.

## Files

| File | What it is | Printed by |
|---|---|---|
| `corrections.csv` | the changes, with evidence | `scripts/t483_corrections.py` |
| `new_findings.csv` | three proposed findings under T002 | written by hand |
| `bible_cap.csv` | findings whose task can reach the limited loader | `scripts/t483_bible_cap.py` |
| `apply_test.md` | tests of the apply script | `scripts/t483_apply_test.py` |
| `hash_seed.md` | drift under 10 hash seeds, and two fixes | `scripts/t483_hash_seed.py` |
| `plan.md` | what counts as a defect | |
| `rerun/sukhotin.md` | F016 | `scripts/sukhotin.py` |
| `rerun/frame_strip.md` | F020 | `scripts/frame_strip.py` |
| `rerun/neume_test.md` | F021 | `scripts/neume_test.py` |
| `rerun/chord_order.md` | F024 | `scripts/chord_order.py` |
| `rerun/two_hymns.md` | F035 | `scripts/two_hymns.py` |
| `rerun/survivor.md` | F036 | `scripts/survivor.py` |
| `rerun/cycles.md` | F037 | `scripts/cycles.py` |
| `rerun/water_test.md` | F039 | `scripts/water_test.py --placebo` |
| `rerun/t013.md` | F013 | `scripts/t483_early_inline.py` |
| `rerun/t023.md` | F023 | `scripts/t483_early_inline.py` |
| `rerun/t041.md` | F041 | `scripts/t483_early_inline.py` |
| `rerun/t002_stage1.md` | F002, rank of the true parsing, from `stage1.json` | `scripts/t483_early_inline.py` |
| `rerun/t002_rounds.md` | F002, bits per letter, from the saved JSON files | `scripts/t483_early_inline.py` |
| `recovered/f002_wordsum.txt` | F002, word sum on known Greek | `scripts/wordsum.py` |
| `recovered/f014.txt` | F014 | `scripts/classical.py`, `scripts/variants.py` |
| `recovered/f015.txt` | F015; the table came from an inline check | `scripts/guido_songs.py` |
| `recovered/f018.txt` | F018 | `scripts/roles.py` |
| `recovered/f022.txt` | F022 | `scripts/group_songs.py` |
| `recovered/f025_f026.txt` | F025 above the `----`, F026 below | `scripts/tab_chords.py`, `scripts/b_control.py` |
| `recovered/f027.txt` | F027 | `scripts/music_feel.py` |
| `recovered/f029.txt` | F029, control then test | `scripts/chant_key.py` |
| `recovered/f030.txt` | F030 | `scripts/sing_key.py` |
| `recovered/f031.txt` | F031 | `scripts/sing_b.py` |
| `recovered/f034.txt` | F034 | `scripts/match_duet.py` |
| `recovered/f038.txt` | F038 | `scripts/soggetto.py` |

`rerun/` was made on 2026-12-22. The eight scripts give the same numbers as on 2026-12-18, so their old output is not kept.

`recovered/` holds only what the scripts printed on 2026-12-18. Timing lines and folder paths are removed. It holds no messages and no commands.
