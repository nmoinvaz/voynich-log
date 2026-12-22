# T878 · Independent recount of T874 and T876

[Issue 481](https://github.com/nmoinvaz/voynich-log/issues/481). Fixed and committed before any count.
The recount uses `results/t874` and `results/t876` plan and README files, and the standard library.
No T874 or T876 script is imported, edited or read until the recount is committed. No decoding.

Before this commit I read the two plans, two READMEs, issues 477 and 479, and counted markup marks
in the two transcriptions. No line population or position count was made.

## Inputs

| File in `dl/ivtff` | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Parsing

* Pages: those whose ZL page header has `$L=A` or `$L=B`. The same page set applies to IT2a.
* Lines: loci with an all-digit number and a type starting with `P`. Each locus is one line.
* `<->` and `<~>` are word spaces. So are `.` and `,`.
* Every other `<...>` tag (`<%>`, `<$>`, comments, hand marks) is removed without adding a space.
* `[a:b:...]` reads as its first alternative. `{` and `}` are removed and their contents kept.
* A word is readable if it is wholly lowercase a-z. `?`, `@nnn;` and `'` make it unreadable.
* One unreadable word drops the line. Empty words between adjacent spaces are discarded.
* A line has a mark if its raw text holds `,`, `<->` or `<~>`. The "without" rows drop such lines.

## Statistic

| Task | Minimum words | Interior slots | Target slot |
|---|---:|---|---|
| T874 | 4 | all but the first and last word | last interior |
| T876 | 5 | all but the first and last two words | last interior |

Per line, n is the interior count and k the interior words ending in `m`. X counts target words
ending in `m`. Expected X is the exact sum of k/n. The p value is the exact probability of at least X
under independent Bernoulli k/n, by integer convolution. Earlier slots are the other interior slots.

## Checks

1. For T874 and T876, four rows each (ZL, IT2a, both with and without marked lines): lines, target m,
   earlier m and earlier slots match `score.csv` exactly. Lines equal target slots, and interior m is
   target plus earlier.
2. In the same rows, expected X and p match `score.csv` when both are rounded to 3 significant figures.
3. `scripts/t874_*.py` and `scripts/t876_*.py`: no iteration over a set can change an output, a
   random draw or a float sum.
4. The same scripts remove exactly the first and last word (T874) or the first and last two (T876),
   after applying the word minimum above.
5. The same scripts read `<->` and `<~>` as word spaces.

A check fails only with a concrete case, given as `file:line`. A failure under the parsing above is
reported as a failure. Any other parsing I try to explain it is labeled post hoc and changes nothing.

The preflight hashes in the two plans do not fix the serialization fully, so they do not decide.
I report whether `repr` of the sorted `((page, number), 1, len - drop, k)` tuples reproduces them,
where len is the word count, drop is 1 (T874) or 2 (T876) and the page is a string like `f1r`.
The gate draws, cutoffs and power are outside this task.

## Verdict

**Supported** if every check passes. **Refuted** if any check fails with a concrete case.
**Undecided** if a check cannot run.

`checks.csv` and the other outputs must be byte-identical between runs with and without `python -I`.
