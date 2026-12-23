# T1463: independent recount of T413f (do later paragraph heads fade down the page?)

Verdict: **supported.** Every deciding value in the A layout reproduces: page counts, head counts per place, mean
p/f shares and K to the last printed digit, and the null mean and p(fade) within tolerance. The control calls follow
(A: Latin passes, planted fade fails at p .071; B: both pass), so F442's "control-failed" stands. The exploratory B
rows and the recto/verso table also reproduce.

The recount reproduces only after taking the reviewed code's conventions for six steps the report leaves unstated.
A first pass from the report alone (`blind_counts/`) missed by one page in A and by .001 to .003 in shares.

## Files

| File | Content |
|---|---|
| plan.md | Rule, tolerances and deciding rows, written before any count |
| blind_counts/ | First pass from the report alone (`scripts/t1463_recount.py`, Pliny Latin), saved before the reviewed scripts were read |
| run1/, run2/ | Second pass under the reviewed code's conventions (`scripts/t1463_code.py`, Bible Latin) plus the first pass; byte-identical (`diff -r`) |
| checks.csv | 86 checks, 39 deciding, all PASS; no failing case, so no file:line to list |
| `scripts/t1463_checks.py` | Compares run1/code_counts.csv with results/t413f/t413f.md |

Run: `cd <scratch> && nice -n 10 python3 -I -B -u scripts/t1463_code.py dl/ivtff dl/bible OUT 50000`
(then `t1463_checks.py results/t413f/t413f.md OUT checks.csv`). The first pass is `t1463_recount.py` with the Pliny XML.
Draws: 50,000 per cell (the reviewed code ran 5,000, one shared stream, seed 413). No commit was made.

## Results (deciding rows: A layout; B and recto/verso exploratory)

| Cell | Layout | Pages | K target / own | Shares by place 0/1/2/3/4+ (n) | p target / own (50k) | Null mean target / exact |
|---|---|---:|---|---|---|---|
| ZL | A | 32 | -3 / -3 | .065 .047 .047 .041 (32/32/32/6) match | .3815 / .3828 | -0.1 / 0 |
| IT2a | A | 36 | -7 / -7 | .064 .046 .043 .041 match | .1946 / .1944 | -0.0 / 0 |
| ZL | B | 53 | -3 / -3 | .056 .044 .045 .037 .040 (53/53/53/43/227) match | .4753 / .4899 | 1.4 / 0 |
| IT2a | B | 55 | 33 / 33 | .060 .044 .045 .036 .039 (55/55/55/44/224) match | .6835 / .6796 | -0.8 / 0 |
| Latin poured | A | 32 | 0 / 0 | match | .5615 / .5617 | |
| Latin poured | B | 53 | 56 / 56 | match | .7742 / .7818 | |
| Latin + planted fade | A | 32 | -11 / -11 | match | .0786 / .0713 | |
| Latin + planted fade | B | 53 | -287 / -287 | match | .0002 / .0001 | |

Control calls: A Latin p .56 > .05 pass, plant p .071 > .01 FAIL; B Latin p .78 pass, plant p .0001 pass. Overall
control-failed in both layouts, as logged. Recto/verso page heads (pages, share): ZL A 43 .066 / 39 .062; ZL B
37 .064 / 35 .052; IT2a A 44 .066 / 39 .063; IT2a B 37 .066 / 36 .055; all equal the report.

The exact permutation null mean of K is 0 (swapping two places flips a pair's sign). The reported null means (-0.1 to 1.4)
are Monte Carlo noise at 5,000 draws (SD of K 6.7 in A, 72.5 in B). Every call here depends on draws, not on an exact null: the
deciding p values are .19 to .38 in A against bars at .05 and .01, so no call sits near a bar except the planted A p (.071 to .079 vs .01).

## Loader

K and the shares reproduce with the letters inside `{...}` kept (the committed loader). With them deleted (the loader some
earlier tasks used) ZL A gives K 0, p .558 and place-0 share .062, and ZL B K -23: not the logged values. IT2a is unchanged.
So the logged values follow the committed loader. Counting only bare p and f (not cph, cfh) also fails (ZL A place 0 .053).

## Unstated steps (plan defects, not failing checks)

| Step | Report / task row says | Reviewed code's convention (taken) | Blind first pass | Effect of the blind choice |
|---|---|---|---|---|
| Layout A / B | "A", "B" | `$L=` of the page header; pages without one are dropped (`t328_gap_junction.py:15`) | same | none |
| Paragraph | "paragraphs of 2 lines or more" | start at `<%>` or a `@` locus; end at `<$>` or the next start; non-P lines skipped, not closing (`t328:18-27`, `t413d:28-35`) | start at `<%>` only; non-P lines close | one A page (f11v or f49v) lost: 31 / 35 pages |
| Page head | "page head", head place 0 | the page's first paragraph must itself have 2+ lines; pages need 2+ such heads (`t413d:43`) | first 2+ line paragraph | B 4+ head count 226 / 223 vs 227 / 224 |
| Words | not stated | a word counts only if it is `[a-z]+` after markup; words with `?`, `@NNN;`, `'` are dropped, and lines left empty vanish (`t328:26-27`) | `?` and `@NNN;` kept as units | shares off by .001 to .003 |
| Markup | not stated | `[a:b]` takes a; `{xy}` keeps xy; `,` is a word break; `<->` splits no unit (`t328:20-22`) | `{...}` deleted | ZL A K 0 vs -3; ZL B K -14 vs -3 |
| p/f share | "p and f share" | glyph units p, f, cph, cfh over all units; units cth ckh cph cfh ch sh (`t413d:25,47`) | same | none; bare p, f only fails |
| Tables | "mean p/f share by head place (n)" | mean of per-head shares; 4+ pooled over heads | same | none |
| K and null | "concordance"; "permuted within the page" | sum over later-head pairs of sign(share diff) in place order; later heads shuffled, page head fixed; p = (1 + hits) / (draws + 1), lower tail (`t413f:26-35`) | same | none |
| Latin control | "Latin in the Voynich's lines" | Bible Latin, cleaned, poured word for word through every line of ZL in file order (`t413f:62-63`) | Pliny, per-head random start | blind Latin A p .005 FAILED the negative control; Bible pour passes (.56) |
| Plant | "p/f words fading through later heads" | each word of the k-th later head (k >= 1) replaced, chance .3/k, by a Latin word with p or f; seed 4136 (`t413f:38-53`) | calibrated rates to the reported profile | blind plant A p .027, not .079: A plant outcome depends on the plant rule |
| Draws | "5,000 draws" | 5,000, one RNG stream across cells, seed 413 | n/a | none |
| Side of leaf | "recto / verso" | folio letter after stripping trailing digits; pages with 2+ heads (`t413f:85-86`) | same | none |

The report's rule alone does not fix the paragraph definition, the first-paragraph condition, the word filter, the Latin
text or the plant strength. Two readers working from the report would not agree on A's page count (31 or 32) or on the
planted-fade outcome in A.

## Caveats

- p values are Monte Carlo (50,000 own draws, 5,000 target); the deciding comparisons use the tolerances in plan.md.
- The Latin and plant cells match to the digit in K and shares because the Bible pour and the plant seed are fixed in the reviewed code; their p values match within tolerance.
- The blind first pass is a reading from the report, not a separate reader: the conventions above came from reading the reviewed scripts after those counts were saved.
- F442's caveat on rare-glyph words (T785) is not checked here; this recount keeps the reviewed code's word filter.
