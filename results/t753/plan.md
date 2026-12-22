# T753 · Word lengths and an outside word list

[Issue 356](https://github.com/nmoinvaz/voynich-log/issues/356).
Exploratory. Keep [T749](../t749/plan.md) fixed except as specified
below. Use its cuts, dictionary, exposure, conditional tables,
Mantel–Haenszel estimator and page bootstrap unchanged.

## Comparisons

Use both readers' own eligible gaps. Contrast the joined spelling seen
at least five times on other pages with one never seen. Omit counts
one through four. Keep the page and T745 glyph-class pair strata.

| Variant | Additional strata | Word list |
|---|---|---|
| Length | Joined and shorter lengths | Focal reading |
| IT | None | IT2a |
| Combined | Joined and shorter lengths | IT2a |

For Length and Combined count atomic glyphs in each adjacent piece
before joining, as in T711. Sum them for the joined length. No glyph
can merge across a boundary. Use bins 2–3, 4–5, 6–7 and 8 or more.
For the shorter piece use 1, 2 and 3 or more. Look up the literal
concatenated normalized EVA string in every variant.

Count all readable paragraph tokens at native boundaries in the
specified reading. IT2a needs no alignment with a focal line.
Subtract every token on the same page identifier. Keep scores fixed
throughout resampling. For each passing variant give A and B by ZL,
o before gallows, and a check requiring both pieces separately
attested off the page in the same dictionary. Only pooled rows decide.

## Gate before odds

Check T749's original margins, T735 eligibility, IT page exclusion,
all bin edges, strata, conditional sampling and decision endpoints on
fixtures or margins only. For each variant discard the observed
allocation of marks and preserve stratum size, common count and total
marks. Restart Random(1749) per variant. Plant conditional odds of 1.5
in 20 copies of ZL followed by 20 of GC, in source order. Recompute
the exact unit-odds null per copy. Use T749's 2,000 whole-page draws
with Random(749) per page count for central 95% percentile intervals.
Require the lower bound strictly above one on at least 16 copies per
reader. Commit the gate before estimating any observed odds. Require
identical output on replay. Omit observed estimates for failed variants.

## Decision

If Length or IT fails, call untestable. Otherwise call lexical survives
if both readers' intervals lie strictly above one in both Length and IT.
Call length explains it if both Length intervals include one. Otherwise
call mixed. Combined is descriptive and cannot change the verdict.
Neither inclusion of one nor a change in coverage proves a cause.
