# T1011: independent recount of T910

Issue #614. Script: `scripts/t1011_recount.py`. Python 3.10 standard library, one process, below-normal priority.
Frozen before any check runs. Inputs read so far: T910's `plan.md`, `REPORT.md`, its issue #513 (rule, margins,
comments) and the IVTFF headers and locus codes of `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. T910's scripts are not
read until the recount is done.

## What is recounted

Four cells: ZL3b A, IT2a A, ZL3b B, IT2a B. Per cell: pages, paragraphs, words (the margins in #513), C real, the
page-rotation null mean, and excess = (C real - null mean) / null mean. Reported by T910: excess 2.29%, 2.56%,
3.76%, 4.60% (ZL A, IT A, ZL B, IT B); pages 82, 83, 73, 74; paragraphs 202, 208, 466, 467; words 8,886, 8,755,
22,295, 22,051. Plants, the Timm placebo, the exchange null, D and p are not recounted.

## Rule as I read it

- Page: one `<fXXX>` header block. Language from the header's `$L=A` or `$L=B`. A page with no `$L` is in neither arm.
- Locus: P loci only (locus type letter `P`). Other loci (L, R, C) are skipped.
- Words: text after the locus code, with `<...>` inline tags removed, split at `.`, `,` and `<->`. Take the first
  reading of `[a:b]`. Remove `{` and `}`. A word with `?` or an `@NNN;` code is unreadable and dropped. Types are the
  strings as read, no stemming, no case change.
- Paragraph: consecutive P lines of one page. A new one starts at a line that opens with `<%>` or has locus marker
  `@` or `*`. Its size is its count of readable words.
- Page qualifies when it has at least two paragraphs of at least 10 words. Paragraphs under 10 words are dropped
  from the page's stream. The cell's pages, paragraphs and words are those that remain.
- C = same-type word pairs inside paragraphs, pooled over the cell's pages, over all word pairs inside paragraphs.
  The denominator is fixed by the paragraph sizes. Any other pooling over the same pairs (for example dividing by
  all same-type pairs on the page) has the same denominator in the real count and in every null draw, so the
  excess is unchanged. The excess is computed from the integer pair counts.
- Null: per page, rotate the page's stream (kept paragraphs, in order) left by an offset, re-cut at the real
  paragraph sizes, count same-type pairs.

## Two nulls

1. Exact: the mean over every offset 0..n-1 of each page, summed over pages. No random numbers. Computed with
   `fractions.Fraction`.
2. Sampled, the T910 rule: `random.Random(f'910:{label}')`, label `READING:LANG:real` (for example
   `ZL3b:A:real`), 1,000 draws; each draw takes one offset per page, pages in file order, offset
   `randrange(n)` with n the page's word count; null mean = mean of the 1,000 pooled counts. This is my guess at the
   draw order. If it does not reproduce T910, I read T910's script after the recount, take its convention, rerun,
   and list the difference in the unstated-steps table.

Excess to 2 decimals of a percent is rounded half up from the exact fraction.

## Parse ladder

The run first uses the rule above. If a cell's pages, paragraphs or words differ from the T910 margins, I try these
single changes in this order, on that cell only, until the margins match. Every variant tried is listed in
README.md, with its counts.

1. Paragraph starts at the locus marker (`@`, `*`) only, ignoring `<%>`.
2. Paragraph starts at `<%>` or a marker, and also ends at `<$>`, so a line after a `<$>` without `<%>` starts one.
3. Keep paragraphs under 10 words in the stream; the page still needs two of at least 10.
4. `<->` joins the two parts into one word.
5. `,` joins instead of splitting.
6. `{c'y}` style apostrophes removed from words.
7. A word with an `@NNN;` code is kept, with the code as one letter.
8. Pages without `$L` inherit the language of the previous page.

## Verdict rule

- Counts: pages, paragraphs and words of all four cells equal the margins exactly.
- Excess: the sampled-null excess of all four cells equals the reported value to 2 decimals.
- supported: both hold under the reading above or under the reviewed code's conventions where I took them.
- refuted: either fails under that reading, with the concrete case (cell, page, paragraph, value) in checks.csv
  with file:line.
- undecided: a check cannot run.
- The exact-null excess is reported beside. It is not the judged number, since T910 used 1,000 draws. Its gap
  from the sampled value is reported in units of the sampled null's standard error of the mean.

## Outputs

`results/t1011/checks.csv` (every check, failing cases with file:line), `results/t1011/README.md` (verdict,
unstated-steps table, ladder log), `results/t1011/cells.json`. Two runs byte-identical, with and without `-I`.

## Deviations (written after the first counts, before the final run)

- The first counts-only runs found the plan's ladder insufficient. Two variants were added to it: (a) a paragraph
  starts at `<%>` or marker `@`, (b) a paragraph starts at `<%>` only. The first start test read `<%>` only at the
  very start of the text and missed `<!N><%>` in ZL3b. It was fixed to strip inline comments first.
- Variant (b) with variant 7 (`@NNN;` words kept, as one letter `#`) matched IT2a and ZL3b A exactly and ZL3b B
  in pages and paragraphs, not in words (22,289 against 22,295). The excess of these four cells was computed under
  that reading, called R1, before any reviewed code was read.
- Then `scripts/t910_par.py` and the parse it uses in `scripts/t806_tie.py` were read, as the issue allows after the
  recount. Their unstated conventions are collected as reading R2: `<~>` is a gap like `<->`, whitespace splits
  words, apostrophes and braces are removed, `@NNN;` codes stay distinct, and the rotation offset is
  `randrange(1, n)`, never 0. The null's exact mean uses offsets 1..n-1 under R2.
- Judged under R2 (the verdict rule above). R1 is reported beside it. The `--phase ladder` run logs every variant's
  counts to `ladder.csv`.
