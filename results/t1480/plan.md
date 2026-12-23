# T1480 plan: independent recount of T405 (#1083)

Frozen before any count. Python 3.10.0, standard library, one process, below-normal priority.
Solver commit 73d38a1c (standing rule; this task does not use the solver). Data: `voynich-log/dl`.

## Exposure before the blind pass

- Read: `results/t405/t405.md`, T405's task row, F429, issue #1083, AGENTS.md.
- Seen in ledger searches: the rows of T408/F432, T163/F165 and F206, T408's one-line method, and #627's closing comment.
- Seen earlier (T1444, T1454): `scripts/coords.py` and `scripts/fold.py`.
- Closed until the blind counts are pushed: `scripts/t405_last_lines.py`, its imports, `results/t405/*.log`, `results/t162_169.md`, T408's script.

## Blind reading (my own choices where the sources are silent)

1. ZL3b, `f<n>r/v` pages, P loci, Currier `$L`. A paragraph runs from `<%>` to `<$>`.
2. `[a:b]` takes the first reading. Letters in `{..}` are deleted (the loader before T796). `.`, `,` and `<->` split words. Only a-z words are kept.
3. Paragraphs of 3 or more lines. Inner words are all kept words but the first and last.
4. Bins are exact word length in characters. JS is in bits, per bin, between the target lines' words and all other lines' words. Bins are averaged by the tokens of both sides. A bin with one side empty is skipped.
5. Last-line null: a random non-first line per paragraph is the target. First-line null: any line. 500 draws.
6. p = (1 + draws at or above observed) / 501.
7. Latin: `bible/Latin.xml` verses, a-z words, poured in order into ZL's A and B line word counts.
8. Planted: each inner word of a last line is replaced with probability .3 by a word from 300 random Latin types.

After the blind push I read the reviewed code. Its conventions replace mine wherever the report and task row are silent. Each goes in the unstated-steps table with its effect. The verdict uses the reviewed conventions.

## Deciding rows

Texts: Latin poured, Latin planted, ZL A, ZL B.

| Rows | Values | Match rule |
|---|---|---|
| Paragraphs | 649, 649, 232, 417 | exact |
| Observed JS, last and first | 8 values | equal at 4 decimals |
| Null mean, last and first | 8 values | tolerance below |
| p, last and first | 8 values | tolerance below |
| Control gate | Latin last p > .05 fails; planted last p <= .01 passes | by the p tolerance |
| Calls | A and B control-failed | follow from the gate |

The planted observed JS depends on one random planting. It is judged exact under the reviewed seed, and its spread over other seeds is reported.

Not deciding: the IT2a A and B rows, and the loader with `{..}` letters kept. Both are reported.

## Tolerances

- n is 500 draws. The target's count is replaced by the one its code ran, once read.
- Null mean: |target − own| <= 4·sqrt(SE_t² + SE_o²) + .00005, with SE_o = sd/sqrt(500) and SE_t = SE_o·sqrt(500/n_t).
- p: |target − own| <= 4·sqrt(SE_t² + SE_o²) + .0005, with SE = sqrt(p(1−p)/n).
- If either p is 0, 1 or 1/(n+1): each SE is sqrt(pbar(1−pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
- Values that depend on set or dict order: hash seeds 0 to 4, judged by the spread.

## Verdict

supported if every deciding value matches and the gate and calls follow. refuted if one fails under this reading, with a concrete case. undecided if a check cannot run.
