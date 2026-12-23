# T1527 · Recount of T670's power test

Written and committed before any count.

## Read before the first pass

results/t670/, results/t667/ (plan, report, tables), the T667 and T670 rows,
F762, and the one-line docstring of each of t670_match.py, t670_graph.py,
t667_length.py and t667_graph.py. A ledger search also printed the T652 and
T663 rows. The T663 row gives the glyph units used below.

## Counted

Per reading (ZL3b-n, IT2a-n, GC2a-n) and filter (T667's split filter, or
none), in Currier B: the inventory, the fixed word-length SD, the exact
shuffle SD, 200 within-line shuffles, and both .3 SD plants on the first 20
shuffles. No observed contrast is computed.

## Parse, blind pass

Steps the plan and report do not state are marked (u).

1. Pages with $L=B in the page header. All paragraph loci (type P), in
   source order (u).
2. A paragraph runs from <%> to <$> (u).
3. Drop <!...> comments and the <%>, <$> marks. Any other <...> separates
   words (u). Words split at `.` and `,` (u). [a:b] reads a (u). Braces are
   dropped and their letters kept (u). A word with `?` is unreadable (u).
4. Length: in EVA ch, sh, cth, ckh, cph, cfh are one glyph each, a @nnn; code
   is one, apostrophes count nothing (u). In v101 every character is one (u).
5. Split filter (u): a continuing line is excluded when its last word joined
   to the next line's first word occurs as a word anywhere in the reading; the
   next line then loses its first word. A line before an unreadable first word
   is excluded as unknown.
6. Order of exclusion: unreadable last word, split, unknown, under four
   readable words, paragraph-final (u).
7. SD: population SD of all word lengths on the eligible continuing lines.
8. Matching, D, plants and checks as T670's plan states. Shuffle order:
   paragraphs in source order, continuing lines then the final line (u).
   Bootstrap: Random(670) per interval, pages drawn with randrange (u),
   percentile at q*(n-1) with linear interpolation.

## Tolerances

Exact, to the last printed digit: paragraph and line counts, word-length SD,
exact null SD, the SE column, pass flags, the range of matched paragraphs.

Draw-based: within 4*sqrt(SE_target^2 + SE_own^2) plus half the last printed
digit.

| Value | SE of one run |
| --- | --- |
| Detection count over n=20 (also the range ends) | sqrt(n p(1-p)); pooled p when either count is 0 or 20 |
| Cell shuffle mean | sqrt(var/200) |
| Cell variance | var*sqrt(2/199) |
| Mean-in-SE | 1 |
| Largest absolute Mean-in-SE of six cells | SD of the largest of six absolute standard normals |
| Pooled mean, pooled variance | sqrt(var/1200), var*sqrt(2/1199) |
| One trial's contrast or interval end | the cell's exact null SD |

The 20 trials of the target code are confirmed from its tables (20 rows per
cell) and will be checked against the code after the first pass.

## Deciding rows

All ZL3b rows of the inventory, shuffle and plant tables; the pooled row; every
value quoted in F762 and the hypothesis (ranges of matched paragraphs and hits,
GC2a's two hit counts, pooled mean, variance, worst cell); the control outcome
(shuffle checks pass, plant check fails); the call (control-failed, contrast
not scored). IT2a and other GC2a rows are beside. Per-trial rows are beside.

A gate decided by draws (18 of 20) follows the same rule: a cell count within
tolerance of the target matches. The outcome follows if pass or fail agrees.

## Verdict

Supported if every deciding value matches and the control outcomes and call
follow. Refuted if one fails, with a concrete case. Undecided if a check cannot
run. Where the blind pass differs through an unstated step, the reviewed
code's convention is read after the blind counts are pushed and the verdict is
judged under it.
