# T1466: independent recount of T422d (F481)

**Verdict: supported.** Every deciding value of T422d reproduces from the report's rule once the code's unstated conventions are applied. The call stays control-failed: the page-only plant is read "ordinary" in 3 of 10 pours here (5 of 10 logged, bar 8), the entry plant 10 of 10, no plant 10 of 10 "none usable". Both the Voynich readings (ZL and IT2a undecided) and the exploratory per-glyph statements reproduce.

110 checks, 0 fail (checks.csv). Two runs of `t1466_recount2.py` and `t1466_checks.py` are byte-identical.

## What was run
- `scripts/t1466_recount.py`: pass 1, from the report and task row only, my own conventions. Frozen in `pass1/` with SHA256SUMS before the reviewed code was read.
- `scripts/t1466_recount2.py`: pass 2, my own implementation of the conventions found in the reviewed code (read only after pass 1 was frozen). Writes `recount2.md` and `recount2.json`.
- `scripts/t1466_checks.py`: compares recount2.md with the values logged in t422d.md and F481; tolerances as written in plan.md. Writes `checks.csv`.
- Data: ZL3b-n and IT2a-n, Latin Bible, from the dl folder given on the command line. The reviewed scripts were not imported or run.

## Result
| Item | Logged | Own | Match |
|---|---|---|---|
| Pages O / R (ZL, IT2a) | 42/23, 43/23 | 42/23, 43/23 | exact |
| All init and count cells, gaps, lambda points (ZL, IT2a) | t422d.md | same to last digit | exact |
| Head-line length and rest-of-line share, 4 cells x 2 texts | t422d.md | same | exact |
| Gap and lambda interval ends (8 rows, 32 ends) | t422d.md | within 4 SE + half digit | pass |
| Readings | ZL, IT2a undecided | undecided, undecided | exact |
| No-plant Latin pours 1 and 2 (cells) | t422d.md | same | exact |
| Entry plant reads entry | 10/10 | 10/10 | pass |
| No plant reads none usable | 10/10 | 10/10 | pass |
| Page-only plant reads ordinary / undecided | 5 / 5 | 3 / 7 | pass (tolerance 9.3) |
| Controls call | FAIL | FAIL | follows |
| Exploratory: recipe later share .032 = other later .032, page heads .055; count 1.53 vs 1.22; lines +29.7% | F481 | same | pass |

Notes on weak rows:
- The init lambda intervals are wide and heavy-tailed (SD of an end across seeds 1.5 to 2.0). IT2a init lambda: logged (-12.16, 13.35), own (-6.83, 9.03). This passes the stated tolerance only because of that spread, and carries no information.
- The page-only count tolerance (9.3 of 10) is the rule's pooled-binomial formula and cannot fail. The deciding content is the call: page-only reads ordinary 3 of 10 here and 5 of 10 logged, both below the bar of 8.
- Pours are deterministic offsets; only the planted words and the resampling are random. Planted-row interval ends were not checked (plan.md); planted cells were, against the SD over 20 plant seeds.

## Loader
The logged values reproduce with the committed loader as it stands (`{..}` letters kept, `[a:b]` first reading, words with any character outside a-z dropped). No earlier loader was needed. Beside it, pass 1 (which kept `@NNN;` words, took `*` as a paragraph start and used the first 2+ line paragraph as the page head) gives, ZL: O page init .500 (logged .548), R page count 1.696 (logged 1.609), O later count 1.233 (1.223), lengths 44.3 / 41.7 / 55.4 / 54.1 (43.0 / 41.4 / 52.6 / 53.7). See pass1/.

## Unstated steps (plan defects, not failing checks)
The report states none of the plant or draw parameters. The controls cannot be rebuilt from the report alone.

| Step | Stated in report? | Convention used (from the code) | Effect if taken otherwise (pass 1) |
|---|---|---|---|
| Page head | "first line" implied | First line of the page's first paragraph, which must have 2+ lines | First 2+ line paragraph: O page init .500 not .548; R page length 55.4 not 52.6 |
| Words with `?`, `@NNN;`, `'` | no | Whole word dropped (only [a-z]+ kept); a head can lose its first word | Pass 1 kept `@NNN;` words (with other differences): O later count 1.233 not 1.223 |
| Paragraph start / end | no | `<%>` or `@` locus starts, `<$>` ends, page change splits; `*` does not start one | `*` also started a paragraph in pass 1; effect not isolated |
| Lines with no valid word | no | Dropped before paragraphs are cut | Alters line counts of paragraphs |
| Page set | "B pages" | `$L=B` from each file's own header; sections `$I` read from ZL3b for both texts; ids `f\d+[rv]\d?` (fRos out) | n/a |
| `{..}`, `[a:b]`, commas, `<->` | no | Braces keep letters, first reading, comma and `<->` split words | n/a (T796 note: committed loader keeps braces) |
| Glyph units, p/f | listed in task | cth ckh cph cfh ch sh, other single letters; p/f = p, f, cph, cfh | n/a |
| Later mean | no | Pooled over all later heads of the group, not mean of page means | Page-mean version: O later init .460, count 1.541 |
| Interval | "pages resampled" | O and R pages resampled separately, 2000 draws, ends at sorted index 50 and 1949, lambda set 0 if gap 0 | n/a |
| Usable measure | "not usable" | Gap interval low end must be above 0 | n/a |
| Control reading rule | no | entry: a usable lambda low end > .5 and none with high end < .5; ordinary: all usable high ends < .5; else undecided | n/a |
| Plants | no | First word p/f word with prob .4, later words p/f word with prob .15, Latin; entry plant also on every later head of R pages | n/a |
| Pours | "pour" | 10 evenly spaced offsets (len//10) over the Latin Bible words, poured over all ZL lines then B kept | n/a |
| Bars | no | entry 8+, page-only ordinary 8+ and entry at most 1, none entry at most 1 | n/a |
| Seeds, draws | no | 2000 draws, 10 pours | tolerance uses 2000 |

## Not checked
T422f rows in F481 (out of scope). Planted-row interval ends. Per-pour readings other than pours 1 and 2 beyond the tallies.
