# T1289 plan: recount of T376 (written before any count)

## Inputs
- `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`; SHA-256 recorded in the output.
- Read before counting: issue #892, T376's row in `tasks.csv`, the two T376 reports, F384 and F390.
  Seen in passing: the F390 row names later review scripts (`scripts/t1032_x376*.py`, F1115). Not opened.

## What is counted, and the parse (blind first pass)
- Loci: paragraph text only (locus type `P*`). Labels, circles and radii are left out.
- A first line is a P line holding `<%>`. Every other P line is a body line.
- Cleaning: drop `<!...>`, `<%>`, `<$>`; `<->` and `<~>` separate words; `[a:b]` keeps the first
  reading; braces are removed; `.` and `,` both separate words; a word with any character outside
  a-z (`?`, `@nnn;`, apostrophe) is dropped.
- Glyph units, longest first: `cth ckh cph cfh ch sh`, then single letters. So `p` and `f` do not
  count the `p`, `f` inside `cph`, `cfh`.
- Currier language from the page header `$L`. A+B is the pages with `$L` A or B, pooled. A and B
  rows use their own pages for both word lists.
- First-line words with g: tokens from first lines holding unit g. Body words likewise.
- Swap: replace every unit g in the word by x. x runs over every other glyph unit seen in the text.
- Attested: the string occurs as a body-line word in the same page set. A body-line word needs
  another body token (leave one out).
- Shares are token-weighted. Best and second are the two highest swap shares.
- Rule: g is a display form of x if tokens >= 30, share(x) >= .5, share(x) - share(next) >= .15 and
  share(x) - share(written) >= .15, all on unrounded shares.
- Planted control: paragraph words of the Latin Vulgate (`dl/bible/Latin.xml`, from the start, lower
  case, a-z) are poured in order into the A+B paragraph line lengths; every `c` in a first-line word
  becomes `K`. Same count with g = `K`. It passes if the rule gives K = c.
- F390's plain claims: body-line p and f swaps (same count over body words).

## Tolerances
- Token counts and word counts: exact.
- Shares: equal after rounding to an integer percent (half up). Point gaps (+32, +35, +40): equal to
  the integer difference of the printed percents.
- Named partner: it has the printed share at printed precision and is at its printed rank by
  unrounded share; where two partners print the same percent either order passes.
- Draw-based values (only F390's placebo, 1/98, if reproducible): within 3 Monte Carlo standard
  errors, sqrt(p(1-p)/n) from my own draws of p.

## Deciding rows
- Deciding: every number in the issue's hypothesis (ZL first-line p, f, cph, cfh: tokens, written,
  two partners; ZL body p, f: tokens, written, t, k; IT2a first p, f and body p shares; IT2a f
  written, k, t); F384's control K -> c 72%, next s 8%, and the control passing in ZL and IT2a;
  F384's verdict that no A+B display glyph has a partner under the rule, in ZL and IT2a.
- Not deciding (reported): all A and B rows, IT2a cph and cfh, IT2a control figures, F390's other
  claims (point gaps, planted classes, placebo).

## Decision rule (issue #892)
supported if every deciding value matches; refuted if one fails under the adopted reading, with a
concrete case; undecided if a check cannot run.

## Steps
1. Commit this plan and push.
2. Blind first pass `scripts/t1289_recount.py`; commit and push its output.
3. Only then read T376's and T375's code; list each unstated step with its effect in `unstated.csv`,
   adopt the reviewed convention, judge under it. Tolerances above are not changed.
4. Run twice, `cmp` the outputs.
