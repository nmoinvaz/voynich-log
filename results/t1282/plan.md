# T1282 plan (issue #885): a positional template on Herbal A pages

Written before any count. Every choice below is fixed by this file.

## Decision rule (copied from the issue)

> Run on ZL3b and IT2a, Python standard library only. Units: Herbal A pages ($I=H, $L=A) with at least 6 lines; drop every paragraph's first line (F078, F079 and F192 show first lines differ). Statistic: for each word type on at least 20% of those pages, the spread (variance) of its relative height (line index over the page's line count) across its occurrences, against 1,000 within-page exchanges of words among the kept lines; template types are those with BH-adjusted p below .01. Controls first, before the manuscript is scored: (a) a planted template word at a fixed relative height on 30% of Herbal A pages must be found in at least 80% of 50 plants; (b) a Latin herbal with templated notices (Macer, from the archive's research/2026-11-18-noms-secteurs/herbier/lecture_macer.tsv, or the Dioscorides chapters in dl/dioscorides) must show at least one template type at BH .01 with the same code. If a control fails, report control-failed and do not score the manuscript. supported if Herbal A has at least 2 template types in both readings and more than size-matched sets of non-herbal Currier A pages in at least 95% of 200 draws; refuted if it has none in both readings with both controls passing; undecided otherwise. Exploratory beyond this rule is labeled as such

## Two premise points, known before any count

1. `lecture_macer.tsv` has 38 lines of first-form readings for chapters 41 to 77. It holds no
   notice text. The Macer text with verse lines is
   `~/Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv`, the file
   T081 used for F079. Control (b) uses it.
2. With 1,000 exchanges and p = (1 + hits) / 1001, the smallest p is 1/1001. BH-adjusted p is at
   least p * m / k, where m is the number of types tested and k the number at or below that p.
   A type can pass .01 only if k >= m / 10.01. A lone planted word can be found only if m <= 10.
   The rule is kept as written. If control (a) fails for this reason, the verdict is control-failed.

## Inputs

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| dl/dioscorides/dioscorides.xml | e2a2175c5ca1c1a2313c5816bc79c7fa1c9103766fcad193356d0c13ce6746bc |
| latin/vers.tsv | ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34 |

## Parse steps (IVTFF)

- Page: a `<fN>` header. `$I` and `$L` are read from its `<! ...>` comment.
- Line: a locus line whose type starts with `P` (`P0`, `P1`, `Pb`, `Pc`, `Pt`, `Pr`, with any of
  the prefixes `@ + * = & ~ / !`). Labels, circles and radii are not lines. Lines keep file order.
- Paragraph first line: a line containing `<%>`.
- `<!...>` comments are removed first. `<->` and `<~>` become word breaks. Every other `<...>`
  tag (`<%>`, `<$>`, `<@H=2>`) is removed.
- `[a:b]` (and `[a:b:c]`) becomes `a`, the first alternative.
- `{...}`: the braces are removed and the content kept.
- Apostrophes are removed.
- `.` and `,` both split words.
- Glyph units: a word type is the EVA string after the steps above. No statistic splits words into
  glyphs, so `ch`, `sh` and the benched gallows need no rule. `@nnn;` codes stay inside the word
  as written.
- A word containing `?` keeps its slot and takes part in exchanges, but is never tested as a type.
- fRos: `$I=C $L=B`, so it is in neither page set. No special handling.

## Units and statistic

- Herbal A: `$I=H`, `$L=A`, at least 6 paragraph lines counted before any drop.
- Non-herbal Currier A: `$L=A`, `$I` not `H`, at least 6 paragraph lines.
- n = the page's paragraph line count, first lines included. A line's relative height is i / n,
  with i its 1-based index among those n lines.
- Paragraph first lines are then dropped. The rest are the kept lines.
- Tested types: types in the kept lines of at least ceil(0.2 * N) of the set's N pages.
- Statistic: population variance of the relative heights of all the type's occurrences.
- Exchange null: inside each page, the words of the kept lines are permuted over the kept word
  slots, so every line keeps its length. 1,000 exchanges.
- p = (1 + exchanges with variance <= observed + 1e-12) / 1001, one-sided (low spread).
- BH over all tested types of one set and reading. Template type: adjusted p < .01.

## Control (a): planted word

- Per reading (ZL3b, IT2a), 50 plants on the Herbal A set.
- Each plant picks round(0.3 * N) pages at random and one height h uniform in [0.2, 0.9].
- On each picked page, one random word of the kept line whose relative height is nearest h is
  replaced by a new type `PLANT`. Line lengths do not change.
- The whole test is then run. The plant is found if `PLANT` has adjusted p < .01.
- Pass: at least 40 of 50 found, in each reading.
- Only `PLANT`'s result and the family size m are written. Real types' p-values are not written
  or printed.
- Also written for `PLANT`, for information: its raw hits among the 1,000 exchanges.

## Control (b): Latin herbal

- Deciding text: Macer (`vers.tsv`). A notice is a page, a verse is a line, a notice is one
  paragraph, so its first verse is dropped. Notices with at least 6 verses.
- Words: casefold, j to i, v to u, `[a-z]+` (T081's convention).
- Pass: at least one tested type with adjusted p < .01.
- Information only, not deciding: Dioscorides chapters (it is Greek, not Latin, and has no lines).
  Body text of each chapter without `note` and `head` elements, lowercased, runs of letters,
  cut into 10-word lines (F078's convention). First line dropped. Chapters with at least 6 lines.

## Non-herbal comparison

- 200 draws per reading. Each draw has as many pages as the Herbal A set (N), from the non-herbal
  Currier A set. If that set has fewer than N pages, pages are drawn with replacement and each
  copy is its own page in the exchange. Otherwise without replacement.
- Each draw is tested with its own tested types and BH family.
- "More than": the Herbal A count of template types is strictly greater than the draw's count,
  in at least 190 of 200 draws. Both readings must pass for `supported`.
- Limit, stated now: copied pages repeat the same heights, which the exchange does not mimic.

## Seeds

`random.Random` seeded with a string:

- exchanges: `1282:<reading>:<set>:perm`, one generator run over the 1,000 exchanges
- plant i (0 to 49): `1282:<reading>:plant:<i>` for pages, h and replaced words;
  `1282:<reading>:plant:<i>:perm` for its exchanges
- draw d (0 to 199): `1282:<reading>:draw:<d>` for the pages; `1282:<reading>:draw:<d>:perm`
- Macer and Dioscorides use `<reading>` = `latin` and `greek`

## Running

`python3.14 -I -B`, standard library only, at most 2 processes at `nice -n 10`. Controls run first.
The scoring step refuses to run unless the control file says both passed. Everything runs twice
into two folders, then `cmp`.

## Time estimate

First timed step, after the plan was pushed: ZL3b plant 0 took 0.36 s for one set of 1,000
exchanges. It reported m = 48 tested types and 0 hits for the planted word. By premise point 2,
a lone plant then has adjusted p near 48/1001 = .048, so a plant is found only when at least 5 types
sit at the smallest p.

Estimate: controls about 1 minute, scoring (only if the controls pass) about 3 minutes, both runs
with 2 processes under 10 minutes.
