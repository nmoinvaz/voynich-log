# T946: does an independent recount reproduce T936's in-word glyph repeats?

**Answer: supported.** Rebuilt from T936's `plan.md` and `README.md`, with three parse steps taken from the reviewed code (unstated-steps table below), every R reproduces and every D lands within shuffle error. In B, D is -.1370 (ZL3b-B; T936 -.137) and -.1356 (IT2a-B; T936 -.134). In A, D is -.0646 (ZL3b-A; T936 -.068) and -.0604 (IT2a-A; T936 -.063). No check fails.

Plan: `plan.md`, written before any R or D. Cell word counts had been probed before the plan was written (while fitting the parse to the plan's cell sizes). Scripts: `scripts/t946_recount.py`, `t946_sensitivity.py`, `t946_z.py`. T936's and T865's scripts were read after the recount and never imported or run.

## Result (adopted parse, manuscript cells only)

| Cell | Words | Types 4+ | Repeat types | R | R in T936 | Exact null | T936 null | D | D in T936 |
|---|---|---|---|---|---|---|---|---|---|
| IT2a-A | 11,081 | 2,926 | 1,299 | .4440 | .444 | .5043 | .507 | -.0604 | -.063 |
| IT2a-B | 22,797 | 4,470 | 1,752 | .3919 | .392 | .5275 | .526 | -.1356 | -.134 |
| ZL3b-A | 11,194 | 2,887 | 1,261 | .4368 | .437 | .5014 | .505 | -.0646 | -.068 |
| ZL3b-B | 23,002 | 4,402 | 1,748 | .3971 | .397 | .5341 | .534 | -.1370 | -.137 |

Word counts and types of 4+ glyphs equal T936's in all four cells. R equals T936's to three decimals in all four.

## The null

The null mean is exact, not drawn. A shuffled type is repeat-free when each glyph occurs once, or twice side by side. Its probability is a sum over (pairs, singles) of (L-k)! times a coefficient of prod_g(1 + c_g(c_g-1)x + c_g y), divided by the falling factorial of the pool. It agrees with 1,000 shuffles to within .0003 (`recount.csv`, `mc1000_mean`). The call does not depend on Monte Carlo draws.

T936's null mean is the mean of 20 shuffles, so it carries noise (sd .0015 to .0018). `null_z.csv`:

| Cell | T936 null - exact | sd of a 20-draw mean | z | dD |
|---|---|---|---|---|
| IT2a-A | +.0027 | .0018 | +1.47 | +.0026 |
| IT2a-B | -.0015 | .0015 | -1.04 | -.0016 |
| ZL3b-A | +.0036 | .0018 | +2.00 | +.0034 |
| ZL3b-B | -.0001 | .0015 | -0.06 | .0000 |

All |dD| are under .005. Rounded to 2 decimals, three cells agree (IT2a-A -.06, ZL3b-B -.14, and the signs) but IT2a-B (-.14 against -.13) and ZL3b-A (-.06 against -.07) straddle a rounding edge. Both gaps are within the 20-draw error, so I count them as within shuffle error. ZL3b-A sits at z 2.00 (A is info only in T936). The four z values are jointly ordinary (sum of squares 7.3 on 4 df, p about .12).

Sensitivity to the null's pooling (not the rule): pooling glyphs across all lengths instead of within a class gives D -.131 (IT2a-B) and -.133 (ZL3b-B), +.004 to +.005 toward zero (`recount.csv`, `D_pooled_all`). B stays below T936's .089/.090 Bible minimum by the same margin of about .04.

## Unstated steps

The plan says only "T865 parse, all words, labels excluded". From the plan alone my best reading missed ZL's cell sizes (ZL3b-A 11,300 against 11,194, ZL3b-B 23,128 against 23,002); IT2a matched exactly. The three differing steps were taken from the reviewed code (`t865_alternation.py:31-42`, `t859_surprisal.py:28`, `t936_repeat.py:40-50`). The 106 and 126 extra words are exactly the apostrophe, `@NNN;` and fRos words below (`parse_diffs.csv` lists each with file:line).

| Step | Plan | Convention adopted (from code) | Words moved (ZL A / B) | D moved if read otherwise |
|---|---|---|---|---|
| Running text | "labels excluded" | loci `P*` only | 0 | not tested |
| Page language | "A and B by page language" | `$L` of the page header | 0 | not tested |
| fRos (language B, 37 `Pb` words) | silent | excluded (page ids `f\d+[rv]\d?`) | 0 / 37 | ZL3b-B -.0004 |
| `[a:b]` | silent | first branch | 0 | ZL3b-A -.0013, ZL3b-B -.0005 |
| `{..}` | silent | braces removed, content kept | 0 | not tested |
| Commas | silent | word space | 0 | pinned by cell size; joining gives ZL3b-B -.122, ZL3b-A -.054 |
| `<->` and `<~>` | silent | word space | 0 | pinned by cell size; joining moves D +.003 to +.007 |
| Other `<..>` tags | silent | removed | 0 | not tested |
| Words with `?` | silent | dropped | 0 | not tested |
| Words with an apostrophe | silent | dropped (37 / 45 words) | 37 / 45 | stripped and kept: ZL3b-A -.0011, ZL3b-B +.0018 (with `@NNN;`) |
| Words with `@NNN;` | silent | dropped (69 / 44 words) | 69 / 44 | as above |
| Glyph units cth ckh cph cfh | silent (only ch, sh named) | not units; c, t, h separate | 0 | one glyph each: D moves +.007 (B) to +.017 (A), toward zero |
| Null pool | "among types of the same glyph count" | within the length class | 0 | pooled over lengths: +.004 to +.007 |
| Null mean | 20 shuffles | exact value here | 0 | see z table |

These are plan defects. The three that moved cell sizes (apostrophe, `@NNN;`, fRos) decide whether the plan's own stated cell sizes can be met. None changes a call: under every variant ZL3b-B and IT2a-B stay between -.122 and -.138, far under the Bible minimum of -.09 that T936 reports, and A stays between -.04 and -.07. `sensitivity.csv` holds all variants.

The one with a real effect is the glyph-unit step. The plan names ch and sh; the manuscript's cth, ckh, cph and cfh are three glyphs each. Reading them as one glyph moves A's D to -.043 to -.047 and B's to -.128 to -.130. That is a reading T936 did not choose, so it is not a failed check.

## Checks

`checks.csv`: 20 rows, 20 pass, no failing case. `parse_diffs.csv`: 190 lines (file:line, page, words that only the plan-only reading or only the adopted reading keeps).

## Verdict

**Supported.** Every R reproduces exactly and every D is within shuffle error under the reviewed code's reading of the unstated steps. The null is exact, so the call does not depend on draws.

## Limits

* The Bible reference range, gates and controls were not recounted (out of scope).
* My plan-only parse needed three steps from the code to hit ZL's cell sizes. The reviewed code was read after that mismatch, so the parse part is not independent of it.
* The null shuffle in T936 keeps types as units; my exact formula assumes the same exchangeable draw per length class. Agreement with 1,000 Monte Carlo shuffles supports this.
