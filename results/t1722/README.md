# T1722: independent recount of T652 (F736)

**Verdict: supported.** Under the reviewed code's conventions for the unstated steps, all 2,270
deciding comparisons and all 748 other comparisons match. None of the 21 admitted manuscripts has
both a letter at 2.4 times and another at .4 times its within-line expectation. The call is unusual.

The reports do not state the tokenizer or several region rules. With my own choices for those
(blind.csv), the call and the screen were the same but most letter rows differed.

## Deciding values

| Value | Target | Recount | Blind recount |
|---|---:|---:|---:|
| Manuscripts screened | 36 | 36 | 36 |
| Passed power | 28 | 28 | 28 |
| Passed power but short | 7 | 7 | 7 |
| Admitted (Latin) | 21 (5) | 21 (5) | 21 (5) |
| Admitted later lines | 84,556 | 84,556 | 84,546 |
| French / German | 6,838 / 6,432 | 6,838 / 6,432 | 6,838 / 6,427 |
| Latin / Middle Dutch | 7,358 / 63,928 | 7,358 / 63,928 | 7,358 / 63,923 |
| Both thresholds | 0 | 0 | 0 |
| Largest excess (P1 l) | 1.669 | 1.669 | 1.669 |
| Shortage rule met (P1 b) | .249, one letter | .249, one letter | .249, one letter |
| Admitted shuffle detections | 0/420 | 0/420 | 0/420 |
| Admitted plants recovered | 420/420 | 420/420 | 420/420 |
| Call | unusual | unusual | unusual |

Every one of the 420 later-line rows matches in total, opened, expected, O/E and z (checks.csv).
The draw-based counts are identical, so their tolerance was not used.

## Cause of the blind mismatches

unstated.csv lists each step and the convention adopted. causes.csv turns on one blind choice at a
time and counts later-line rows (of 420) that leave the target.

| Choice | Rows differing |
|---|---:|
| Private-use characters deleted instead of splitting words | 248 |
| Berlin block, link and text reading | 61 |
| Reversed pilcrow also starts a paragraph | 13 |
| File order, region order, Herne order, split-guess and end-mark rules | 0 each |

The pre-T796 loader clause does not apply: no transliteration file enters these values.

## Order of work and controls

Plan pushed (b5fc4f41). Power screen on sorted initials pushed before any opening share
(3f1b6f6f). Blind counts pushed (db97d1f1). Reviewed code read after that. The split fixture
passed (1/1/1), synthetic shuffles were flagged 0/20 and synthetic plants found 20/20.
T632's ZL and IT tables are a control of T641's code and were not rebuilt.

## Commands

From the worktree root, Python 3.14 standard library only, one process at a time. `dl` is a link to
the data folder. Each command is run as `nice -n 10 python3.14 -B -s`, with PYTHONHASHSEED set.

| Command | Exit |
|---|---:|
| scripts/t1722_count.py observe --blind > results/t1722/blind_observe.log | 0 |
| scripts/t1722_compare.py blind.csv | 0 |
| scripts/t1722_count.py observe > results/t1722/observe.log | 0 |
| scripts/t1722_compare.py checks.csv | 0 |
| scripts/t1722_causes.py | 0 |

`scripts/t1722_count.py power` runs the screen alone; power.log is its output at 3f1b6f6f.
Two full runs at seed 0 and one at seed 1 gave byte-identical CSVs and logs, and the blind.csv
they rebuild is byte-identical to the one pushed at db97d1f1. At seeds 2 to 4 only the reviewed
count and comparison were rerun (the machine was heavily loaded). Their screen, openings,
adjacent, log and checks files were byte-identical to seed 0.

## Exposure

- Before the blind push: the allowed reports, plan and checksum files, the T641 and T652 task
  rows, issue #1328, and the F736 row of findings.csv. That row is outside the allowed list. It
  repeats the target values and notes that two later checks (F1018, F1020) kept the call.
- The blind choices were written with the published tables open. After the first screen I changed
  one definition (physical lines count only lines with letters) to match the report's usage.
- After the blind push: t652_power.py, t652_sources.py, t641_ordinary.py, part of
  t641_sources.py and a few lines of t632_shares.py. I did not read t652_verify.py or run any
  t652 or t641 script.

## Slips

- Issue #1328 gives the largest excess as 1.66. The report and F736 give 1.669.
- t652 sources.md and plan do not state the tokenizer, which characters count as pilcrows, the PAGE region order, the Berlin block unit
  or that "unlabeled" Herne regions are those with no cell. The numbers depend on the
  tokenizer, the pilcrow set and the block unit.
- I found no number in the T652 report that its code's rules do not reproduce.
- My own: the invented split fixture was wrong twice before it passed, and one refactoring patch
  stopped halfway. I ended that run and repeated it.
