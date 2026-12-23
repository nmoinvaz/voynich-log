# T1487: recount of T594 (plan, written before any count)

## Read so far

`results/t594/{t594.md, plan.md, controls.md, controls.json}`, the T594, T592, T252 and T1487 task rows, F667,
`results/t252.md`, `results/t592/{plan.md, controls.md, t592.md}`, and the module docstrings only of
`t594_dropped_spaces.py`, `t592_split_size.py` and `t252_joins.py` (name and usage lines; they state no rule).
The model-text files under `results/t581` and `results/t590`, and `results/t590/pages.json`, were opened as data to
learn their format. No T594, T592 or T252 code has been opened or run. `results/t594/t594.json` is unopened.

## What is counted

1. Voynich A and B running text from `dl/ivtff/ZL3b-n.txt`.
2. Split one-offs for 22 texts (Voynich A, B; T581 seeds 910-914 and T590 seeds 950-954, A and B), at whole size and
   summed over 20 random-page draws of 4,000 words with `Random(592)`.
3. The planted control: joins in Voynich B, split one-offs, in-order and reversed adjacency, observed, expected, O/E;
   the same over the one-offs made by the planted joins alone.
4. After the control outcome, as the issue asks and labeled exploratory: the same adjacency for the 22 texts at whole
   size and over 20 draws of 4,000 words with `Random(594)`. T594 reports none of these, so they are compared with
   nothing and give no verdict on the hypothesis.

## Parse

- Pages: header lines `<fN> <! ...>`; section is `$L`.
- Loci of generic type P only. A locus is one line of the sample.
- Remove comments `<!...>` and tags `<%>`, `<$>`; `<->` and `<~>` separate words.
- `[a:b]` reads as `a`. `{xy}` reads as `xy` (the committed loader); `{xy}` deleted is the second reading.
- Words split at `.` and `,`.
- Glyphs: `cth ckh cph cfh ch sh`, then single characters. A word with `?` or `@nnn;` or a non-lowercase character is
  dropped.
- Check: words per page and per section against `results/t590/pages.json` and line lengths against the model layouts.
  Where the two disagree with this parse, the parse is changed to match, and each change is listed as an unstated step.

## Definitions

- Common: a type counted 5 or more times in the sample. One-off: counted once. Split one-off: a one-off that cuts at a
  glyph boundary into two common types.
- Draws: `order = list(range(pages))`, shuffled in place 20 times by one `Random(seed)` per text; each draw takes whole
  pages in that order until the word count is 4,000 or over.
- Planted: the spots are pairs (line, i) with words i and i+1 both common in B, in reading order; shuffled by
  `Random(5940)`; a spot is taken if neither word is used, until round(0.02 * spots) are taken.
- Adjacency: a one-off is adjacent in order if any split (a, b) occurs as consecutive words of one line; reversed for
  (b, a). Expected: 200 shuffles of words within lines, `Random(594)` per sample, each shuffle from the original line.
  O/E is observed over mean expected count.

## Tolerances

- Exact: the 44 split one-off counts, the spots (12,503), the joins (250). Text counts (22, 250 of 12,503) likewise.
- Draw-based: the planted n, observed, expected, O/E, and the planted-joins-only values. Each depends on one planting
  draw, and expected also on 200 shuffles. SE_own is the standard deviation of the value over 200 planting seeds
  (0 to 199), each with its own 200 shuffles. SE_target = SE_own (one planting draw, 200 shuffles in each run).
  Tolerance = 4 * sqrt(2) * SE_own + half of the last printed digit. Exact equality is also shown.
- Gate (planted in-order O/E >= 2): matches if both runs fail it. The distance from 2 is reported in SE units.
- `multi` in `controls.json` is not defined by the plan or report; it is compared under the reading "split one-offs
  with more than one qualifying split", with the draw-based tolerance.

## Deciding rows and verdict

Deciding: every value in F667 and `t594.md`, the 44 counts of `controls.md`, the two control outcomes and the call
(control-failed, manuscript unscored). Exploratory, checked and not deciding: `multi`, the planted-joins-only reversed
values, the reading that the dose is 2%, and every row of item 4.

**Supported** if every deciding value matches and the control outcomes and call follow. **Refuted** if one fails under
this reading, with the failing case. **Undecided** if a check cannot run.

Where a value logged by T594 needs the second `{}` reading, that reading decides and the committed one is shown beside.
Runs use `env PYTHONHASHSEED=K python3.14 -B -s`, K = 0 to 4, one process at `nice -n 10`; the outputs are compared
byte for byte.
