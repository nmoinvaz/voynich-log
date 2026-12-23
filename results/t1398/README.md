# T1398: recount of T062

**Verdict: refuted.** T062's Voynich values do not follow from its stated "same line"
measure. They come from 8-word blocks that ignore line breaks. The copy-like call still
holds by line.

## Failing case

Voynich A (results/t062.md:3), counted by line under the code's other conventions:

| Value | T062 | By line | Tolerance | Pass |
|---|---:|---:|---:|---|
| A share % | 2.31 | 3.18 | exact | no |
| A shuffled share % | 1.94 | 2.27 | 0.24 | no |
| A ratio | 1.19 | 1.40 | 0.15 | no |
| B share % | 1.49 | 1.87 | exact | no |
| B shuffled share % | 0.91 | 1.23 | 0.14 | no |
| B ratio | 1.64 | 1.53 | 0.17 | yes |

Both ratios are above every language (1.12) and within 25% of Timm (1.40).

## The numbers reproduce as 8-word blocks

The report's table header and F055 say "8-word window". The task row (tasks.csv:63) and
issue #1001 say "same line". The plan fixed "same line" as deciding, before any count.
Read as 8-word blocks, every deciding value passes and the verdict would be supported.

With `{...}` letters deleted, blocks and the code's 10 seeds give all six printed values
exactly:

| Value | T062 | Code's seeds | 2000 own draws | Exact expectation | Committed loader |
|---|---:|---:|---:|---:|---:|
| A share % | 2.31 | 2.31 | | | 2.38 |
| A shuffled share % | 1.94 | 1.94 | 2.00 | 2.00 | 2.05 |
| A ratio | 1.19 | 1.19 | 1.15 | 1.15 | 1.16 |
| B share % | 1.49 | 1.49 | | | 1.51 |
| B shuffled share % | 0.91 | 0.91 | 0.95 | 0.95 | 0.87 |
| B ratio | 1.64 | 1.64 | 1.58 | 1.58 | 1.73 |

The last column is T062's script run as committed (t062_committed.md). It keeps the brace
letters, so it no longer prints the report's Voynich rows. It does print the five language
rows and Timm's row unchanged.

A's block ratio is 1.155 against the 1.12 bar. A 10-shuffle run has a standard error of
about 0.03 there, so A's "above every language" call is close. By line it is not.

## Blind pass

The plan's own choices (all loci, all words, braces kept, by line) gave A 1.45 and B 1.53.
None of the window variants in blind.csv reproduced the printed shares.

## Unstated steps

Each step undone alone, from the code's conventions with braces deleted. Ratios use the
exact expectation. Full list in unstated.csv.

| Step | Code | Block A | Block B | Line A | Line B |
|---|---|---:|---:|---:|---:|
| none undone | | 1.153 | 1.581 | 1.404 | 1.530 |
| loci | paragraph only | 1.286 | 1.603 | 1.469 | 1.556 |
| pages | fRos left out | 1.153 | 1.578 | 1.404 | 1.529 |
| words | a-z only | 1.170 | 1.512 | 1.404 | 1.530 |
| braces | deleted when logged | 1.168 | 1.586 | 1.386 | 1.529 |
| denominator | all mid-frequency tokens | 1.153 | 1.581 | 1.404 | 1.530 |

- The denominator changes the shares, not the ratios. Over repeat occurrences the block
  shares are 2.46% and 1.59%.
- Seeds are `Random(0..9)`, 10 shuffles, as F055 states. They put both block ratios about
  one standard error above the exact expectation.
- `,` and `.` splitting, `[x:y]`, `<->`, per-language frequencies and the 5 to 99 range
  match the plan.

## Text slips in T062's files

1. tasks.csv:63: the rule says "same line (or same 8-word window for texts without
   lines)". scripts/t062_burst.py:12 cuts Voynich pages into 8-word blocks too. The title
   ("Line-scale") and hypothesis ("within the same line") have the same slip.
2. tasks.csv:63: the rule says "share of repeat occurrences". scripts/t062_burst.py:15
   divides by all mid-frequency tokens, first occurrences included.
3. results/t062.md:3, :4, :11 and :12: the committed script gives ratios 1.16 and 1.73,
   not 1.19 and 1.64.

## Independence

Before the blind counts were pushed, only the two reports, the task rows, F055 and the
issue were read in this task. The runner has no memory of t062_burst.py. In earlier tasks
the runner read scripts/vx.py, which is T062's loader, as well as t201_205.py,
t156_161.py, t162_169.py, t184_192.py, t177_183.py, t193_200.py and T142's and T146's
scripts. The blind parse was written from the plan and did not use any of them.

## Scope

The five language ratios and Timm's 1.40 are taken as printed. F055's later caveats are
not judged. The issue names another machine and Python 3.10. This ran on macOS with
python3.14, one process at nice 10.

Data: ZL3b-n.txt, sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. The copy the T062
script reads has the same hash.

## Commands

From the worktree root. Each recount ran twice, the second time into `<scratch>`, and
`cmp` matched (exit 0).

```sh
z=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt
nice -n 10 python3.14 -I -B scripts/t1398_blind.py $z results/t1398 2000    # exit 0
nice -n 10 python3.14 -I -B scripts/t1398_code.py $z results/t1398 2000     # exit 0
nice -n 10 python3.14 -I -B scripts/t062_burst.py ~/Source/voynich-research \
  ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl \
  > results/t1398/t062_committed.md                                         # exit 0
python3.14 -I -B scripts/t1398_check.py "$PWD" results/t1398                # exit 0
```
