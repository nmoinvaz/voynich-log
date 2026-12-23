# T1429 plan: independent recount of T088 (F091)

Written before any count. Reviewer has not opened scripts/t088_labels.py or its imports.
Solver not used. Data: dl/ivtff/ZL3b-n.txt. Checkout at main adeeeeb0 (git log -1 -- solver: see README).

## Hypothesis
T088's values follow from T088's stated rule when recomputed by a reader who did not write T088.

## Stated rule (from results/t088.md, T088 task row, F091 only)
- Label tokens: words on ZL3b loci whose type letter is L.
- Paragraph tokens: words on loci whose type letter is P.
- Other-page vocabulary: set of paragraph words on every page except the token's own page (leave-own-page-out).
- Label share = labels whose word is in the other-page paragraph vocabulary / label tokens.
- Paragraph share = same test on paragraph tokens; T088 used a random sample of 5,000 paragraph tokens.
- "Page" = the `<fNNN>` page header; a token is tested against all other pages.

## Stated values to reproduce (t088.md, F091)
| id | value | kind |
|---|---|---|
| n_label | 1,013 label tokens | exact |
| share_label | 60.8% (616/1013 = 60.80; 615 and 617 print 60.7 and 60.9) | exact to printed digit |
| n_par_sample | 5,000 | exact (by construction) |
| share_par | 87.0% | draw-based |
| short_pct | 18% of labels of 1-3 glyph letters | exact to printed integer |
| top_labels | o 14, y 14, s 12, otaly 9, ar 8, d 7, okal 7, otar 7 | exact |
| call | label share < paragraph share ("fits labels as names") | direction |

## Tolerances (fixed now)
- Counts, shares of the label set, 18% and top-label counts: exact at last printed digit.
- share_par: target SE = sqrt(.87*.13/5000) = 0.476 pt (5,000 draws, T088 reported none; draw count to be confirmed when the code is read).
  - Exact null mean (all paragraph tokens, leave-own-page-out; own SE 0): match if |own - 87.0| <= 4*0.476 + 0.05 = 1.95 pt.
  - Own 5,000-token sample (seed 1429, own SE 0.476): match if |own - 87.0| <= 4*sqrt(0.476^2+0.476^2) + 0.05 = 2.74 pt.
  - Neither p sits near 0 or 1, so no pooled-SE rule applies.
- Call: holds if share_label < share_par and the gap exceeds 4 SE of the difference (label SE sqrt(.608*.392/1013)=1.53 pt).

## Deciding rows
n_label, share_label, share_par (exact null mean), short_pct, top_labels, call.
The own-sample share_par row is reported, not deciding.

## Unstated steps and handling
Steps the report leaves open (comments, `,`, `.` handling, `[a:b]`, `{..}`, `?`, `@NNN;`, apostrophes, glyph units, page unit).
Primary reading fixed now: first alternative of [a:b]; `{..}` letters kept; `,` and `.` split words; inline `<..>` removed; `<->` splits; words with `?` or `@NNN;` kept as written.
I will run a grid of conventions to see which reproduces 1,013 and the shares, then read t088_labels.py once counts are written, and judge under the code's convention.
If the logged values reproduce only with the loader as of 2026-12-18 (letters inside {..} deleted), judge under that loader and report the committed loader beside it.
Unstated-steps findings are plan defects, not failed checks.

## Verdict rule
supported: every deciding value matches under the code's convention and the call follows.
refuted: one fails, with a concrete case (file:line).
undecided: a check cannot run.

Two runs must be byte-identical (checks.csv, grid output).
