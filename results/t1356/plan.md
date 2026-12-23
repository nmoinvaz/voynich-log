# T1356 plan: independent recount of T166 (reading disagreement by hand and section)

Written before any count. Python standard library only.

## Hypothesis

T166's values in results/t162_169.md lines 31-48 and F168 follow from T166's stated rule:
on lines with equal word counts in ZL3b and IT2a, the share of words read differently
(hands 1-5: 7.2, 6.6, 7.0, 17.8, 12.5% over 6,598, 7,353, 7,388, 343, 697 words, chi-square 90,
page-permutation p 0.006; sections B, C, H, P, S, T: 4.8, 17.5, 7.5, 11.4, 6.8, 8.7% over
4,410, 445, 7,716, 1,180, 7,216, 1,479 words, chi-square 166, p 0.002; 500 draws).

## What favors it, what refutes it

- Favors: an independent rebuild from the written rule gives the same counts, shares, chi-squares
  and p values within the tolerances below, and the call (dependent if p < 0.01) follows.
- Refutes: any deciding value fails under the stated rule plus the reviewed code's conventions
  for unstated steps. The concrete failing case is reported as file:line in checks.csv.
- Undecided: a check cannot run, or the only mismatch is a p that lies inside tolerance but
  flips the call (p near 0.01) because of draw noise.

The evidence can deliver both outcomes (counts are exact). No control is needed beyond the
self-consistency checks below (rebuilt totals, chi-square from printed counts and shares).

## Order of work

1. Blind recount from the report text only (my own conventions, listed below), saved to
   results/t1356/blind_*.csv. The named script (scripts/t162_169.py) is not read or run until
   that file exists.
2. Read the reviewed code, list every convention that differs from or fills a gap in the
   report in the unstated-steps table, rerun under the reviewed code's conventions.
3. Judge the numbers under the reviewed code's conventions (task rule). Blind-versus-code
   differences are reported as plan defects, not failing checks.

## Blind conventions (my own; replaced by the reviewed code's in step 3)

- Pages: `<fNN>` headers matched by folio name in ZL3b and IT2a. Hand from `$H`, section from
  `$I` in the ZL3b header. Hand test uses `$H` in 1..5. Section test uses `$I` in B,C,H,P,S,T.
- Lines matched by locus id (text before the first comma inside `<...>`).
- Text: inline `<...>` tags removed; `[a:b]` takes `a`; `{x}` keeps x; apostrophes dropped;
  `@NNN;` kept as one token; words split at `.` and `,` (variant: `,` removed instead).
- A line enters when ZL and IT word counts are equal. A word is read differently when the
  strings at the same index differ.
- Chi-square: Pearson on the 2 x k table (differs, same) by group, no continuity correction.
- Permutation: group labels shuffled among pages (page n_words and n_diff fixed), 500 draws,
  random.Random(1356), p = (1 + draws with chi-square >= observed) / 501.

## Tolerances (fixed now)

| Value | Match rule |
|---|---|
| Words per group, differing words per group (exact counts) | exact |
| Share read differently | own share x 100 rounded to 1 decimal equals the printed value |
| Chi-square (hand 90, section 166) | exact: own value rounded to integer equals printed |
| Page-permutation p, draw-based | own p within 4 x sqrt(SE_t^2 + SE_o^2) + 0.0005 of the printed p; SE = sqrt(p(1-p)/500) from own p, SE_t = SE_o x sqrt(500/500) = SE_o (draws not reported, own = 500); a p at the floor 1/501 matches a p at the floor |
| Call (dependent iff p < 0.01) | own call equals printed call for both hand and section |
| Draw-based value outside tolerance | fails; a second run with 20000 draws is exploratory and labeled so |

At printed p 0.006 and own SE about 0.0035, the hand p window is 0.006 +/- 0.0203.

## Deciding rows

All 11 group word counts, all 11 differing-word counts (via shares), both chi-squares, both p
values, both calls. Self-consistency rows (total words, chi-square recomputed from printed
counts and shares) are informative and do not decide.

## Verdict rule

supported if every deciding value matches and the call follows. Refuted if one fails under the
reviewed code's conventions, with a concrete case. Undecided if a check cannot run or the call
flips only through draw noise inside tolerance. Runs are seeded; two runs must be byte-identical.
