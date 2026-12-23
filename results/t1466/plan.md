# T1466 plan: independent recount of T422d (F481)

Written before any count. Python standard library only; own parser (scripts/t1466_recount.py). T422d code and its imports are not read or run until counts are saved.

## Hypothesis
T422d's values follow from its stated rule: in B, over pages with 2+ paragraphs of 2+ lines, O (herbal, biological) against R (recipe) pages, init, count and lambda = (R later - O later)/(O page - O later), page-resampled intervals; entry plant read 10/10, page-only plant 5/10 (bar 8), so control-failed.

## Favors / refutes
- Supported: every deciding value matches and control outcomes and calls follow.
- Refuted: a deciding value fails under the stated reading, with a concrete case.
- Undecided: a check cannot run (e.g. plant or pour defined only in code and not reconstructible).

## Reading of the report (my choices; unstated steps listed in README after the code is read)
- B = $L=B in the page header. O = $I in {H, B}; R = $I = S (23 B pages; T418b sections). Currier/section both from ZL3b headers.
- Paragraph = run of lines starting at a `*P`/`@P` locus through `+P` and `=Pt` lines; head line = first line; page head = first line of the page's first paragraph; later heads = first lines of later paragraphs. Pages need 2+ paragraphs each with 2+ lines.
- Glyph units: cth ckh cph cfh ch sh count as one unit each, other characters one unit; p and f units are the cph, cfh, p, f units (gallows). init = first word of head line holds p or f; count = p/f units in the rest of the head line. Share = p/f units / glyph units of rest of line.
- Loader: markup {..} kept, [a:b] takes first reading, commas as word breaks, `<...>` removed. Both loaders (as-run and committed) cannot be told apart from the report; first loader tried is judged, the other reported beside.
- Group means: page-level mean over pages of per-page value (page head) and over later heads (pooled across heads) -- tested both; judged against the logged digits.
- Gap = R later - O later... report lists O page - O later as gap. Lambda point value from the gap definitions.

## Deciding rows (exact match to last printed digit)
Voynich ZL and IT2a: page counts O/R; init and count for O page, O later, R page, R later; init gap, count gap; init lambda and count lambda point values; mean line lengths; rest-of-line shares (all 4 cells x 2 texts). The IT2a page counts 43/23.

## Draw-based rows (tolerance 4 SE of difference + half last digit)
- Page-resampled intervals for gap and lambda (ZL, IT2a). Own draws N_own = 2000 (set; SE_target taken as own SE x sqrt(N_own / N_target) with N_target read from the code after the recount). Interval-end SE approximated by bootstrap SE of the quantile, computed by repeating the resample with 20 seeds.
- Lambda intervals marked "not usable" depend on bounds crossing zero in the denominator; call label compared exactly.
- Control counts (readings out of 10 over pours; Latin plants): the plants, pours and reading rules are not in the report. They are reconstructible only from the code. Control outcome is judged after reading the code, with the pours as my own draws (count over 10 pours: SE binomial; match if within 4 SE of the difference plus 0.5). Controls are checked but the call "control-failed" decides the verdict only via the page-only count (5/10 against bar 8: reproduced if own count < 8 of 10 within tolerance).

## Exploratory rows (checked, not deciding)
Per-glyph shares .032/.032/.055 and count per line 1.53 vs 1.22; the line length ratio ~30%; the "recipe page heads sit with later heads" claim.

## Environment
solver: git log -1 --format=%h -- solver: see below (no solver used).
39d0fdb9

## Addendum (after pass-1 counts were frozen in pass1/ with SHA256SUMS, before pass 2)
Pass-1 counts (own conventions, listed above) matched the page counts but not every cell. The reviewed code was then read for the unstated steps; pass 2 (scripts/t1466_recount2.py) is my own implementation of those conventions. Tolerances, written now before any pass-2 comparison:
- Exact rows (all printed cells, page counts, gaps, lambda points, lengths, shares, plant-free control cells): equal to the last printed digit.
- Interval ends of the Voynich and plant-free control rows: |own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + half last digit, SE_o = SD of that end over 20 resampling seeds of 2000 draws; SE_t = SE_o * sqrt(2000/2000) (the reviewed code ran 2000 draws).
- Planted-control cells (O page, R page, R later where planted): same formula, SE_o = SD over 20 plant seeds; the planted interval ends are not checked.
- Control counts over 10 pours: pooled pbar = (h_t + h_o + 1)/22, SE of a count = 10*sqrt(pbar(1-pbar)/10), tolerance 4*sqrt(2)*SE + 0.5. Calls (control-failed, readings undecided) compared by label.
Deciding rows: Voynich ZL and IT2a table cells, gaps, lambda points, interval ends and readings; descriptive length and share rows; control-failed call and the entry-plant, no-plant and page-only counts. Exploratory (checked, not deciding): the per-glyph shares, count per line, 30% longer lines, recipe page head statements.
