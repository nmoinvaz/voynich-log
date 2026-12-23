# T1475 plan: recount of T412c

Written before any count.

## Sources read before the counts

- Issue 1078, results/t412c/t412c.md, T412's row in tasks.csv, F445 in findings.csv.
- The report does not state the whole rule (units, controls, decision rule). Only the docstring at
  the top of scripts/t412c_bench_gallows.py was read, not its code.
- Raw IVTFF files ZL3b-n.txt and IT2a-n.txt under ~/Source/voynich-log/dl/ivtff.

## What is counted

For ZL and IT2a, pages grouped by the header $L as A, B and AB (pages without $L are left out).

1. Keep loci whose type starts with P. One locus is one line.
2. Strip <! ...> comments; <-> and <~> break words; drop other <...> tags; [a:b] takes a.
3. Two loaders: `keep` removes only the brace characters; `drop` deletes {...} with its letters.
4. Drop apostrophes. Split at `.` and `,`. `?` and @nnn; codes stay in the word as other signs.
5. Gallows units: cth ckh cph cfh first, then t k p f. A word counts if it has exactly one unit
   and it is t, k (plain) or cth, ckh (bench). Identity is its t or k.
6. Pairs: every unordered pair of counted words in one line: PP, BP, BB. A pair is dropped when
   the two words are equal after the whole gallows unit is replaced by one mark.
7. O = agreeing pairs. Null: identities shuffled within (page, class), 500 times, pairs fixed.
   E = mean agreeing count, D = O/E - 1, z = (O - E)/SD (population SD).
8. Positive control, 50 draws of 100 permutations: on each page the real bench words are removed
   and min(n bench, n plain) random plain words are relabeled bench. Report median z(BP), share
   z >= 3, median D(BP)/D(PP).
9. Negative control, 50 draws of 100 permutations: bench identities shuffled within page. Report
   median z(BP) and share |z| < 3.
10. Control passes if pseudo share z >= 3 is at least .80 and shuffled share |z| < 3 is at least
    .95. Call per transcription on AB: same letter if z(BP) >= 3 and D(BP) >= .5 D(PP); distinct
    if z(BP) < 2; else undecided. Verdict: the shared call, else undecided.

Seeds are fixed, so two runs must be byte-identical. No set or dict order is used.

## Tolerances

- Exact (match exactly): pair counts, control pass or fail, calls, verdict.
- Draw-based: |T412 - recount| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit, with
  SE_t = SE_o sqrt(own draws / target draws). Planned draws equal the stated ones, so SE_t = SE_o.
  - z: SE_o = sqrt((1 + z^2/2)/500).
  - D: SE_o = (1 + D) SD / (E sqrt(500)).
  - D(BP)/D(PP): SE_o = |R| sqrt((SE_BP/D_BP)^2 + (SE_PP/D_PP)^2).
  - control medians: SE_o = 1.2533 SD(over 50 draws)/sqrt(50).
  - control shares: SE = sqrt(p(1-p)/50); at 0 or 1 in either run, both SEs from
    pbar = (hits_t + hits_o + 1)/(50 + 50 + 2).

## Which rows decide

- Deciding: PP and BP pair counts, D, z and D(BP)/D(PP) for ZL and IT2a in AB, A and B; every
  cell of the control table; the calls, the control outcome and the verdict; the same values as
  quoted in F445 and the issue.
- Not deciding: the three bench-bench columns (the rule calls them descriptive).

## Loader

The report predates the current loader, so both are counted. The deciding loader is the one the
reviewed code used, confirmed after the blind push; the other is reported beside it.

## Decision rule

supported if every deciding value matches and the control outcomes and calls follow; refuted if one
fails under that reading, with a concrete case; undecided if a check cannot run.
