# T766 plan: do ring and circle starts carry the line-start glyph shares? (issue #369)

Written and committed with the script and fixture before any ring-start share, odds or interval. Computed before it, and only these: the fixture and four mutations, the unit counts (`count.json`), and the power gate, which uses mid-line words, unit counts and the line-start odds, never a ring start's glyph.

## Question

Continuing paragraph lines open on y, t and ch more than other words do (T685). The opening pairs need a run of text, since ring and circle starts do not carry them (T737). If the line-start shares belong to any fresh start of writing, ring and circle loci should open on y, t and ch like line starts. If they belong to starting a line at the margin, they should open like mid-line words.

## Units (ZL3b-n primary, IT2a-n beside, same code)

Loci come from the IVTFF headers through `t726_labels.LOCUS`; text is cleaned as T726 does (`[a:b]` read as `a`, tags and `{}` removed, comma and `<->` as breaks). A word is a token of plain a-z. Its glyph is the first of `vx.glyphs` (so `ch` is one glyph, as T685). A hit is a word opening on y, t or ch.

* Ring starts: the first word of each locus of type R (Ri, Ro) or C (Cc), as T737. A locus whose first token is not plain a-z has no first word and is dropped. The 9 `+` Cc continuation loci stay in.
* Line starts: the first word of each continuing paragraph line, a P locus that is not a paragraph start (marker `@` or `<%>` text marks a start), same readable-first-token rule. This is the rule of T759's `lines()`.
* Mid-line words: every later plain a-z token of a P, R or C locus, so ring text contributes its own later words. Label loci are not mid-line.
* Label starts (beside): the first readable word of each L locus.
* Stratum: the page. A comparison uses the pages that have both of its kinds.

Check against T737 before scoring: loci, unreadable, pages and type counts of rings must equal `results/t737/count.json` in both readings (they do, `count.json`).

## Statistic

The share of hits, and the Mantel-Haenszel odds across pages of kind A against kind B: sum of a_i(n_Bi - b_i)/n_i over sum of (n_Ai - a_i) b_i/n_i, where a_i and b_i are the hits and n_i the pooled unit count on page i. Interval: 2,000 page-bootstrap draws (pages with both kinds resampled with replacement), `numpy.random.default_rng(766)`, percentiles 2.5 and 97.5.

* Ring against mid-line words: all ring pages (28 in both readings).
* Ring against line starts: the ring pages with continuing lines (10).
* Premise, beside: line starts against mid-line words on the ring pages and on all pages.

## Power gate (first)

The planted odds are the line-start odds against mid-line words over all pages with line starts (MH, printed with its interval). For each of 20 copies per reading (`Random(766)`), every ring page's ring hits are redrawn Binomial(ring units, q) where q has the page's mid-line odds times the planted odds. Mid-line words are the observed ones. A copy is detected when the bootstrap interval of its ring-against-mid-line odds is above 1. Fewer than 16 of 20 detected is untestable. The 20 copies at the page's own mid-line share (odds 1) give the false-positive count. The gate reads no ring-start glyph.

## Call (ZL3b, primary)

| Call | Rule |
|---|---|
| untestable | gate detects fewer than 16 of 20 |
| margin-only | ring starts do not exceed mid-line words (interval does not lie above 1) |
| any-start | ring interval against mid-line words above 1 and the interval against line starts includes 1 |
| mixed | otherwise (ring exceeds mid-line words but the line-start interval lies below or above 1) |

IT2a is scored the same way and does not change the ZL3b call. Ring against line starts rests on 10 pages, so its interval will be wide, and "includes 1" is easy to meet there. The call applies the rule as written and the table states the width.

## Beside (descriptive, no call; fixed here)

* Each of y, t and ch alone, for every comparison.
* Mid-line words from paragraph lines only; ring starts without `+` loci.
* Label starts against mid-line words and against line starts; ring starts against label starts.

## Fixture and run

Toy IVTFF text with all four unit kinds: first-token rule, `<%>`, `+`, `*`, `=` and `@` markers, unreadable tokens, `<->`, brace and bracket cleaning. Hand-counted rows, MH by hand (including zero-denominator), bootstrap repeatable, nine verdict cases, the 16 of 20 threshold, the planting mean and zero share. `--mutate=cut` (15 of 20), `union` (hit on y only), `mid` (first word counted as mid-line) and `cont` (paragraph starts count as line starts) each fail it. Phases `fixture`, `count`, `gate`, `score`, `report`, `plot`; gate and score run per reading in parallel at nice 10 (two processes).
