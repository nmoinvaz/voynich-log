# T1197 plan: recount of T637 (GC2a line starts)

Issue #800. Written and pushed before any count. T637's scripts, and the T632, T635, T442 and T586 scripts they
import, have not been opened.

## Inputs

- `dl/ivtff/{GC2a,ZL3b,IT2a}-n.txt`.
- Read as documents: T637's `README.md`, `plan.md`, `t637.md`; F715; the T632, T635, T611, T626, T586 plans.
- Read as data: `results/t442/t442b_tables.json` (pooled v101 to EVA), the ZL and IT2a table columns of
  `results/t442/t442b_map.md` (controls only), `F.all.top10` of `results/t586/t586_{A,B}.json` (the ten pairs).

## Run

`scripts/t1197_recount.py` (stdlib, Python 3.10, one process, below-normal priority) computes the values.
`scripts/t1197_compare.py` sets them beside `t637.md` and writes `checks.csv`. Two runs must be byte-identical.

## Parse, first pass (from the documents; conventions they leave open are marked *)

- Pages: every `<f...>` header, `$L` is the section, `?` without it.*
- Lines: loci of type P (any marker). `<!...>` comments and `<%>`, `<$>`, `<@...>` tags removed.*
- Words split at `.`, `,`, whitespace, `<->`, `<~>`. `[a:b]` takes `a`. Braces and apostrophes dropped, contents kept.*
- ZL and IT2a: a word is readable if it is all a-z.*
- GC: a unit is `@NNN;` or one character. A word is readable if every unit has a mapped EVA string.
- Opening: first glyph of the first readable word, glyphs `cth ckh cph cfh ch sh` else one letter.
- A line with no readable word is dropped. Paragraph starts at a page change, an `@` marker or `<%>`; the start of a
  dropped line passes to the next kept line.*
- Share: openings / all kept words with that initial. Expectation: sum of k/n over lines. z by the sum of p(1-p).
- Adjacent pairs: consecutive kept lines on one page, lower line not first of its paragraph. MI in bits over pairs
  with unequal openings. Null: kept lines shuffled within the page, paragraph role travelling with the line.
- Pair expectation: eligible ordered pairs of distinct lines / page lines, summed over pages.

## Values judged

- Exact (match at printed precision): every count, share, expectation, analytic z, relative change, pass mark, O/E,
  and the loss table. Controls: word agreement (.918 / 19,719, .914 / 18,299) and 685 of 36,663 unreadable.
- Draw-based, four values: MI z and null MI mean for A and B.

## Tolerances (fixed now)

- My draws: 50 independent batches of 2,000 within-page shuffles per section, `random.Random("1197:<section>:<batch>")`.
- My value: from the pooled 100,000 draws (population SD).
- MC standard error of a value: the SD of that value over my 50 batches, i.e. the error of one 2,000-draw estimate,
  which is what T637 printed.
- Match: `|T637 - mine| <= 3 * SE`, for each of z(A), z(B), mean(A), mean(B) with its own SE. The numbers come out of
  the run; the rule above does not change.

## Verdict

- supported: every exact value matches and all four draw-based values are within tolerance.
- refuted: one fails under the stated reading, or under the reviewed code's convention where the plan leaves a step
  unstated, with a concrete case.
- undecided: a check cannot run.

After the first pass is pushed, T637's code and what it imports are read. Any convention of theirs that differs is
listed in the README's unstated-steps table with its effect, and the numbers are judged under it. Those are fitted
conventions, not independent confirmation.
