# T1408 plan: recount of T135's odd-even word contrast

Written before any count. Sources read: the T135 section of results/t135_137.md, the T135 row
of tasks.csv, finding F133 and issue #1011. Dante and Latin verse controls are taken as printed.

## Parse (first pass, most natural reading)

1. Input ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt.
2. Language A or B from `$L=` in the page header. Other pages are skipped.
3. Paragraph loci only (locus type starting with P). One locus is one line.
4. `<->` and other drawing gaps break words. Other `<...>` comments are removed.
5. `[a:b]` takes the first reading. Braces are removed and their letters kept.
   `@nnn;` becomes one placeholder character.
6. Words split on `.` and `,`. Every nonempty token is a word.
7. Keep lines of 7 words or more. Drop the first 2 and last 2 words.
8. Parity: kept words at odd against even 1-based line positions.
9. Block split: positions 3-4 against 5-6 against 7-8 and so on, alternating,
   group = ((position - 3) // 2) mod 2.
10. Divergence: Jensen-Shannon (base 2) between the two word-type frequency distributions.
11. Random splits: 200. In each line the parity labels of the kept words are shuffled,
    so each line keeps its odd and even counts. Python random.Random, seed 1408.
12. Parity ratio = parity JS / mean random JS. Block ratio = block JS / the same mean.
13. Percentile = share of the random JS values strictly below the parity JS.

## Values and tolerances

| Row | T135 value | Tolerance | Deciding |
|---|---:|---|---|
| A lines | 897 | exact | yes |
| B lines | 2061 | exact | yes |
| A parity ratio | 1.07 | 4 SE_diff + 0.005 | yes |
| B parity ratio | 1.46 | 4 SE_diff + 0.005 | yes |
| A block ratio | 1.70 | 4 SE_diff + 0.005 | yes |
| B block ratio | 2.33 | 4 SE_diff + 0.005 | yes |
| A parity percentile | 68% | 4 SE_diff + 0.5 point | yes |
| B parity percentile | 96% | 4 SE_diff + 0.5 point | yes |
| Call: parity ratio below block ratio, A and B | yes | exact | yes |

SE_diff = sqrt(SE_target^2 + SE_own^2). SE_target = SE_own * sqrt(n_own / n_target), with
n_target = 200 until the code is read, then the count the code ran.

- Ratio r = x / m, m the mean of n random JS values with standard deviation s:
  SE_own = r * s / (m * sqrt(n)).
- Percentile p: SE_own = sqrt(p(1-p)/n). Where p is 0 or 1 in either run, both SE come from
  pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2), sqrt(pbar(1-pbar)/n).

F133 repeats these values; its rows are checked the same way. No JS value is printed, so no
JS row can be checked.

## Decision

Supported if every deciding value matches and the call follows. Refuted if one fails under
the reviewed code's convention, with a concrete case. Undecided if a check cannot run. If the
values reproduce only with the loader as it ran when T135 was logged, that loader decides and
the committed loader's values are reported beside it.
