# T1351 plan: recount of T159

Written before any count. Sources read: the T159 section of results/t156_161.md (lines 36 to 46), the
T159 row of tasks.csv, F161 in findings.csv and issue #954. Neither scripts/t156_161.py, its imports
nor T159 logs have been opened. I have no memory of T159's code from an earlier task.

Before this plan I only surveyed the input format: ZL3b locus types, page `$L` tags, markup
characters, and the file names and dates under dl/.

## Data

- Voynich: dl/ivtff/ZL3b-n.txt.
- Latin: dl/bible/Latin.xml. The report and task row name no Latin source, so this is my choice.

## Parse steps

1. A page's language is its header's `$L` (A or B). Pages without it are skipped.
2. Lines: every locus of generic type P (P0, P1, Pb, Pc, Pr, Pt), in file order.
3. Paragraphs: `<%>` opens one, `<$>` closes it. A paragraph does not cross a page. A P line met with
   no open paragraph opens one.
4. Text: drop `<!...>` comments, `<%>` and `<$>`. `<->` and `<~>` separate words. `[a:b]` keeps the
   first reading. Braces are removed, their content kept. `@nnn;` stays as one glyph of its word.
5. Words: split at `.` and `,` and spaces. Words holding `?` are dropped. Empty lines are dropped.
6. Paragraphs with fewer than 2 lines are dropped.

## Measure

- First set: pooled words of each paragraph's first line, without that line's first word.
- Later set: pooled words of lines 2 on, all words.
- JS divergence in bits between the two relative word frequency distributions.
- "No p or f": words holding `p` or `f` are removed from both sets after the first word is excluded.
- Null: 200 draws. Each draw picks one line per paragraph uniformly as "first" (its first word
  excluded), the other lines as later. Null mean is the mean of the 200 values.
  p = (1 + draws with JS >= observed) / 201.
- Seed: random.Random(1351), one stream per row in table order. T159's seed is unstated.
- Latin control: seg text in file order, lower-cased runs of letters as words, cut into 8-word lines,
  5 lines per paragraph, the first 700 paragraphs. All words kept. The last three choices are mine.

## Tolerances

- JS values: |recount - target| <= 1e-12 against the full values on line 46 (summation order only),
  and equal at the 3 decimals printed in the table and F161.
- Null means: within 4 * sqrt(SE_target^2 + SE_own^2) + 0.0005, where SE_own = sd(null)/sqrt(200) and
  SE_target = SE_own * sqrt(200/200) = SE_own.
- p values: a target at the floor 1/201 and an own p at the floor match. Otherwise within
  4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit (0.0005 for 0.771 and 0.005,
  0.005 for F161's 0.77), with SE_own = sqrt(p(1-p)/200) from the own p and SE_target = SE_own.

## Deciding rows

Every number in the table, line 46 and F161 decides: the 5 JS values, 5 null means and 5 p values.
The calls decide too: p < 0.01 on all four Voynich rows, and p >= 0.05 on Latin.

## Decision rule

- supported: every deciding value matches and the calls follow.
- refuted: one fails under the reviewed code's reading of the unstated steps, with a concrete case.
- undecided: a check cannot run.

A step left open here (Latin source and layout, above all) takes the reviewed code's convention once
my counts are committed and pushed. Each goes in results/t1351/unstated.csv with its effect.
