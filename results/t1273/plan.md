# T1273 plan: recount of T791

Committed before any count.

## Read so far

`results/t791/plan.md`, `README.md`, `t791.md`; F889 in findings.csv; issue #876; the T442b table (`results/t442/`) and the T442 IVTFF reader, which the plan names as input.

The search for F889 also printed the ledger row F1279 (T1188, a replay of T791). It adds that `%`, `+`, `!` are one class. The file names in `results/t791/` were listed; no other file there was opened.

## Input

`~/Source/voynich-log/dl/ivtff/GC2a-n.txt`, sha256 `b09570cb...`, and the `GC` table of `results/t442/t442b_tables.json`.

## Parse

1. Paragraph loci only (type starts with `P`). A line is one locus.
2. Drop `<!..>` comments and tags; take the first reading of `[a:b]`; drop ligature braces.
3. Split words at `.`, `,` and drawing gaps (`<->`, `<~>`).
4. A unit is one `@nnn;` code or one character. Spell each word in EVA through the table; an unmapped unit or `?` gives `?`.
5. A pair is a word and the next word on the same line. Both must be free of `?`. A pair is not joined across a dropped word.
6. sh word: holds one of `2 3 5 % + !`. Its shape is the first such code: `2`, `3`, `5`, or rare (`% + !`).
7. ch word: holds `1` and no sh code.
8. q next: the next word's EVA spelling starts with `q`.
9. Section is the page header `$I`, language `$L` (missing is its own value).
10. Word: the EVA spelling. Frame: the EVA spelling with the first `sh` written `ch`.

## Counts

- sh and ch units; units per shape; q-next shares.
- Control: q share of sh minus ch within section x language x frame, weights n1 n0 / (n1 + n0). p one-sided: (1 + shuffles at or above) / 10,001, sh/ch labels shuffled within stratum.
- Gap per shape: the same estimator, one shape against all ch words.
- Shape tests: A page x last two EVA letters; B section x language x word; C line. Statistic: the generalized Mantel-Haenszel chi-square of 4 classes by q (3 df, hypergeometric covariance summed over strata). Class labels shuffled within stratum 10,000 times, p as above.
- Informative words: units in strata holding both q outcomes and at least two classes.
- Gate: 200 runs per arm, 8 arms, as in T791's plan. q is drawn at the real share of each section x language x word cell.
  - none: real classes shuffled within A strata.
  - plant: none, with +.08 added to the share for classes 3, 5, rare (capped at 1).
  - independent word, page, line: per group, each class's weight (its overall share) is multiplied by exp(z_k) and the q log odds moved by z, all standard normals, independent. A cell share of 0 or 1 stays.
  - tied: one z per group; weights of 3, 5, rare multiplied by exp(z), q log odds plus z.
  - A call is p <= .05. Each stratification's 10,000 shuffles are drawn once per arm set and reused.
- First-gate and line-count numbers in T791's plan.md are read from the same arms.

## Tolerances

| Value | Match |
|---|---|
| counts of words, strata units | exact |
| gaps in points | equal at 1 decimal |
| statistics | equal at 3 decimals |
| p values | within 3 sqrt(p (1 - p) / 10,000), p from the recount |
| gate counts of n runs | within 3 sqrt(n q (1 - q)), q = k / n from the recount; (k + 1) / (n + 2) when k is 0 or n |
| pass or fail of a gate bar | same outcome |

## Deciding rows

Every number about T791's scored run or its second (ruled) gate in F889, `README.md` and `t791.md`: unit and shape counts, informative words, gaps, statistics, p values, gate counts and bar outcomes.

Not deciding, reported beside: the first gate and line counts in T791's plan.md (history before the ruling), and the pre-filing "+8 on shape 3 alone, 49% to 64%", which states no design and has no run among the files read.

## Decision rule (issue #876)

supported if every deciding value matches; refuted if one fails under the reading above (with the reviewed code's convention where the plan leaves a step unstated), with a concrete case; undecided if a check cannot run.

## Order

Plan, then the blind first pass, each committed and pushed. Only then T791's and T788's code is read.

## How the gate is computed (stated before any count)

Applying 10,000 stored permutations to 4,800 simulated data sets is too slow in the standard library. So a gate call uses the 3 df chi-square tail of the same statistic, and runs 10,000 fresh shuffles only when that tail is between .03 and .08. The shortcut is checked against full shuffles on 60 runs outside the band. The score's p values use full shuffles.
