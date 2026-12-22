# T878 · Recount of T874 and T876

**Refuted under the committed [plan](plan.md).** ZL3b line counts and earlier slots do not match,
because T874 and T876 skip the rosettes page `fRos` (`$L=B`). Every X, interior m, expected X and p
matches, so neither result changes.

The failure turns on what "T442 numeric P loci" means. The plan read it as numeric locus numbers.
All locus numbers in both files are numeric, so that reading gives the word no work. Read as numeric
folio pages, which leaves out `fRos`, every count check passes. That reading was chosen after seeing
the mismatch, so it does not change the verdict here. T883's rule (issue 486) already treats T874's
plan as naming folio pages only.

## Checks

| Check | T874 | T876 |
|---|---|---|
| 1 Lines, target m, earlier m, earlier slots, interior m | **fail**, ZL3b, 4 of 20 values | **fail**, ZL3b, 2 of 20 values |
| 2 Expected X and p to 3 figures | pass, 8 of 8 | pass, 8 of 8 |
| 3 No set iteration reaches output | pass | pass |
| 4 End words removed, word minimum | pass | pass |
| 5 `<->` and `<~>` split words | pass | pass |

All IT2a values match. The six ZL3b mismatches:

| Task and rows | Quantity | Recorded | Recount |
|---|---|---:|---:|
| T874 all | lines | 3,580 | 3,583 |
| T874 all | earlier slots | 20,770 | 20,774 |
| T874 without marks | lines | 1,689 | 1,691 |
| T874 without marks | earlier slots | 8,599 | 8,601 |
| T876 all | lines | 3,358 | 3,359 |
| T876 all | earlier slots | 17,190 | 17,191 |

## Failing cases

None of these lines has an interior word ending in `m`. All other lines agree with `margins.csv`
in interior count and m count.

| Line | Missing from |
|---|---|
| `dl/ivtff/ZL3b-n.txt:5423` (fRos.139) | T874 |
| `dl/ivtff/ZL3b-n.txt:5425` (fRos.141) | T874, T876 |
| `dl/ivtff/ZL3b-n.txt:5429` (fRos.144) | T874 |

The cause is the loader both tasks import: its page and locus patterns at
`scripts/t442_ivtff.py:17-18` accept only names like `f1r` or `f85r1`. IT2a has no `fRos` lines.

## Code reading

* Sets: T874 iterates none. T876 builds one in its fixture and only compares it
  (`scripts/t876_gate.py:42`).
* End removal: `words[1:-1]` after four words (`scripts/t874_gate.py:32-34`). T876 applies five
  words and drops one more (`scripts/t876_gate.py:19-21`).
* Gap parse: both marks become separators before other tags are removed
  (`scripts/t442_ivtff.py:32-33`).

## Post hoc

[posthoc.csv](posthoc.csv) repeats the comparison on folio pages only: 52 of 52 pass. That includes
the four preflight hashes, with `repr` of `((page, number), 1, n - 1, k)` and n the interior word
count. The committed recount had read n as the whole line's word count, so its four hashes differ.

## Not checked

Gate draws, cutoffs, false-call rates and power.

## Files and replay

| File | Holds |
|---|---|
| [checks.csv](checks.csv) | every check and failing case |
| [cases.csv](cases.csv) | the differing lines |
| [code_review.csv](code_review.csv) | checks 3 to 5, entered by hand |
| [posthoc.csv](posthoc.csv) | folio pages only |

From the worktree root, with DATA set to the `ivtff` folder. Run the diff first, since the recount
appends its cases.

```sh
nice -n 10 python3 -I -B scripts/t878_diff.py "$DATA"
nice -n 10 python3 -I -B scripts/t878_recount.py "$DATA"
```

Both exit 0. All three output tables are byte-identical with and without `-I`.
The first recount, before any T874 or T876 script was read, is commit 160e59f6.
