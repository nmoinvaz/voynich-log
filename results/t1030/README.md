# T1030 · Independent recount of the v101 shape comparison

**Supported for reproduction.** All 15 deciding checks pass under T930's parsing convention.
The first pass found one more mixed and covered y position than reported. Both passes give
the same S in each family. The [T930 plan](../t930/plan.md) has a reproducibility defect.
It leaves the treatment of inline hand tags unstated.

[Issue #633](https://github.com/nmoinvaz/voynich-log/issues/633) · [Plan](plan.md)
· [Checks, including first-pass misses](checks.csv) · [Counts](counts.csv)

| Family | Mixed positions | Eligible types | Covered positions | S |
|---|---:|---:|---:|---:|
| sh | 2,499 | 37 | 1,694 | −5.442621 |
| o | 13,948 | 223 | 9,614 | 1.177427 |
| y | 12,379 | 234 | 8,917 | 8.105153 |
| r | 4,051 | 65 | 2,915 | 4.005667 |
| Rare pooled | 30,378 | — | — | 13.288247 |

## The discrepancy

| Count | First pass, strip hand tags | T930 convention, keep hand tags | Published |
|---|---:|---:|---:|
| y mixed | 12,380 | 12,379 | 12,379 |
| y covered | 8,918 | 8,917 | 8,917 |
| Rare mixed, including y | 30,379 | 30,378 | 30,378 |

At `GC2a-n.txt:5691` (f115r.13), the first word follows `<@H=3>`.
Removing the hand tag leaves `k1c89`, mapped to `tchedy`. Retaining the tag makes the
word unreadable. The other inline hand tag at f115r.1 produces no mixed-position difference.
See the [single changed position](cases.csv) and [affected stratum](strata.csv).

This is a line opener on a paragraph-start line, with d before the final y. All five positions
use the main form, as do the four that remain after dropping the word. The minority count,
its expected value and its variance are zero in that stratum. The spelling remains eligible.
That explains why S is unchanged.

## Independence and unstated steps

The earlier T1017 audit inspected how T930 and T788 handle separators. The new parser and
estimator import neither script. The inputs shared with T930 are [GC2a and the T442b mapping](inputs.csv).
The first pass used the published [T788 plan](../t788/plan.md) and T930 documents. After that
recount, I inspected [T930 lines 51–58](../../scripts/t930_forms.py#L51-L58) and the related
T788 loader to identify the cause of the mismatch. The coordinator confirmed that the original
code convention decides the reproduction check. Both readings remain in the tables.

| Step | Convention and effect |
|---|---|
| Inline hand change | T930 removes comments but keeps the tag attached. This accounts for all first-pass misses. |
| Location of rejected words | Assign the position before excluding unreadable words. The following slot does not move to first. |
| Repeated contexts | Keep the last occurrence for the same line, spelling and pair of context characters. T788 documents this detail. |
| Strata with constant shapes | Retain mixed spellings even when the minority count is zero. Exclude a type from the product if its variance is zero in either half. |

## Independent shuffle

[Quire halves](halves.csv) alternate in file order. For each spelling and half, the code adds
the exact hypergeometric means and variances across strata. For the [simulation](simulation.csv),
it draws the fixed minority count uniformly without replacement within each stratum, including
ineligible spellings in the draw. Random(1030) supplies 10,000 draws. The upper-tail p includes
one additional draw at the observed score. Pooled rare sums the three scores within each draw.

| Comparison | S to one decimal | Independent p | T930 p |
|---|---:|---:|---:|
| sh | −5.4 | .8070 | .815 |
| Rare pooled | 13.3 | .1985 | .199 |

The p values are descriptive. This review confirms the counts and computation. The original
word-preference tests remain refuted under T930's rule. No original power gate was rerun.

## Gate and replay

The [first toy](gate-first.txt) wrongly expected zero eligible spellings after one removal in
each half. That left three instances of the second spelling. The corrected expectation names
that spelling, and a separate toy drops both below three. The estimator stayed unchanged.
[Gate](gate.csv) was committed at 16071f26 before any manuscript count. All 400 assignments
agree with the hand calculation. Swapping the forms in one half reverses S from 10 to −10.
Omitting the finite-population correction fails at a variance of 3/4 against 9/20.

Run at the worktree root with `DATA` pointing to the directory containing `ivtff/`.
The last command must fail. The score replay checks all generated files byte for byte.

```sh
nice -n 10 python3 -I -B scripts/t1030_recount.py gate --verify
nice -n 10 python3 -I -B scripts/t1030_recount.py score "$DATA"
nice -n 10 python3 -I -B scripts/t1030_recount.py score "$DATA" --verify
nice -n 10 python3 -I -B scripts/t1030_recount.py gate --mutate
```
