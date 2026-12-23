# T1567: recount of T1282 (issue #1170)

## Verdict: supported

All 37 deciding rows in `checks.csv` pass. The three gates come out as T1282's: the plant fails in
ZL3b and IT2a (0 of 50 found, 40 needed) and Macer fails (0 of 99 types). So the call follows:
control-failed, and Herbal A is not scored. Herbal A was not scored here either.

## Main values

| Value | T1282 | Recount |
|---|---:|---:|
| Plants with the word at 1/1001, ZL3b (of 50) | 50 | 50 |
| Plants with the word at 1/1001, IT2a (of 50) | 50 | 50 |
| Plants found, ZL3b and IT2a | 0, 0 | 0, 0 |
| Types tested per plant, ZL3b | 46 to 48 | 46 to 48 |
| Types tested per plant, IT2a | 46 to 47 | 45 to 47 |
| Planted word's BH p, both readings | .046 to .048 | .045 to .048 |
| Macer types tested | 99 | 99 |
| Macer types at BH .01 | 0 | 0 |
| Macer smallest BH p | .0247 | .0330 |
| Dioscorides types tested | 42 | 42 |
| Dioscorides types at BH .01 | 0 | 5 |

The differences come from independent random draws. Over 20 further seeds Macer's smallest BH p
ran from .0198 to .0330, and no seed found a Macer type.

## Dioscorides is near its boundary

This control decides nothing, and the call does not change. Its "0 of 42" is one draw's outcome.
Under T1282's word rule the recount's seed finds 5 types, and so do some other seeds: 5 of 20
further seeds find 5 types and 15 find none (`run1/code_convention.txt`). A fifth type at the
smallest p is enough for BH to pass all five. The row passes because the issue's tolerance on a
count of 42 is wide (9.8 types).

Under the plan's own word rule (NFC) the same seed finds 0, as T1282 did. Further seeds find up
to 6 types under that rule (`run1/values.txt`, `dioscorides.rep_found_max`).

F1365's "BH cannot bring a lone type under .01" still holds. It does not mean that the Dioscorides
control could never pass.

## Other differences, information only

Four rows fail, all about which types sit at the smallest p in one draw. The recount has 3 for
Macer (`cum`, `gradus`, `uel`; T1282 also had `si`) and 5 for Dioscorides (T1282's four and μέλιτι).

## Steps the plan and report left open

Found by reading T1282's code after the counts were pushed (944f3dff). Also in `unstated.csv`.

| Step | T1282 | Effect |
|---|---|---|
| Greek word form | not normalized | Dioscorides 0 to 5 types on one seed; judged under T1282's |
| White space in a line | removed | none |
| Chapter search | under `body` | none |
| Macer text column | last field | none |
| Plant pages without words | not candidates | none |
| Nearest-line tie | first line | none |
| "Pages" in the report table | page headers | none |

The parsed pages, the Herbal A units and the Macer units are identical to T1282's (`after.txt`).

## Text slip

`results/t1282/plan.md:11`: `lecture_macer.tsv` has 37 readings (chapters 41 to 77) and a header
line, not "38 lines of first-form readings". Nothing depends on it.

## Exposure

- No t1282 script was read, imported or run before the counts were pushed. I have no memory of
  its code. A memory index line names a T1282 handover; the note was not opened.
- A search for "T1282" in `tasks.csv` and `findings.csv` also printed the T1284 and T1510 rows and
  F1439. No file of either task was read.
- T1282 imports only the standard library and its own `t1282_lib.py`.

## Commands

From the worktree root, Python 3.14 (`-I -B`), standard library only, one process at nice 10:

```
bash scripts/t1567_run.sh     # counts, twice, then cmp
bash scripts/t1567_code.sh    # after the push: T1282's word rule twice, then after.txt and checks.csv
```

| Step | Exit | Source |
|---|---:|---|
| count, run1 and run2 | 0, 0 | `exit_codes.txt` |
| `cmp` of the 4 count files | 0 | `exit_codes.txt` |
| code-convention values, run1 and run2 | 0, 0 | `exit_codes_code.txt` |
| `cmp` of `code_convention.txt` | 0 | `exit_codes_code.txt` |
| `t1567_after.py`, `t1567_checks.py` | 0, 0 | `exit_codes_code.txt` |

`scripts/t1567_step.py` timed one test of each kind before the full run.
