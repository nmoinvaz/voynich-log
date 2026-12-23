# T1352 plan: recount of T204 (issue #955)

Written and pushed before any count.

## Independence

Read so far: issue #955, the T204 section of results/t201_205.md (lines 33 to 46), T204's
tasks.csv row and F206. Looked at data file names, hashes, the IVTFF header and locus-type tallies,
pliny/SOURCE.md and a few Latin Bible verses. Not opened: T204's scripts or logs. I have no memory
of T204's code.

The issue names surface-laptop-4 and Python 3.10. The coordinator assigned the run to the Mac mini
with python3.14, standard library only, `-I -B`, one process, nice 10.

## Data

| File under dl/ | sha256 (first 16) |
|---|---|
| ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b |
| bible/Latin.xml | 5bba9f75c06858a2 |
| apicius/apicius1.shtml to apicius5.shtml | d22ef5f8, 23a308a1, aa4768f7, 38db70d8, 4ce5a7c9 |

## What is counted

The eight rows of the T204 table: paragraphs, JS first vs later (length-matched), null mean and p,
for Latin, Latin with Apicius first lines, Voynich A and Voynich B, each with the null as ruled and
size-matched.

## Parse steps (my convention where T204 leaves it open)

Voynich:

1. Page language is `$L` in the page header. A and B are kept apart.
2. Text lines are loci whose type has `P` (all of P0, P1, Pb, Pc, Pr, Pt).
3. A paragraph starts at `<%>` and ends at `<$>`, on one page.
4. Inline `<...>` tags are removed. `<->` and `<~>` split words. `[a:b]` takes `a`. Braces and
   apostrophes are dropped, their letters kept. `@nnn;` codes become one placeholder glyph.
5. Words split on `.`, `,` and space. A `?` stays as a glyph. Each EVA letter is one glyph,
   lowercased.
6. Paragraphs with 3 or more lines are kept, counted before word removal.
7. Words containing `p` or `f` are removed. A paragraph whose first line or whole rest is left
   empty stays in the paragraph count and adds nothing on the empty side.

Latin control (source and build are unstated):

8. One paragraph per Vulgate chapter in bible/Latin.xml: lowercase letter words, cut into lines of
   8 words. Chapters with 3 or more lines.
9. Positive control: each first line is replaced by the next 8 words of the Apicius text (tags
   stripped, files in order, cycling).

Statistic:

10. Each word gives its glyph pairs with an edge symbol at both ends. Pairs are pooled over all
    paragraphs, separately for first lines and lines 2 on.
11. Length weighting: each later word of length n gets weight (first-line words of length n) /
    (later words of length n). Lengths are glyph counts.
12. JS divergence in bits, no smoothing.
13. Null, 200 draws: in each paragraph one random line from 2 on acts as the first line, against
    the other lines 2 on, reweighted the same way. The true first line is left out.
14. Size-matched: in each draw the drawn words are shuffled and cut to the number of true
    first-line words.
15. p = (1 + draws with null >= observed) / 201. Seed `random.Random`, fixed per row.

## Tolerances

| Value | Tolerance |
|---|---|
| Paragraph counts (232, 417, 1,499) | exact |
| JS first vs later | equal at 4 printed decimals |
| Null mean | 4 * sqrt(2) * own SE + 0.00005, own SE = sd of draws / sqrt(200) |
| p printed .005 | own p also at the floor 1/201 |
| Other p (.990) | 4 * sqrt(2) * sqrt(p(1-p)/200) + 0.0005, p = own p |

T204 reports no SE, so SE_target equals own SE (both 200 draws).

## Deciding rows

All of these decide: all eight table rows (count, JS, null mean, p) and the F206 copies of them.
Calls: A and B p < .01 in both null forms; Latin p >= .05; Apicius p < .01.

## Decision

- supported: every deciding value matches and the calls follow.
- refuted: one fails under T204's convention, with a concrete case.
- undecided: a check cannot run.

My first-pass counts under the steps above are committed before any T204 code is read. Where the
reviewed code took another convention on an open step, I list it in unstated.csv with its effect
and judge the numbers under the code's convention.
