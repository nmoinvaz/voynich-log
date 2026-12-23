supported

# T1166: replay of T655

Issue #769. Plan: `plan.md`, committed before the run (9221d503). Full replay, no subset.

All ten outputs of T655's scripts are byte-identical to `results/t655/`. Every number in F746, F747 and F748 reproduces, and those three ledger rows equal the rebuilt rows in every text column.

## Commands

    scripts/t1166_replay.sh /private/tmp/claude-501/t1166
    python -I -B scripts/t1166_compare.py . /private/tmp/claude-501/t1166/ledger

The second command wrote `replay/compare.txt` and exited 0. The first wrote `replay/run.log`:

| Step | Exit |
|---|---:|
| `yn_facts.py`, `cores.py`, `margin_premise.py` through `t655_rerun.py` | 0, 0, 0 |
| `t655_build.py` on the 7b24ac2 ledger | 0 |
| `t483_apply.py` dry run, `corrections.csv` and `corrections_beyond.csv` | 0, 0 |
| `t655_build.py` on today's ledger (not decisive) | 1, `F008 controls is not empty` |

The last step stops as the plan expected, because T655's corrections have been applied since.

Python 3.14.7, standard library only (`--with numpy` as in the other replays; no script imports it). One process at `nice -n 10`, under 5 s in all. Research archive at 816e49d8. No old script was changed or copied.

`t1166_replay.sh` supplies what T655 did not record: the three rerun argument lines, and the ledger revision as files (7b24ac2, named in T655's README). It links `dl` and `scripts` into a scratch folder for `yn_facts.py`.

## Disagreements

None in the numbers.

T655 wrote no argument lines for its reruns. The ones inferred here give identical output.

## Not tested

- What each control cell should say, the proposed verdicts, and "no result file contradicts a verdict". These are reading judgments.
- F749-F756. They quote stored output of older scripts that T655 did not run; only the rows themselves are reproduced.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| F746 closers ZL3b-n A | 91.8% | 91.8% | yes |
| F746 closers ZL3b-n B | 95.5% | 95.5% | yes |
| F746 closers IT2a-n A | 92.2% | 92.2% | yes |
| F746 closers IT2a-n B | 95.8% | 95.8% | yes |
| F746 after i, A | n 48%, i 44%, r 5%, m 1% | n 48%, i 44%, r 5%, m 1% | yes |
| F746 after i, A, sum of the four | 98 | 98 | yes |
| F746 after i, B | n 54%, i 38%, r 6%, l 1% | n 54%, i 38%, r 6%, l 1% | yes |
| F746 after i, B, sum of the four | 99 | 99 | yes |
| F746 uncertain space after o | 375/1080 | 375/1080 | yes |
| F746 uncertain space after o, share | 34.7% | 34.7% | yes |
| F746 uncertain space after closer | 1869/28540 | 1869/28540 | yes |
| F746 uncertain space after closer, share | 6.5% | 6.5% | yes |
| F746 uncertain space after other | 179/859 | 179/859 | yes |
| F747 tokens A | 11194 | 11194 | yes |
| F747 word types A | 3198 | 3198 | yes |
| F747 core types A | 1391 | 1391 | yes |
| F747 core types, 3+ glyph words, A | 1390 | 1390 | yes |
| F747 top 25 cores cover A | 0.58 | 0.58 | yes |
| F747 tokens B | 22996 | 22996 | yes |
| F747 word types B | 4757 | 4757 | yes |
| F747 core types B | 2220 | 2220 | yes |
| F747 core types, 3+ glyph words, B | 2219 | 2219 | yes |
| F747 top 25 cores cover B | 0.51 | 0.51 | yes |
| F748 lines A | 1321 | 1321 | yes |
| F748 H A | 3.035 | 3.035 | yes |
| F748 H(next given prev) A | 2.764 | 2.764 | yes |
| F748 symbols at 1% or more A | 9 | 9 | yes |
| F748 lines B | 1928 | 1928 | yes |
| F748 H B | 3.114 | 3.114 | yes |
| F748 H(next given prev) B | 2.956 | 2.956 | yes |
| F748 symbols at 1% or more B | 10 | 10 | yes |
| F748 Pliny H | 3.969 | 3.969 | yes |
| F748 Pliny H(next given prev) | 3.497 | 3.497 | yes |
| F748 Pliny letters | 22 | 22 | yes |
| F746 ledger verdict equals the rebuilt row | same | same | yes |
| F746 ledger finding equals the rebuilt row | same | same | yes |
| F746 ledger key_numbers equals the rebuilt row | same | same | yes |
| F746 ledger controls equals the rebuilt row | same | same | yes |
| F746 ledger caveats equals the rebuilt row | same | same | yes |
| F746 ledger result_file equals the rebuilt row | same | same | yes |
| F747 ledger verdict equals the rebuilt row | same | same | yes |
| F747 ledger finding equals the rebuilt row | same | same | yes |
| F747 ledger key_numbers equals the rebuilt row | same | same | yes |
| F747 ledger controls equals the rebuilt row | same | same | yes |
| F747 ledger caveats equals the rebuilt row | same | same | yes |
| F747 ledger result_file equals the rebuilt row | same | same | yes |
| F748 ledger verdict equals the rebuilt row | same | same | yes |
| F748 ledger finding equals the rebuilt row | same | same | yes |
| F748 ledger key_numbers equals the rebuilt row | same | same | yes |
| F748 ledger controls equals the rebuilt row | same | same | yes |
| F748 ledger caveats equals the rebuilt row | same | same | yes |
| F748 ledger result_file equals the rebuilt row | same | same | yes |
| empty control cells at 7b24ac2 | 47 | 47 | yes |
| rows in corrections.csv | 53 | 53 | yes |
| rows in corrections_beyond.csv | 2 | 2 | yes |
| rows in new_tasks.csv | 6 | 6 | yes |
| rows in new_findings.csv | 11 | 11 | yes |
| rows in structure_wording.csv | 5 | 5 | yes |
| corrections in column controls | 47 | 47 | yes |
| bytes of rerun/yn_facts.txt | same | same | yes |
| bytes of rerun/cores.txt | same | same | yes |
| bytes of rerun/margin_premise.txt | same | same | yes |
| bytes of corrections.csv | same | same | yes |
| bytes of corrections_beyond.csv | same | same | yes |
| bytes of new_tasks.csv | same | same | yes |
| bytes of new_findings.csv | same | same | yes |
| bytes of structure_wording.csv | same | same | yes |
| bytes of dry_run.txt | same | same | yes |
| bytes of dry_run_beyond.txt | same | same | yes |
