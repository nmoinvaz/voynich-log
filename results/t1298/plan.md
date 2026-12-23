# T1298 · Independent recount of T611's y-word line-start shares

Reader: a runner who did not write T611 or T583. Sources read before counting: results/t611/plan.md,
README.md, t611.md and F692. Python standard library only. T611's and T583's scripts and logs are not
opened, imported or run until stage 1 is written and hashed (see "Order of work").

## Hypothesis
T611's counts (A 704 y-words, 231 opening lines; B 972 and 355), its paragraph-line shares (later lines
A 37.07%, B 41.35%; first lines A 3.37%, B 4.69%), null shares, z scores, the t and ch rows and the
top-ten excess shares (A 33.511%, B 37.231%) follow from T611's stated rule when recomputed from
ZL3b-n.txt by someone else.

## What would favor it over the strongest alternative
Alternative: the published numbers depend on parse choices the plan does not state (word splitting,
markup, which loci count as running text, which line is a paragraph's first), so an independent
reading of the plan gives different counts. Favoring: exact counts equal under a convention that is
stated in the plan or is the only natural reading; the alternative is favored if the counts match only
after taking an unstated convention from the code. Those cases are reported as plan defects, and the
numbers are still judged under that convention.

## What would refute it
Any deciding value below differs, under the reviewed code's convention, beyond its tolerance, with a
concrete case (row, my value, T611's value, file:line of the first differing line where traceable).

## Null
Within-line shuffle. A shuffled first word is uniform over the line's words. Per line the opener of a
property class is Bernoulli(k/n), independent across lines. So the null mean is sum(k/n) and the
variance is sum(p(1-p)), exact. Draw-based checks use 2,000 draws from Random(611), A then B, manuscript
order (my own draws; the exact value is reported next to each). z uses the population SD.

## Parse (stage 1, my own reading; stage 2 replaces each step by the reviewed code's convention)
- Lines: ZL3b-n.txt lines starting `<fNN[rv]N.n,locus>`, locus type letter second char `P` (running text).
- Page metadata from the `<fNN>` header: `$L` language (A or B), `$H` hand, `$I` illustration.
- Paragraph first line: line whose text begins with `<%>`.
- Words: text after the tag, `<..>` comments removed, `[a:b]` takes a, `{..}` braces removed, `.` and `,`
  separate words, `-` or empty tokens dropped, no other filtering.
- First glyph classes: y, s (not sh), d, t, o, q, ch, sh by the word's leading letters.
- y type = the full word.

## Tolerances (D = 2000 draws; written before any count)
- Exact counts (words, lines, y-words, openings, per paragraph-line group): must equal.
- Null mean M: 3 SE, SE = SD/sqrt(D).
- Null share: 3 SE_M/N plus 0.005 percentage points for printed rounding.
- z: 3 SE_z, SE_z = sqrt(1/D + z^2/(2D)), plus 0.005 for rounding.
- Top-ten excess share: 3 SE from 20 batches of 100 draws (SE = sd of batch ratios / sqrt(20)), plus 0.0005.
- Pooled shuffle gate (non-deciding): T611's 194/200 against the binomial expectation 190.9,
  SD 2.95, so 3 SD = 8.8.

## Deciding rows (all must match for "supported")
1. A and B: y-words (704, 972), y openings (231, 355), words, lines.
2. A and B: y first-line 3/89, 6/128; later 228/615, 349/844 (exact).
3. A and B: y overall null share (14.62%, 11.49%); first-line null (11.20%, 9.82%); later null
   (15.11%, 11.75%).
4. z: y later lines A +15.92, B +28.81.
5. A: t share 38.60% (132/342) and z +12.69; ch 3.69% (79/2143) and z -16.15.
6. Top-ten excess share A 33.511%, B 37.231%.
Non-deciding: all other table rows, the shuffle gate, the T379 length match, hands, illustrations.

## Outcomes
supported: every deciding value matches under the reviewed convention. refuted: one fails, with a
concrete case. undecided: a check cannot run.

## Order of work
1. This plan, then its sha256 into plan.sha256.
2. Stage 1: scripts/t1298_recount.py with the parse above; write stage1.csv and hash it.
3. Only then read scripts/t611*.py and the T583 loader for conventions; record each parse step in the
   unstated-steps table; stage 2 reruns under them (scripts/t1298_recount.py --convention=reviewed).
4. checks.csv, README.md, two runs byte-identical.
