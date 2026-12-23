# T1546 plan: recount of T092 (line-final -m at paragraph ends)

Written before any count of the target quantities. Only the file layout of ZL3b was inspected
(page header `$L=A|B`, locus tags `,@P0 ,+P0 ,*P0 ,=Pt`, `<%>`/`<$>` markers).

## Hypothesis
The values in results/t127_129_092.md (T092, F127) follow from T092's stated rule:
share of words ending in m among paragraph-final line-final words (ZL `<$>`) vs other line-final
words, Currier A and B.

| Language | Para-final lines | m share | Other lines | m share | Ratio | Fisher p |
|---|---:|---:|---:|---:|---:|---:|
| A | 234 | 10.7% | 1,323 | 11.0% | 0.97 | 0.6 |
| B | 475 | 8.2% | 1,992 | 20.2% | 0.41 | 1 |

## Physical frame
A scribe finishes a paragraph with a short last line. The count asks whether the closing word of
that line ends in m more often than the closing word of any other line.

## What favors / refutes
- Supported: every deciding value below matches under the stated tolerance, and the call
  (end-marker-like needs >= 1.5x with Fisher p < 0.01; here neither A nor B meets it, so refuted
  as an end marker) follows from the numbers.
- Refuted: any deciding value misses, with the concrete case named (file:line in checks.csv).
- Undecided: a check cannot run.
No Monte Carlo is involved: counts, shares, ratio and Fisher's exact test are deterministic,
so no draw tolerance and no hash-seed spread apply (set/dict order is not used; stated in checks).

## Tolerances (fixed now)
| Value | Tolerance |
|---|---|
| Paragraph-final line counts, other line counts, m-ending counts | exact |
| Shares | equal at the printed digit (0.1%) |
| Ratio | equal at the printed digit (0.01) |
| Fisher p | equal at the printed digit (1 digit as logged: 0.6, 1); I report one-sided (para-final higher) as primary and two-sided beside it |
| Call (not end-marker-like in A and B) | follows from the numbers |

Deciding rows: the 8 count/share cells of A and B (4 counts, 4 shares), 2 ratios, 2 Fisher p,
and the call. Counts of m-ending words are not logged; they are derived from share x n and
must round to the logged share.

## Method
Python 3 standard library only. Own parser in scripts/t1546_recount.py. Data: ZL3b-n.txt.
- Language: page header `$L`. Lines: loci of type P (`@P`, `+P`, `*P`, `=P`) only, as the report
  speaks of paragraph-final lines versus other lines.
- Paragraph-final: line whose text ends with `<$>`. Other: every other P-type line.
- Line-final word: last dot-separated word after markup removal; ends in m: final character m.
- Unstated steps (parse): markup `<...>`, `[a:b]`, `{...}`, commas, `<->` and `<~>` gaps, `?`,
  `@NNN;` glyph codes, empty lines, and whether labels and non-P loci count. First pass: the natural
  reading below. Each choice is listed in the README unstated-steps table, with the effect of the
  alternatives on the counts. The candidates are tried only to see which reproduces the logged line
  counts; this is labeled as a fit (fitted conventions), not a blind pass.
- Natural reading (pass 1): delete `<...>` tags; `[a:b]` take the first alternative `a`;
  `{...}` keep letters (committed-loader reading); comma = word break; `<->` = word join across
  line-internal gap (word continues); `@NNN;` counts as a glyph; `?` as a glyph.
- After counts are saved: read scripts/t127_129_092.py (docstring first, then code) and compare
  conventions. If logged values reproduce only with the as-logged loader (e.g. `{...}` letters
  deleted), judge under it and show the committed-loader values beside.
- Fisher: exact hypergeometric tail with math.comb (integers).
- Two runs byte-identical (checked by sha256 of every output).
