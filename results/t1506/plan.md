# T1506 · Recount of T764

A counting recount about labels and transcription. Nothing is read or decoded.
Written before any count. Sources read first: results/t764, t757, t734, t646, t409,
the T764, T757, T646 and T409 task rows, F875, and the docstrings (only) of the
reviewed scripts. The reported values were therefore known before counting.

## What is counted

ZL3b-n and GC2a, each under four inputs: as read, commas joined in running text only,
in labels only, and both. Per input: commas removed, label words, closing label words
and share, running-text words and closers, non-closing words, matched-text share,
99% interval and the 10c call.

## Parse steps

1. Page headers give illustration type `$I` and language `$L`.
2. Locus type is the letter after `@ + = * &`. L is a label. P, R, C are running text.
3. Join: delete every `,` in the locus text of the chosen group, outside `<...>`.
4. Words: drop `<!...>`, `<%>`, `<$>`. Other `<...>` marks (drawing gaps) end a word.
   `[a:b]` keeps the first choice. Then `{...}` is deleted with its letters (loader as
   logged). Beside it: braces removed, letters kept. `@NNN;` stays and makes its word
   unreadable. Split on `.`, `,` and blanks. Keep words matching `[a-z]{2,}`.
5. Closers: last letter in y n r l m s g.
6. GC2a in EVA: the data file ivtff_eva/GC-eva.txt, taken as T646's conversion.
7. Matched null: per input, `random.Random(409)`; 2,000 draws; each draw picks, for each
   label word in file order, one running-text word from pages of the same `$I`, or of the
   same `$L` when that `$I` has under 300 running-text words (all running text if neither).
   Matched share is the mean of the draw shares. Interval ends are the sorted draw shares
   at positions 10 and 1989 (from 0).
8. Call: replicates if the label share lies in the interval, ends included, else contradicts.

## Tolerances

- Exact: commas removed, label words, closers, shares of labels, word counts, non-closing
  counts, calls (to the last printed digit).
- Matched share: 4 * sqrt(2) * sigma / sqrt(2000) + 0.0005.
- Interval end: 4 * sqrt(2) * sigma * sqrt(.005 * .995 / 2000) / phi(2.5758) + 0.0005.
- sigma is the standard deviation of this recount's draw shares; it stands in for the
  target's, which was not logged. phi is the standard normal density.
- If the target's code ran another draw count, it replaces 2,000 in the target's SE.

## Deciding rows and verdict

Deciding: every number and call in F875, in results/t764/README.md (both tables and the
"fifth" and "more than a quarter" falls) and in results/t764/table.md, ZL and GC, under
the logged loader. The classification (running-text driven if the text-only join
contradicts and the labels-only join does not) must follow in both readings.
Statements about byte-for-byte replays and gates are not deciding.

supported if every deciding value matches and the reading follows; refuted if one fails,
with the concrete case; undecided if a check cannot run.

An unstated step is first taken as above. After the counts are pushed the reviewed code
is read, every difference goes to unstated.csv, and the verdict is judged under the
reviewed code's convention, with the first pass kept beside it.
