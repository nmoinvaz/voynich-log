# T1595 plan: re-audit of T802's gap-mark census

Written before any flagged producer was read. Issue: nmoinvaz/voynich-log#1198.

## Scope

The 33 findings in `results/t793/flagged.csv` other than F811, F814, F864 and F870. No score is
rerun. `findings.csv` and the producers are not edited.

## What has been read

* `results/t793/flagged.csv`, the head of `results/t793/alignment.csv`, the T797 and T793 reports.
* The T802 task row, finding F904 and the ledger row of each flagged finding.

F904 and several finding rows state T802's classes. The census is therefore **not blind to T802's
answer**. Each class below must rest on cited code lines, not on those texts.

No `t802`, `t797` or `t793` script and nothing under `results/t802/` is open until the census is
committed and pushed.

Earlier work had already read `t156_161`, `zl_lines`, `vx`, `t170_176`, `t162_169`, `t130_133`,
`t184_192`, `t193_200`, `t082`, `t083`, `t201_205`, `t086_087`, `t252_joins`, `scorecard`, `mx`,
`fold`, and the code of T419c, T717/T693/T667, T117-T122, T113-T116, T496, T042, T119, T236, T325,
T830 and T378. The report names any flagged producer among them.

## Finding the producer

1. The task is `task_id` in the finding's ledger row.
2. The script is the one named by the task's row in `tasks.csv`, by the report in `result_file`, or
   by the report's reproduce section.
3. Follow imports and calls until the line that opens a transcription file and the line that sets a
   gap flag.
4. Read the script as it stands at `44fd9dc0`. Where it changed after the finding was logged, say so.

## What counts as an IT2a arm

Only the gap-dependent part of a finding counts: the quantity T793 flags, by the `role` and `sample`
columns. An arm is a code path that computes that quantity from IT2a's text. IT2a runs of other items
do not count. Later tasks that added an IT2a check do not count.

| Census `IT2a_arm` | Meaning |
|---|---|
| yes | every gap-dependent quantity of the finding is computed on IT2a |
| partial | some are and some are not, or some use IT2a's marks and some do not |
| no | none is |

## Whose gap marks

| Class | Test |
|---|---|
| own | the gap flag is set from a mark in the IT2a file the reader opens |
| mixed | some parts of the finding are `own`, others are not |
| zl-positions | IT2a words are cut at loci or indexes taken from ZL |
| none | no IT2a arm on the gap quantity, including a reader that turns the mark into a plain space and drops the flag |

`marks` records the literal marks the reader takes as gaps, such as `<->` or `<~>`.

## First-gap check

Only for `own` and `mixed`.

* Run only the producer's reader on `dl/ivtff/IT2a-n.txt`. Definitions are pulled from the source by
  syntax tree, so no module body, gate or score runs.
* For each line the reader returns, take the number of words left of its first gap.
* Compare with the smallest IT2a `word` offset for that locus in `results/t793/alignment.csv`. Use
  `scope=literal` for a reader that takes `<->` only, and the other scope if it takes more marks.
* Count: equal; differing only by tokens the reader itself drops before the gap; other index
  difference; gap in the reader only; gap in T793 only, on a line the reader returns.
* `agree` if the last three counts are zero. A nonzero count with a traced cause in the reader's own
  rules is still reported as `differ`, with the cause.
* `not applicable` for `zl-positions` and `none`.

Readers shared by several producers are checked once and the row is repeated.

## Outputs

* `census.csv`: finding, task, script, IT2a arm, file and reader, marks, first-gap check, code lines,
  class. Committed and pushed before `results/t802/` is read.
* `checks.csv`: finding, T802 class, this class, match, and `file:line` for every mismatch.
* `README.md`: verdict, unstated steps, commands with exit codes, text slips in T802's files.

Verdict: **supported** if every class matches; **refuted** with each mismatch and its code line;
**undecided** if a producer cannot be read.

## Runtime

`python3.14 -I -B`, standard library, one process at `nice -n 10`. The issue names Python 3.10 on
surface-laptop-4; this run is on macOS with 3.14. Every script is run twice and the outputs compared
byte for byte.
