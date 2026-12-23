# T1630 plan: does the scribe squeeze text into a page's last lines?

Written before any glyph count per line was computed. Kept as written. Where the issue leaves a step open, the choice is marked **[chosen]**.

## Hypothesis and mechanism

A copyist fitting an exemplar's page onto his own page runs short of room near the foot. He crowds more glyphs onto the last lines. A scribe composing freely, or copying line for line, has no such pressure. Prediction: on pages of continuous text the last full lines carry more glyphs than the page's other full lines.

Strongest alternatives that give the same sign: a ruled or drifting line width that grows down the page; a hand that writes smaller toward the foot; the shorter-line effect of text wrapping around drawings that no gap mark records. A positive result shows the last full lines are longer. It cannot say which of these caused it.

Falsifiable: yes. A flat or negative statistic with a large p refutes a page-end squeeze. The evidence can deliver both outcomes, which the positive control (below) checks.

## Units

- Source: IT2a (`ivtff/IT2a-n.txt`) decides. ZL3b (`ivtff/ZL3b-n.txt`) is exploratory. GC2a is not used.
- Page header `<fNN> <! ... $L=. $I=. ...>` gives language `$L` and section `$I` of that file.
- Paragraph lines: loci whose type letter after the flag is `P` (P0, Pb, P1, Pc, Pr, Pt). Flag characters `@ + * = ~ & !`. Labels (L), circle (C), radial (R) loci are not paragraph lines. **[chosen]**
- Paragraph last line: the line that carries `<$>`. A line carrying both `<%>` and `<$>` is a one-line paragraph and counts as a last line.
- Gap: any line whose raw text holds `<->` or `<~>` (drawing gap). Such lines are not full.
- Full line: a paragraph line that is not a paragraph's last line and holds no gap.
- Decision set: pages with `$L=B` and `$I=S` (Currier B, recipe section) and at least 6 full lines (3 last + at least 3 others). **[chosen: 6]**
- Separate, not deciding: every other page (not in the decision set) with at least 10 paragraph lines and at least 6 full lines. **[chosen: 6 full lines, so the statistic is defined with 3 others]** Split descriptively by `$L` and by the decision-set status in ZL3b.
- Page order of full lines is the order in the file. The last 3 full lines are the last 3 in that order on the page, across paragraphs.
- Eligibility depends only on line counts. The list of eligible pages and their full-line counts is written (`eligible_*.csv`) before any glyph count per line is computed. Script stage 1 contains no glyph counting.
- Fewer than 15 decision pages: undecided.

## Reading the text

- Take the text after the locus. Delete `<...>` markup (`<%>`, `<$>`, `<!...>` comments, `<->`, `<~>`).
- ZL3b only: `[a:b]` becomes `a` (first reading); `{...}` keeps its content (ligature braces); `,` is a word break (uncertain space).
- Word break: `.` or `,`. Empty tokens are dropped. A word is a token holding at least one glyph character.
- Glyph character (**primary, deciding**): each of the letters a-z and `?`. This is "EVA characters other than spaces and markup". `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` count as 2, 2, 3, 3, 3, 3. Apostrophes, digits and `:` are not glyphs.
- Glyph units (**secondary, reported, not deciding**): greedy left to right, `cth ckh cph cfh` as 1, then `ch sh` as 1, then each other character as 1.
- Words per line: reported beside glyphs per line, same statistic and null, not deciding.
- Glyph counts per line are computed only in stages 2 and 3.

## Statistic

Per page: mean glyphs of its last 3 full lines minus mean glyphs of its other full lines. Averaged over pages, each page weighted equally. Call it D.

Null: 10,000 shuffles of full-line order within each page (Python `random.Random(1630)`; `random.shuffle` on the list of line values per page, in page order, per shuffle). One-sided p = (1 + number of shuffles with D_null >= D_obs - 1e-9) / 10001. The lower-tail p is reported too.

Reported beside: first 3 full lines minus the rest (same null), words per line, glyph units.

## Positive and negative control (stage 2, scored first)

On the IT2a decision set. The control never scores the manuscript's real line order:

- Draw d = 0..19. Each draw permutes the order of the full lines on every page at random (`random.Random("t1630-order-d")`), which removes any real order effect.
- Unplanted copy: the permuted pages as they are.
- Planted copy: the same permuted pages. On the last 3 full lines of each page, plant 8% more glyphs: for a line of g glyphs add round(0.08 g) glyphs (at least 1), each by repeating a randomly chosen glyph character inside a randomly chosen word, so the new character sits next to its source (`random.Random("t1630-plant-d")`). The planted line is rebuilt as text and recounted.
- Each copy is tested with the same statistic and a 10,000-shuffle null (`random.Random(1630 + 1000*(d+1))`).
- Pass bar: planted copy has p < .01 in at least 18 of 20 draws, AND unplanted copy has p < .01 in at most 1 of 20.
- If the bar is missed: verdict control-failed, and the manuscript is not scored. Stage 3 refuses to run without a passing control file.

## Decision rule (fixed now)

Applied to IT2a decision set, primary statistic (glyph characters), one-sided p:

| condition | verdict |
| --- | --- |
| fewer than 15 eligible pages | undecided |
| control bar missed | control-failed |
| D > 0 and p < .01 | supported (a page-end squeeze) |
| p > .05, or D <= 0 | refuted |
| otherwise (D > 0 and .01 <= p <= .05) | mixed |

ZL3b decision set, and the non-recipe set in IT2a and ZL3b, are exploratory; the same labels are printed but they do not enter the verdict. Anything chosen after seeing a value is labeled exploratory and the bars above do not change.

## Calibration (descriptive only, not part of the verdict)

CREMMA Latin manuscripts (`dl/t641_CREMMA-Medieval-LAT`, ALTO XML, downloaded from the public HTR-United repository; see `sources.md`). Same statistic and null, run after the manuscript is scored.

- Files ending `.chocomufin.xml` are normalized duplicates and are skipped.
- A page is one file. Per-file tag IDs map to labels through the file's `<Tags>`.
- Lines: `TextLine` with line type `DefaultLine` inside a text block of type `MainZone`, in document order. Headings, margins, drop caps and numbering are not used.
- Full line: such a line that is not the last `DefaultLine` of its `MainZone` block. No drawing gap exists in ALTO, so none is excluded.
- Eligible page: at least 10 such lines and at least 6 full lines.
- Glyphs: Unicode NFC characters of the line's `String` `CONTENT` values, not counting whitespace. Words: whitespace-separated tokens.
- Reported overall and per manuscript folder; no verdict.

## Runs

- Python 3 standard library only, one process under `nice -n 10`.
- Run twice; outputs must be byte-identical (`cmp`). Nothing depends on set or dict hash order (strings seeded to `random.Random` use SHA-512, not `PYTHONHASHSEED`). `PYTHONHASHSEED` 0 to 4 is run once each to confirm.
- Stages: `eligible`, `control`, `score`, `calib`. Each stage writes its outputs under `results/t1630/`; later stages record the SHA-256 of `plan.md`, the eligible list and the control file they used.
