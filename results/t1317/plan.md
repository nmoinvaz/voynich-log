# T1317 plan: independent recount of T410

Issue nmoinvaz/voynich-log#920. Runner surface-laptop-4, Python 3.10.0 standard library, one process,
below-normal priority. Fixed before any count. Solver at 73d38a1c (built, not used).

## Read before this plan

- Issue #920, results/t410/t410.md, the T410 and T1317 task rows, F434.
- Also seen in ledger searches: the T328 and T404 task rows, F337, F428, F904, and the comments on #886,
  #918, #597, #2 and #396. They name T328's pairs and nulls, not T410's code.
- My own notes from an earlier recount (T922) describe T328's line reader (f<n>r/v pages, [a:b] first,
  a-z words only). The blind pass below does not take its page filter.
- Not opened: any T410, T404 or T328 script or log.

## Order

1. Push this plan.
2. Blind pass under the readings below, committed and pushed.
3. Read the reviewed code, adopt its conventions for unstated steps, list each with its effect, and judge.

## Blind readings

| Step | Reading |
|---|---|
| Texts | ZL3b-n.txt and IT2a-n.txt in dl/ivtff |
| Pages | every page whose $L is A or B |
| Lines | paragraph loci (type P) |
| Cleaning | drop <!..> comments and <..> tags except <->; [a:b] takes a; braces removed |
| Words | split on `.` `,` and spaces; <-> is a gap; <~> is a plain space |
| Readable | a-z only; a pair with an unreadable word is dropped, not bridged |
| Pairs | adjacent words in one line; gap if <-> stands between them, else space |
| Joined | left+right is a type used >= 2 times |
| Vocabulary | all readable words of the subset tested (A, B or A+B) |
| Null, space | right words permuted within page |
| Null, gap | right words permuted within (right word is last in line), pages pooled |
| Draws | 1000, random.Random("t1317:<text>:<subset>:<kind>:<seed>"), seed 1 judged |

The per-subset vocabulary is inferred from the table: A+B's space rate (.0614) is above both A (.0502)
and B (.0539).

## Deciding rows

ZL A+B gap, ZL A+B space, IT A+B gap, IT A+B space. In each:

- exact: Pairs, and Joined at the four printed decimals;
- draw-based: Excess and z.

The Null column, the A and B rows, T410's rule verdict and a second seed are reported and do not decide.
The Latin controls are out of scope.

## Tolerances

A draw-based value matches if |mine - printed| <= 3 SE + half a unit of the last printed digit
(.00005 for Excess, .05 for z). SE is the jackknife standard error over my 1000 draws of that
same value. The report also says whether each passes without the half unit.

Expected size of 3 SE, from the printed excess and z (the run's jackknife values are the ones used):

| Row | 3 SE Excess | 3 SE z |
|---|---:|---:|
| ZL gap | .00046 | 0.22 |
| ZL space | .00008 | 2.5 |
| IT gap | .00045 | 0.19 |
| IT space | .00008 | 1.9 |

The exact permutation mean and variance are computed beside the draws as a check. They do not decide.

## Verdict

supported if every deciding value matches under the adopted conventions; refuted if one fails, with a
concrete case; undecided if a check cannot run.

## Outputs

scripts/t1317_recount.py, t1317_compare.py; results/t1317/{checks.csv,unstated.csv,README.md}.
checks.csv gives every failing case as file:line. Two runs byte-identical.
