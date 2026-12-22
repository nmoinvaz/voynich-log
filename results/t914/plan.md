# T914 · Independent recount of T888

[Issue 517](https://github.com/nmoinvaz/voynich-log/issues/517). Written before any check ran.
No T888 or T760 code was opened. Only tag types and page headers of the IVTFF files were surveyed.

## Inputs

`results/t888/plan.md` and `README.md` for the rule. `results/t760/plan.md`, `README.md` and `gate.md`
and `results/t784/plan.md` for the terms T888 cites. Python 3.10 standard library, one process,
below-normal priority, no random numbers. Data: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`, sha256 as in
`results/t847/sources.csv`.

## Rule as recounted

1. Pages. Numeric page ids (not fRos), page `$L` A or B. Each reading uses its own `$L`.
2. Lines. P loci in file order, one page at a time.
3. Paragraphs. A paragraph starts at a P line whose text opens with `<%>`. It runs through the lines
   up to and including the one holding `<$>`, or up to the line before the next `<%>`, or to the
   end of the page, whichever comes first. Lines outside any paragraph belong to none. Its length is
   its count of P lines.
4. Head. The first glyph of the first word of the starting line (comments stripped, first
   alternative taken). Class: p, f, k, t plain; cph cth ckh cfh and ornate codes are G; the rest N.
   A `?` head has no class.
5. Drop the first marked paragraph on each page, then keep paragraphs with class p, f, k or t. Keep
   pages with at least two survivors.
6. Long: length strictly above the page's mean over survivors. X counts long paragraphs with head p or f.
7. Null: p/f labels exchanged within each page, with long and p/f counts fixed. Per page the long
   p/f count is hypergeometric. Expected X = sum long * pf / n. Upper p = exact P(X >= observed) by
   integer convolution.
8. Rows: {ZL, IT2a} x {all, without quire 20}. Quire 20 is `$Q=T` in ZL's page map, for both readings.
9. Compare each row of `results/t888/score.csv` (pages, long, rest, pf, long_pf, rest_pf exact,
   expected to 2 decimals, p to 3 significant figures), `coverage.csv`, `margins.csv` page by page,
   and the gate: cutoff, exact null and exact power at doubled odds, from the margins in `gate.csv`.
   Also compare heads and pages-with-heads against `results/t760/gate.md`.

## Unstated steps

First convention is used. If a published number fails, each alternative is tried alone and logged in
`unstated.csv`. Reproduction counts under the first convention, or one shown later to be T888's.

| # | Step | First convention | Alternatives |
|---|---|---|---|
| U1 | Paragraph end | `<$>` line, next `<%>` or page end | next `<%>` or page end only |
| U2 | Page language for IT2a | IT2a's own `$L` | ZL's `$L` |
| U3 | Numeric pages | every page except fRos | f-digits pages only |
| U4 | P loci | type P, any marker, no suffix letter | suffix loci kept |
| U5 | Comments `<!..>` before the head | removed | kept |
| U6 | Alternative and ligature | first alternative, braces content kept | second alternative |
| U7 | Rare codes | `@NNN;` heads are N | 132 133 156 159 176 177 180 181 183 199 216 are G |
| U8 | Head with `?` | no class | n/a |
| U9 | Hash of margins | repr of sorted tuples of variable pages | all pages; other forms |

## Verdict rule

Supported if every decisive number reproduces: the two all-page rows (pages, long, rest, long p/f,
rest p/f, expected, p). Refuted if a decisive number fails under that reading, with a concrete case at
file:line in `checks.csv`. Undecided if a check cannot run.

## Replay

```sh
python3 -I -B scripts/t914_recount.py ~/Source/voynich-log/dl results/t914
```

Two runs must give byte-identical tables.
