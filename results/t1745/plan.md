# T1745 plan: recount of T316 (first glyphs of consecutive lines)

Written before any count. No `scripts/t316*`, `scripts/t310*` or their imports opened. Inputs read: `results/t316.md`
(its `results/t316.log` is empty, 0 bytes), the T316 row, F319, STRUCTURE.md, ivtff headers. The T310 task row and
report were not read (the rule names only the T316 row), so the T310 scribe is not rebuilt in the blind pass.

Commit and push: not possible (no credentials, instructed to commit nothing). Plan is saved on disk with mtime
before `blind.csv`; `scripts/t1745_recount.py` hash is recorded in README.md.

## Hypothesis
T316's printed values follow from its stated rule when recomputed independently.

Favors it over the strongest alternative (a loader or convention difference moves the numbers): exact pair counts and
MI, null and z inside tolerance under one convention. Refutes it: a deciding value outside tolerance under every
convention that is stated or that the reviewed code later turns out to use. Abstain (undecided): a deciding check
cannot be run.

## Stated rule rebuilt
- Data: `dl/ivtff/ZL3b-n.txt`; page language from `$L=A` / `$L=B`.
- Paragraph lines inside a paragraph, first line dropped. Symbol: first glyph of the first word (acrostic) or last
  glyph of the last word (telestich).
- Statistic: plug-in mutual information (bits) of (symbol of line i, symbol of line i+1) over consecutive pairs whose
  symbols differ. Marginals taken from the kept pairs.
- Null: lines (after the first-line drop) shuffled within paragraph, 500 draws; pairs with equal symbols removed after
  each shuffle; z = (obs - mean)/sd of the draws (population sd).
- Planted: Pliny NH books 20-27 letters mapped by frequency rank to the language's symbols (many-to-one), clean and
  with 20% of lines unchanged. Negatives: scribe text, B pages, first line dropped, seeds 101-120.

## Unstated steps (primary convention fixed now; grid reported blind; reviewed code's convention taken after reading it)
| # | Step | Primary (blind) | Grid alternatives |
|---|---|---|---|
| U1 | Paragraph unit | lines from a `<%>` line to the next `<$>` line, locus type P, within one page | locus chain (`@`/`*` start, `+` continue, `=` end), P loci only |
| U2 | Language of a page | `$L` of the page header, A or B only | none |
| U3 | `{...}` | content deleted (loader as logged, before T796) | letters kept |
| U4 | `[a:b]` | first reading | second reading |
| U5 | Words | split on `.` and `,`; `<...>` tags removed; apostrophes removed; `<->` and `<~>` dropped | none |
| U6 | Words with a character outside a-z after cleaning (`?`, `@nnn;`, digits) | line kept, its symbol None, no pair through it | first/last all-a-z word used; or raw glyph kept (`?` is a symbol) |
| U7 | Glyph units | cth ckh cph cfh ch sh are one glyph, left to right greedy | single letters (one extra cell) |
| U8 | MI of pairs | plug-in, log2, marginals of kept pairs | none |
| U9 | z sd | population sd of 500 draws | none |
| U10 | Null seed | `random.Random(1745)` per cell | none; spread shown by a second seed |
| U11 | Planting order | Pliny letters (a-z, j->i, v->u) read in order from seed-chosen start across kept lines of the language in page order | none |
| U12 | Planting map | letters ranked by frequency, symbols ranked by frequency, rank r -> symbol r mod n_symbols | clamp min(r, n-1); proportional r*n//L |
| U13 | Planted ends | the same letter replaces first glyph and last glyph of a planted line | none |
| U14 | 20% unchanged | each kept line left unchanged with p .2, same lines for both ends | none |
| U15 | Planted seeds | 10 seeds per cell (1745..1754); SD across seeds is the planted SE | none |
| U16 | Negatives | stand-in scribe: B kept lines with the first glyph (acrostic) or last glyph (telestich) redrawn independently from B's empirical distribution of that end; seeds 101-120; 500 draws | the real T310 scribe, only after reading its script, labeled post-blind |

## Tolerances (all fixed now)
- Exact to last printed digit: pair counts (A/B x acrostic/telestich: 1,028 / 1,345 / 839 / 1,101), observed MI (4 decimals).
- Null mean: |own - target| <= 4 sqrt(SE_t^2 + SE_o^2) + 0.00005, SE = sd_null/sqrt(500) for both, sd_null from own run.
- z: |own - target| <= 4 sqrt(SE_t^2 + SE_o^2) + 0.005, SE = sqrt((1 + z^2/2)/500), each with its own z.
- Planted z (8 rows): SE_o = SD across the 10 seeds; SE_t taken equal to it (one seed). Tolerance 4 sqrt(2) SD + 0.005.
  Planted pair counts and MI are not deciding (seed dependent).
- Negative gate (acrostic 1/20 >= 3, telestich 0/20): pooled rule, pbar = (h_t + h_o + 1)/(40 + 2),
  SE = sqrt(pbar(1 - pbar)/20) each; tolerance 4 sqrt(2) SE (in share). Gate outcome: <= 2/20 per end.
- Negative max z (3.93 and 2.61): 4 SE rule on z, deciding only if the real scribe is rebuilt after reading; with the
  stand-in it is reported, not decided.
- Hash seeds 0 to 4: the script uses no set or dict order in any count (lists and sorted keys); run under
  PYTHONHASHSEED 0..4 and compare outputs byte for byte.

## Deciding rows
1. Four pair counts (exact). 2. Four observed MI (exact). 3. Four null means. 4. Four z.
5. Eight planted z and the gate (all >= 3). 6. Negative gate counts and gate outcome per end.
7. Calls: Voynich any of four z >= 3 (A and B acrostic yes), telestich not >= 3, Verdict supported.

## Calls
- supported: every deciding value matches under the primary convention, or under the one convention the reviewed
  code uses (named), and the gates and call follow.
- refuted: a deciding value fails under all conventions, with a concrete case (file:line of the failing check).
- undecided: a check cannot run. Stand-in negatives alone make rows 6 (max z) non-deciding, not undecided.
- Positive control (planted z >= 3 in all 8 runs, before the manuscript's own z is scored) is run and printed first.
  If it fails, the Voynich z are not scored.
