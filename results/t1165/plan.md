# T1165: independent recount of T575 (topic-change control for B's paragraph-start jump)

Issue #768. Runner: surface-laptop-4, Python 3.10.0 standard library, one process, below-normal
priority. Worktree `voynich-log-wt/t1165`, branch `runs/i768-t1165`, from origin/main 4f2cc63d.
Solver (`git log -1 --format=%h -- solver`): 73d38a1c. Not built: nothing here calls it.

## Sources used for the blind pass
`results/t575/plan.md`, `results/t575/t575.md` (README), F653 as quoted in STRUCTURE.md. I also read
`results/t556/plan.md` (a document, not a script) before writing this plan: it describes the measure
T575 imports. No script of T556, T575, T492, T453, T582 or any `scorecard`/`vx` module has been read,
imported or run. They are read only after the blind counts are committed.

## What is recounted
1. B layout from ZL (`dl/ivtff/ZL3b-n.txt`): pages, paragraphs, tokens, paragraph median and max.
2. Latin parse of `dl/bible/Latin.xml`: books, chapters, verses.
3. The glyph-mix jump: JSD across a paragraph start minus JSD inside paragraphs of 3 or more lines,
   30-glyph windows, labels shuffled within page, 10,000 draws, seed 453, one-sided.
4. Voynich B: 281 across, 913 within, JSD .1988 / .1857, effect +.0132, p .0023.
5. Arm (a) running Latin and arm (b) new chapter per paragraph, 20 seeds each (s = 0..19), with the
   Latin layout built from the same skeleton. Seed 0 of (a) must give 303/1209 pairs, +.0014, p .3255.
6. Arm (b2) and the by-section table are exploratory in T575 and are recounted last, without a bar.

## Exact values (must match)
| Value | T575 |
|---|---|
| B pages | 82 |
| B paragraphs | 478 |
| B tokens | 22,996 |
| Paragraph median / max (tokens) | 38 / 368 |
| Latin books / chapters / verses | 66 / 1,189 / 31,211 |
| Voynich across / within pairs | 281 / 913 |
| Voynich JSD across / within | .1988 / .1857 (4 decimals) |
| Voynich effect | +.0132 (4 decimals) |
| Seed 0 of (a): pairs, effect | 303 / 1,209, +.0014 (4 decimals) |
| Arm (a) and (b) mean, median, min, max effect | see draw-based table (these depend on draws) |
| Control (a) / (b) pass | true / true |
| Verdict | explained by topic (+.0132 inside (b) P5-P95) |

## Draw-based values and tolerances (fixed before any count)
Each is judged as: `|mine - T575| <= 3 x SE`, with SE from my own draws.
- Means (a, b): SE = sd of my 20 effects / sqrt(20).
- Median, P5, P95, min, max (a, b): SE = sd of the statistic over 40 reseeded replicate sets of 20
  seeds (replicate r uses `random.Random(575 + s + 1000*r)`, r = 1..40; the judged set is r = 0).
  P5/P95 by linear interpolation between order statistics (numpy default).
- Counts of p < .05 and p < .01 (of 20): SE = sqrt(20 q (1-q)), q = (k + .5) / 21, k my own count.
  The count is judged from the judged set only, with the 10,000-draw null.
- Voynich p (.0023) and seed 0 p (.3255): SE = sqrt(p (1-p) / 10000) of my own p.
- A second reading beside the judged one: the same with SE x sqrt(2), because T575's own 20-seed
  values carry draw error too. Reported, not used for the verdict.
- T575 values are those in its README (4 decimals); a value is compared after rounding mine to 4.

## Verdict rule
- supported: all exact values match and every draw-based value is within tolerance.
- refuted: any exact value fails, or any draw-based value is out of tolerance, under the conventions
  in the unstated-steps table, with the concrete case named (file:line in checks.csv).
- undecided: a check cannot run.
Convention fits made after the blind pass are labeled fitted in the README, not independent.

## Method (blind pass, from the plan text only)
- B: pages whose IVTFF header has `$L=B`, named `f<n>r` or `f<n>v` (plus a digit suffix if present).
  Paragraph starts at `<%>`, ends at `<$>`; locus `P*` lines only; words split on `.` after dropping
  `{...}`, `<...>` tags and `[a:b]` (first reading); tokens are words.
- Latin: `<seg>` text per `<div type='chapter'>`; words are runs of Unicode letters/marks, NFC,
  lowercased, then `norm` and MERGE (k,y,z to c,i,s). `norm` is not defined in the plan: first
  reading is j to i, v to u, drop anything outside the resulting 20 letters; the Latin pair counts
  and +.0014 at seed 0 are the digest that pins it.
- Layout: per page, the skeleton lists paragraphs and their lines (token counts per line); the Latin
  stream fills tokens in order; the window width for Latin is 30 x (mean Latin word length over the
  first 20,000 Latin words / mean B word length). First reading; pair counts pin it.
- Windows: two 30-glyph windows one line apart; across = the previous paragraph's body against this
  paragraph's second line (line 1; line 0 skipped); within = pairs inside a paragraph of 3 or more
  lines. First reading; the 281/913 counts pin it.
- Null: per page, shuffle the across/within labels among that page's pairs; statistic = mean JSD of
  across minus mean of within; p = share of draws at or above the observed effect (k / N and
  (k+1) / (N+1) both computed; the plan's .0023 and .3255 pick one).
- Arm (a): offsets o_0 = 30,000, o_s = randint(0, 60000 - 22996) from `random.Random(575+s)`.
- Arm (b): paragraphs from largest to smallest n (ties in page order); each takes the first n words
  of a chapter chosen with `rng.choice` among unused chapters with at least n words; then laid in
  page order.
- Arm (b2) and sections: after the verdict, labeled exploratory, no bar.

## Unstated in the plan (to be tabled in the README)
`norm`, window anchoring and glyph counting, JSD base and smoothing, tie handling of the p value,
the shuffle's draw stream, the draw order inside arm (b), `wrap_into`'s handling of a short last
line, which pages count as B, handling of `[a:b]`, `{..}`, `@NNN;`, `<->`, `<~>`, `?` and `'` in
glyph counts. Each is stated with its toggle effect once measured.

## Files
`scripts/t1165_recount.py` (stdlib), `scripts/t1165_compare.py`, `results/t1165/{plan.md,checks.csv,
unstated.csv,README.md}`. Two runs byte-identical; second run output goes to the scratchpad.
