# T1418 plan: recount of T093

Written before any count. Sources read: issue #1021, the T093 section of
results/t093_094_145_146_148.md, T093's row in tasks.csv, F153 in findings.csv,
and the markup of the ZL3b-n file itself.

## Input

ZL3b-n.txt (SHA-256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc).

## Parse (blind pass)

1. A page is a header line `<fN...>` with its variables; each panel of a foldout is its own page.
2. The label is the header's `$L` (A or B). A page with no `$L` is left out.
3. Every locus of the page counts (paragraphs, labels, circular and radial text).
4. Delete `<...>` comments and tags; `<->`, `<~>` break words. `[a:b]` takes the first reading.
   `{xy}` keeps its letters. `'` is dropped.
5. `.` and `,` both separate words. A word holding anything but a-z (`?`, `@nnn;`) is dropped.
6. Keep pages with 50 words or more.

A second blind variant deletes the letters inside `{...}` (the loader before T796).

## Statistics

- Vocabulary: the 50 commonest words over the kept pages, ties by spelling.
- Feature: a word's count on the page divided by the page's word count.
- Standardize each of the 50 columns to mean 0 and population SD 1.
- PC1: power iteration on the 50 x 50 correlation matrix until the vector stops moving (1e-13).
- Two Gaussians on the PC1 scores by EM: separate variances, start from the halves below and
  above the median, stop when the log likelihood changes by less than 1e-12.
- Ashman's D = sqrt(2) |m1 - m2| / sqrt(s1^2 + s2^2).
- Cluster = component of higher posterior. Agreement = share of pages matching `$L` under the
  better of the two cluster-to-label assignments.

## Tolerances

No value is draw-based: no step above samples. If the reviewed code samples, the issue's
4-SE rule applies with the draw count it runs.

| Row | Target | Tolerance | Deciding |
|---|---|---|---|
| Pages | 190 | exact | yes |
| Ashman's D, table and F153 | 3.14 | rounds to 3.14 | yes |
| Agreement, table and F153 | 98% | rounds to 98% | yes |
| Agreement, printed tuple | 0.9842105263157894 | exact ratio (within 1e-12) | yes |
| Bimodal call | D > 2 | same call | yes |
| Verdict | supported | same call | yes |
| Ashman's D, printed tuple | 3.1362629805571256 | difference reported; 1e-12 flagged | no |

The full-precision D is a raw dump whose last digits depend on EM start and stopping rules that
neither the row nor the report states, so it does not decide. The printed D (two decimals) does.

The Latin and Italian controls (D 12.72, 100%, 200 pages; D 1.86, 73%) are out of scope and
taken as printed. So is the "Controls pass" line.

## Decision

Supported if every deciding row passes under the judged reading and D > 2 follows. Refuted if
one fails, with the concrete case. Undecided if a check cannot run. The judged reading is the
natural one above, replaced by the reviewed code's convention for any step the row leaves
unstated. If the logged values need braced letters deleted, judge under that and report the
committed loader's values beside them.
