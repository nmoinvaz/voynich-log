# T967: independent recount of T951's word-class statistic (#570)

**Supported.** Under the reviewed code's conventions for the unstated steps, tokens and lines
match exactly, N matches to 4 figures, and the shuffle means and z are within bounds in both
readings. My planned defaults did not reproduce it, and N moves by up to 10% with the order of
equally common types, which the rule does not state.

| Reading | Tokens | Lines | N | Shuffle mean | z |
|---|---|---|---|---|---|
| ZL3b, T951 | 23002 | 2466 | .00861 | .00930 | -0.24 |
| ZL3b, recount | 23002 | 2466 | .008605 | .00946 (+1.7%) | -0.28 |
| IT2a, T951 | 22797 | 2466 | .01017 | .00911 | +0.32 |
| IT2a, recount | 22797 | 2466 | .010173 | .00902 (-1.0%) | +0.41 |

## Unstated steps

N changes are against the recount above, one step changed at a time.

### Steps where my default differed and the reviewed code was adopted

| Step | My default | Reviewed code | Default's N, ZL3b / IT2a | Default's z, ZL3b / IT2a |
|---|---|---|---|---|
| Pooled place shares | all tokens with a neighbor | target tokens only | -30.5% / -15.5% | -1.03 / -0.06 |
| Page order, which breaks ties | file order | page name order | -6.2% / -10.0% | -0.53 / -0.20 |
| Pages read | every `$L=B` page | only names like `f85r1` | -5.2% / 0% | -0.41 / +0.41 |
| Shuffle sd | sample | population | 0% / 0% | -0.28 / +0.41 |
| Case | lowercased | capitals make a word unreadable | 0% / 0% | unchanged |

All my defaults together (the first recount) gave 23039 tokens and 2477 lines in ZL3b,
N .005548 and .008765, and z -1.13 and -0.30.

### Steps where my default matched the reviewed code

| Step | Convention | Other choice tried | Its N, ZL3b / IT2a |
|---|---|---|---|
| `[a:b]` | first reading | second | -6.3% / 0% |
| Apostrophe | word unreadable | apostrophe removed | -10.1% / 0% |
| `<->`, `<~>` | gap | joined | -35.1% / -22.5% |
| Comma | gap | joined | +1.2% / 0% |
| Commonest-type ties | first seen | alphabetical | -1.5% / -5.8% |
| Place key | counted from 0 | from 1 | +2.7% / +0.4% |

Also matched, with no other choice tried: P loci of any subtype, tags removed, braces removed,
unreadable words dropped with the line closing up, empty lines not counted, no neighbor counted
past a line edge, dot-product likeness, ties among the 10 to the commoner type, and eligible
types differing in both edge units.

The reviewed code also adds 1e-12 to two divisors. I did not, and N still agrees to about 1e-14.

## What disagrees with the text

- **Eleven B P lines are missing from T951's ZL3b count.** Its parser takes only pages named
  like `f85r1`, so it skips the rosettes page `fRos` (37 tokens, first at
  `dl/ivtff/ZL3b-n.txt:5307`). The rule says B pages and P lines. With them N is .00816 and
  z -0.41. F980 records the same omission for earlier findings.
- **N rests on tie order.** Counts and residuals do not depend on
  line order. Which types make the 80 and the 300 does, among equal counts. Name order gives
  .01017 in IT2a, file order .00916.
- **T951 filed N to 5 decimals,** which is 3 figures for ZL3b. The fourth was checked against the
  reviewed script's unrounded value (`reference.csv`), not against a filed one.

The call T951 made (z below 2 in both readings) holds in every variant run with shuffles:
z runs from -1.13 to +0.41.

The adopted conventions come from the reviewed code. Their match shows that the code does what
is described here, not that these are the only reasonable choices.

## Departures from the plan

- Added `t967_reference.py`, which imports the reviewed script to read its unrounded N. It needs
  numpy and feeds nothing into the recount. It ran after the first recount.
- The full runs were followed by a rerun of the checks step alone, to name every cause in the
  `case` column of `checks.csv`. No number changed.

## Files and replay

`plan.md` (committed first), `recount.csv`, `shuffles.csv`, `reference.csv`, `unstated.csv`,
`checks.csv`. From the repo root: `sh scripts/t967_run.sh DL results/t967`. Python 3.10, one
process at below-normal priority. All steps exited 0, and two runs gave byte-identical CSVs.
The first recount's script and output are in commit b62ca1f6.
