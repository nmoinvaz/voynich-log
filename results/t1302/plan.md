# T1302 plan: independent recount of T586

Issue #905. Written before any count. Mac mini, `python3.14 -I -B`, standard library, one process,
`nice -n 10`. The issue names surface-laptop-4 and Python 3.10; the coordinator's message moved the
run here.

## What was read before this plan

`results/t586/plan.md`, `t586.md`, `controls.md`, and F685 in `findings.csv`. A search for `F685`
also printed rows F319, F320, F321, F699, F710, F713, F714 and F1363. F1363 names parse steps of
T658 (paragraph starts, unreadable first words, pages without a Currier label). The first pass below
does not take its `?` rule from that row. No T586 or T549 script, JSON, CSV or log was opened. I hold
no memory of T586's code. No file of `t130_133`, `t325`, `t327` or `vx` has been opened.

## First-pass parse (my choices where the plan is silent)

Source: `dl/ivtff/ZL3b-n.txt`.

| Step | Choice | Stated by T586? |
|---|---|---|
| Section | page header `$L` = A or B; other pages left out | partly |
| Running text | every locus whose type letter is `P` (P0, P1, Pb, Pc, Pr, Pt) | "`P` loci" |
| Comments, tags | `<!...>` removed; `<->` and `<~>` break words; `<$>` removed | no |
| Alternatives | `[a:b]` reads `a` | no |
| Braces, apostrophes | `{` `}` `'` removed | no |
| Word break | `.` and `,` | no |
| Unreadable `?` | kept as an ordinary symbol, words kept | no |
| Glyphs | `@nnn;`, `cth ckh cph cfh ch sh`, else one character | partly |
| Line | holds at least one word; an empty line leaves the sequence | partly |
| Paragraph position 0 | line has `<%>` or is the first running line of its page | yes |
| Pair | adjacent lines of one page | yes |
| Gallows-initial | opening in `k t p f ckh cth cph cfh` | yes |

A variant grid changes one step at a time and prints the exact counts: `?` words dropped, `?`
characters dropped, paragraph start also at `@`/`*` loci, `P0`-type loci only, empty line breaks the
pair, last alternative read.

## Measures

Pair tables, plug-in MI in bits, same-glyph removal, subsets, gallows 2x2, top-successor share, cell
excess and shares as T586's plan defines them. "Top ten share of positive excess" is the sum of the
ten largest positive excesses over the sum of all positive excesses.

Null: line order shuffled within each page, `random.Random` seed 1302, **20,000 draws** (ten batches
of 2,000). Each line keeps its own glyphs and paragraph position. Cell expectations are also computed
exactly: sum over pages of `(n_x n_y - n_xy) / n`. O/E and E use the exact value.

Shuffled datasets for the 95th percentile: 4,000 further draws (seed 13021) against the pooled null.

Planted habit: 400 datasets per section (seed 13022). Walk a shuffled page from the top; where line i
opens with `d q s o t` and a draw is under .4, swap a randomly chosen line after i+1 that opens with
`q sh ch p y` into place i+1 (nothing to do if line i+1 already opens so). Found: all five cells in
the top ten by excess, their summed share of total excess >= .5, MI z >= 4, concentration above the
95th percentile of the shuffled datasets.

Power check (not deciding): 200 subsamples of inside-paragraph pairs at the across-start size, each
scored against the same subsample size of inside pairs in the null draws.

## Tolerances

SE is the Monte Carlo standard error of the value **at T586's draw count**, estimated from my draws.
The centre is my pooled value. Each tolerance adds half a unit of the last printed digit.

| Value | Match rule |
|---|---|
| pair counts, cell counts O | exact |
| top-successor share of the data | exact at the printed two decimals |
| MI z, successor z | 3 SE, SE = sqrt((1 + z g1 + z^2 (g2+2)/4) / 2000); g1 skew, g2 excess kurtosis of the null |
| cell and gallows O/E | 3 SE, SE = (O/E) sd / (E sqrt(2000)) |
| null mean of the successor share | 3 SE, SE = sd / sqrt(2000) |
| top-ten share of positive excess, data | 3 SE, SE = sd of the value over the ten batch nulls |
| shuffled 95th percentile (200 datasets) | 3 SE, SE = sd over 2,000 resamples of 200 from my 4,000 |
| planted found k of 20 | 3 SE, SE = sqrt(20 p (1-p)), p = (found+.5)/401 |

## Deciding rows

1. Same-page pair counts A 1,443 and B 2,384.
2. Opening MI z with same-glyph pairs removed, A and B (8.5, 14.4).
3. Observed count and O/E of o>q, q>ch (A) and d>q, q>ch, q>sh (B), and the O/E of their reverse
   cells ("near 1").
4. Gallows over gallows, same-gallows and other-gallows: count and O/E ("class-wide").
5. MI z: later->later, line 1->later, across a paragraph start, A and B.
6. Top-ten share of positive excess, data and shuffled 95th percentile.
7. Top-successor share, data and null mean.
8. Last glyph to next opening inside paragraphs, MI z.
9. Planted habit found, A and B.

Every other number in `t586.md` is compared and marked not deciding. The F325 reproduction needs
T325's own null, so it is recomputed only after the code is read, not deciding. "Repro stage rerun,
equal to 1e-15" concerns the coordinator's rerun and is not checked.

## Decision

supported: every deciding value matches under the reviewed code's convention. refuted: one fails under
that reading; the README names the case. undecided: a deciding check cannot run. Steps the plan left
open go to `unstated.csv` with their effect.
