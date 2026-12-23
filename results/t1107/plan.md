# T1107 · Independent recount of T625's star-section paragraph cycle test

Written before any count. Inputs read: results/t625/README.md, plan.md, t625.md (the counts table
named in F698) and F698. T625's scripts, and the T385/T386 scripts it names, are not read or
imported until the pass-1 outputs are written and hashed (see "Order of work").

## Hypothesis

T625's published comparison follows from its stated rule when recomputed without its code:
paragraph openings seven paragraphs apart in the star section (`$I=S`, 25 pages) match

| Reading | Unit | Matches | Null mean | p |
|---|---|---:|---:|---:|
| ZL3b-n | whole | 1 | 1.174 (SD .988) | .7256 |
| ZL3b-n | core | 2 | 2.694 (SD 1.513) | .7762 |
| IT2a-n | whole | 1 | 1.040 (SD .928) | .6908 |
| IT2a-n | core | 3 | 2.846 (SD 1.560) | .5576 |

with 285/281 (ZL) and 291/287 (IT2a) eligible pairs, of which 160/158 and 162/160 cross pages;
292 and 298 paragraphs. Published matches across pages: 0, 1, 0, 2.

The mechanism the test targets: a scribe copying a seven-item list in rotation would open every
seventh paragraph with the same word. The alternative is chance within each page's vocabulary.

## What favors the hypothesis, what refutes it

- Favors (supported): match counts, pair counts and page-crossing counts equal the published
  ones exactly, and null means and p values agree.
- Refutes: any one of those fails, with a concrete case (paragraph pair, count, or draw value).
- Undecided: a check cannot run.
- The data can deliver both outcomes. Counts are integers and the null mean has an exact form.

## Rule, fixed before running

1. Section S: pages with `$I=S` in the file's header line, in file order.
2. Paragraph: starts at a line containing `<%>`, runs to the line before the next `<%>` or the
   page end. Opening = first readable word of the paragraph (all its lines, in order).
3. Core: remove the first and last glyph; a word with fewer than three glyphs has no core and is a
   gap. Gaps keep their paragraph index.
4. Pairs: (i, i+7) over the section-wide paragraph sequence. A pair counts as eligible when both
   have a value, matches when the strings are equal. Report crossing pairs separately.
5. Null: shuffle the openings among paragraphs within each page (gaps travel with the shuffle);
   whole and core come from the same shuffle. Statistic = match count. p = (1 + #draws ≥ observed)
   / (1 + draws). 4,999 draws with `random.Random(1107)`, as published, and 200,000 draws with
   `random.Random(11070)` for narrow Monte Carlo error.
6. Exact null mean (no draws): for a pair on the same page, sum over words of
   n_w(n_w−1)/(N(N−1)); for a pair on pages p and q, sum of n_w^p n_w^q /(N_p N_q); N counts the
   page's paragraphs including gaps. Sum over eligible positions. The exact mean is checked
   against the draws.
7. Draw-based values match if within 3 combined Monte Carlo standard errors of the published
   value: SE_pub = SD_pub/√4999 for means and √(p(1−p)/4999) for p; SE_mine from my draws; the
   combined SE is the root of the sum of squares. For the SD: SE ≈ SD/√(2(n−1)) on each side.
   Counts, pairs and crossing counts must be exact.
8. Controls before scoring: (a) a toy of three pages with a hand-counted cross-page match count;
   (b) a planted period-7 sequence yields every pair matching; (c) a sequence with all-distinct
   words yields 0 and exact mean 0; (d) the exact mean agrees with the shuffle mean within 3 SE
   on the toy and on the real data. If a control fails, stop and report; no scoring.

## Unstated parse steps and the blind choice

The plan does not say how to parse these. Pass 1 uses the choice in the blind column; the other
choice is run as a sensitivity. After the pass-1 outputs are hashed, the reviewed code is read and
its convention is listed in the unstated-steps table in README.md. The verdict is judged under the
reviewed code's convention, and every step is reported as a plan defect where the counts change.

| # | Step | Blind choice | Alternative |
|---|---|---|---|
| U1 | comma `,` inside the first word (ZL) | breaks the word | joins (comma removed) |
| U2 | `[a:b]` alternatives | take a | take b |
| U3 | word with `?` | skip it, take the next word without `?` | opening is a gap |
| U4 | glyph units for cores | sh ch cth ckh cph cfh, `{...}` and `@nnn;` are one glyph | one character per glyph |
| U5 | `{...}` ligature | kept as one glyph, text as written | removed |
| U6 | apostrophe outside braces | removed | kept as a glyph |
| U7 | `<->` and `<~>` drawing gaps | break the word | join |
| U8 | `<!...>`, `<@...>` markup, `@nnn;` before text | markup dropped; `@nnn;` is a glyph | `@nnn;` dropped |
| U9 | fRos and other non-S pages | not used (only `$I=S`) | n/a |
| U10 | gaps in the shuffle | shuffled with the items | gaps fixed in place |

The grid run is U1 × U2 × U3 × U4 (16 cells) per reading, 4,999 draws each, as sensitivity.
U5–U8 and U10 are run one at a time against the blind choice. Anything beyond this grid is exploratory.

## Order of work

1. Write this file. Record its sha256 in `results/t1107/lock.txt`.
2. Write `scripts/t1107_recount.py` (standard library only). Run controls, then pass 1.
3. Hash the pass-1 outputs into `lock.txt`.
4. Read `scripts/t625_cycle.py`, list its conventions, rerun under them (pass 2), and compare.
5. Write `checks.csv`, `README.md`, and `~/out710/REPORT.md`.

Runs are deterministic: seeds are in the code and the output carries no timestamps or paths.
