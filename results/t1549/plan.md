# T1549 plan: recount of T071 (edge MI over within-word MI)

Written before any count. Checkout `3b523fee` (the task says eb4775df; the sprite checkout shows `3b523fee`).
Mechanism framing: a 15th-century scribe wrote a glyph stream and left gaps. The question is whether the
letters on the two sides of a gap are linked as strongly as letters inside a word.

## Claim under review

T071 / F066: R = (edge MI excess across a space) / (within-word adjacent-glyph MI on the same pair
cells) is A 0.08, B 0.14, Timm 0.01, Latin 0.04, Italian 0.09, German 0.07, Finnish 0.04,
Vietnamese 0.06, random re-cut Latin 0.98. Gates: stream-cut (R >= 0.8 x control R, printed >= 0.79)
False for A and B; word-like (R <= max of the 5 languages, printed <= 0.09) True for A, False for B.

Sources used: `results/t071.md`, `results/t070.md`, `results/t045.md`, the T071/T070/T045 rows of
`tasks.csv`, the F066 row of `findings.csv`, and the docstrings (first lines only) of
`t071_stream_cut.py`, `t045_separators.py`, `vx.py`. Nothing else was opened before counting.

Docstring text used (printed with the awk command from the task):
- t071: "R = edge MI excess / within-word adjacent-glyph MI; random re-cut Latin as positive control."
- t045: "boundary-glyph coupling and hapax share".
- vx: lines() = ZL paragraph lines with page, line, lang (A/B/None), EVA words; timm() = Timm words;
  bible(name) = words of a Bible text, first 60k words; pages(units, size) = fixed-size pseudo-pages for shuffles.

## What favors / refutes

- Favors "T071's values follow from its stated rule": my independent counts, under the conventions the
  reports and docstrings fix, reproduce every deciding value within tolerance and the four gates
  and the call (A word-like, B slightly above all languages, spaces are real boundaries, control near 1).
- Strongest alternative: the logged values come from a convention the reports do not state (loader,
  page size, line crossing, comma handling, "same pair cells"), so a plain reading does not reproduce them.
  Then the verdict is judged under the code's convention (stage 2) and the gap is listed as a plan defect.
- Refutes: a deciding value that fails under the code's own conventions, or a gate that flips.

## Two stages

1. Stage 1 (`scripts/t1549_count.py`): my own reading of the stated rule, with the conventions listed
   below. Output `results/t1549/stage1_counts.csv` is saved before the reviewed scripts are read.
   Alternative conventions are run as labeled variants, all fixed here.
2. Stage 2: after stage 1 is saved, read `t071_stream_cut.py`, `t045_separators.py`, `vx.py`; list every
   convention that differs; recount under the code's convention (`scripts/t1549_recount.py`) and judge
   that. Draw counts of the target are read from the code and put in `checks.csv`.

## Stage 1 conventions (primary) and variants

| Step | Primary | Variants run |
|---|---|---|
| Voynich source | `dl/ivtff/ZL3b-n.txt`, locus type `P` lines only, pages with `$L=A` / `$L=B` | none |
| Word separators | `.` and `,` split words; `<->` `<~>` split words | comma joins (`c`) |
| Inline markup `<...>` | removed | none |
| `[a:b]` | first alternative | none |
| `{...}` | letters kept | letters deleted (`d`, the T796-era note) |
| `@NNN;` | one glyph per code | none |
| `?` | word with `?` dropped | none |
| apostrophe | removed | none |
| Glyph units | `cth ckh cph cfh ch sh` are one glyph each (longest match), other letters single | single letters (`s`) |
| Pairs | consecutive words in the flat page word list (line end counts as a space) | within-line pairs only (`l`) |
| Bibles | whole text in order, lowercase, letters only (`str.isalpha`), NFC, first 60,000 words | Vietnamese-tok.xml (`vt`) |
| Bible pseudo-page | 150 words | none |
| Timm | non-`#` lines, whitespace split, pseudo-page = 29 lines (file header `lines_per_page=29`) | none |
| Edge MI | plug-in MI in bits of (last glyph of word i, first glyph of word i+1) | none |
| Shuffle baseline | mean over 500 shuffles of word order within each page, same MI | none |
| Excess | edge MI - shuffle mean | none |
| Within-word MI | plug-in MI of adjacent glyph pairs inside words, all pairs (W1) | W2: table restricted to row glyphs that occur word-finally and column glyphs that occur word-initially; W3: sum of W1 cell terms over the cells seen in the edge table |
| Random re-cut control | Latin letter stream (spaces removed), cut by a random permutation of the original word lengths; 30 draws, seeds 0..29 | none |
| R | excess / within-word MI | per variant |
| Seeds | `random.Random(i)`; sorted iteration; hash seeds 0..4 compared | none |

## Tolerances (fixed now)

Rounding half-widths: edge MI, excess, within MI: 0.0005. R: 0.005.

| Class | Values | Rule |
|---|---|---|
| Exact | line, word and glyph counts; observed edge MI (bits, T045 table); within-word MI (T071 table) | my value rounded to the printed digits equals the printed value |
| Draw-based | shuffle baseline, excess; control edge excess, control within MI, control R; R for real texts (it uses the excess) | abs diff <= 4 x sqrt(SE_t^2 + SE_o^2) + half last printed digit |

- SE_o of a shuffle mean = SD of my 500 shuffled MIs / sqrt(500).
- SE_t of the target = SD of my shuffled MIs / sqrt(n_t), with n_t the draw count the target's code ran
  (stage 1 assumes n_t = 500; stage 2 uses the code's number).
- R for real texts: SE_R = sqrt(SE_t^2 + SE_o^2) / within-word MI; tolerance 4 x SE_R + 0.005.
- Control: the target is one draw. SE_t = SD over my 30 re-cuts (the SD of one draw); my value is the mean
  of 30 draws, SE_o = SD / sqrt(30). Same formula. The control R uses the SD of R over my 30 draws.
- A p or share at 0, 1 or the 1/(draws+1) floor: pooled SE (none expected here).
- Gates: outcome must equal the logged outcome. A gate whose value lies within tolerance of its
  threshold is reported as "marginal", not as exact. Thresholds: stream-cut 0.8 x control R; word-like
  max R of the 5 languages (Latin, Italian, German, Finnish, Vietnamese).
- Hash order: report over PYTHONHASHSEED 0..4; the script sorts all keys so the spread should be 0.

## Deciding rows

Edge MI (bits), edge excess, within-word MI and R for A, B, Timm, the five languages and the control;
the four gate outcomes; the call (A word-like, B above every language, spaces are real boundaries).

Not deciding: hapax share (T045), the 8-measure agreement and the 1:1, 4:1, 12:1 cipher table (T070,
needs the Naibbe cipher, not part of T071's R), the T045 separator verdict. T070's +0.089 threshold is
not used. The reports print no line or token counts, so my counts are recorded but have no target.

## Verdict rule

supported: every deciding value matches under the stage-2 convention and the gates and call follow.
refuted: one deciding value fails under the code's convention, with the concrete case.
undecided: a check cannot run. Results from stage 1 vs stage 2 are both reported.
