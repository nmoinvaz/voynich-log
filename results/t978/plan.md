# T978 plan · independent recount of T949 (#581)

## Rule (from #581, fixed before running)

Rebuild, from `results/t949/plan.md`, `results/t949/README.md` and the rule and approved reading
on #552 only, the P-line words by page, the same-page form pairs one glyph deletion apart, the
matching that gives the units and the left-out pairs, V per cell and its sd under page shuffles
with a new seed. Cells: ZL3b B, IT2a B, ZL3b A. Manuscript only.

Verdict: `supported` if units and left-out counts reproduce exactly, V to 4 decimals and each sd
within 15% of T949's; `refuted` if one fails under this reading, with a concrete case;
`undecided` if a check cannot run.

## Order

1. Commit this plan.
2. Write `scripts/t978_recount.py` and run it. It reads only the two transcriptions.
3. Only then read T949's script and JSON, and write `scripts/t978_compare.py`.
4. Run both stages twice and require byte-identical outputs.

Already read before this plan: T949's README and plan, the rule and comments on #552. No T949
script or JSON.

## Defaults for what the text leaves open

| # | Step | Default |
|---|---|---|
| 1 | Page language | `$L` from each file's own page header |
| 2 | P loci | locus type starts with `P`; each locus is one line |
| 3 | Paragraph opener | the locus text holds `<%>` |
| 4 | Words | comments removed; `<~>` joins; cut at `.` `,` `<->`; first alternative of `[a:b]`; braces dropped, contents kept; other tags removed; empty words dropped |
| 5 | Line edges | first and last word of each line dropped by position, whatever their letters |
| 6 | Glyphs | left to right, `cth ckh cph cfh ch sh` first, else one letter |
| 7 | Forms | distinct `a-z` words among a page's slots; n is the slot count on that page |
| 8 | Unit | ordered pair (L, S) of forms, S is L with one glyph removed, counted once |
| 9 | Placebo pair | forms A, B of the page, lengths as L and S, edit distance >= 2, `min(n,4)` as L and S, count of g in A one more than in B |
| 10 | V | per unit, d minus the mean d of all its placebo pairs; then the mean over units |
| 11 | Shuffles | 10,000 per cell, all slot words permuted within the page, `random.Random("978:<cell>")` |
| 12 | sd, p | sd of the null values with ddof 0; p = (1 + #{\|V null\| >= \|V\|}) / 10001 |

Step 9 has a second reading: the count of g equals L's in A and S's in B. It is counted beside,
without shuffles. The verdict is judged under T949's code convention.

V and the mean placebo d are exact fractions. Null values are floats.

## Beside, not deciding

The mean placebo d per cell and T949's dropped-glyph figures (dropped `k`, leave one glyph out).

## Not recomputed

T949's gate, natural control and Timm texts.

No decoding of the manuscript is attempted.
