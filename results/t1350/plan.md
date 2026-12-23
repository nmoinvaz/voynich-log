# T1350 · Recount of T665, plan fixed before any count

Sources read before this commit: issue #953, results/t665/plan.md, t665.md, summary.md, voynich.md,
the T665, T698 and T1350 task rows, F774, and the raw files under `~/Source/voynich-log/dl`.
No T665, T658 or T652 script or other output was opened.

The issue names surface-laptop-4 and Python 3.10. This run uses a Mac, python3.14 `-I -B`,
standard library only, one process, nice 10.

## What is counted

1. For each of T652's 21 manuscripts: blocks and kept lines, from the raw files.
2. Openings (first letter of each kept line). Classes: the 11 commonest first letters over all
   kept lines, ties by code point, plus X.
3. Adjacent pairs (line above, line below) inside a block. First, second and last line fixed;
   the middle lines are permuted uniformly within their block.
4. Eligible: ordered pairs of different classes with exact expectation at least 5.
5. Per pair: exact distribution of the count per block by dynamic programming, convolved over
   blocks. p = min(1, 2 min(P(X>=obs), P(X<=obs))). BH at .05 over the eligible pairs of one text.
   Excess: passes with obs above expectation. Deficit: passes below; displaced when a passing
   excess in the same row or column has a strictly smaller raw p.
6. Null control: Random(665), 20 shuffles of the middle openings; pass with at least 18 without a
   BH call.
7. Power gate: Random(658), each eligible pair planted alone at 1.70 times its exact mean, rounded
   half up, 20 draws, BH over all eligible pairs, planted direction only; unreachable counts zero.
   Powered: at least 16/20. A text passes with at least 16 powered pairs.
8. ZL3b: the same on paragraph lines, plus q above ch counts, GC2a, IT2a and the replication count.

## Blind first pass

Units are matched to T665's IDs by language, block count and line count. Natural readings:
a line whose predecessor ends in a word-break mark loses its first token; empty lines are
dropped; blocks as the report's Limits section names them. Voynich openings treat ch, sh, cth,
ckh, cph and cfh as one sign each. A plant draw: shuffle every block, compute all p values,
replace the planted pair's p with the p at the planted count, apply BH.

## Reviewed-code pass

After the blind counts are committed and pushed, T665's, T658's and T652's code is read. Every
step the plan leaves unstated goes into unstated.csv with its effect, and the verdict is judged
under the reviewed code's convention, in scripts of my own that import none of theirs.

## Tolerances

- Exact values (blocks, lines, eligible, excess, deficits, kept deficits, observed counts, raw
  p counts, replication counts) match exactly.
- Exact p values, expectations, ratios and shares printed with rounding match when the recount
  rounds to the same printed value.
- Draw-based values, tolerance 4*sqrt(SE_T^2 + SE_R^2) plus half the last printed digit (0.5 for
  a count):
  - Powered pairs per text (and ZL3b's 51): SE_R = sqrt(sum_i P_i (1-P_i)), where
    q_i = own detections/20 for pair i and P_i = P(Bin(20, q_i) >= 16). SE_T = SE_R, since the
    reviewed per-pair values are not opened yet.
  - Clean shuffles per text: SE = sqrt(20 f (1-f)) with f the own call rate (clean/20), both sides.
    The report gives only "19 or 20" in prose; the gate table gives each value.
- A gate call (pass or set aside) must be the same.

## Deciding rows

Every value in F774 and in T665's report and summary tables: for each of the 21 texts blocks,
lines, eligible, clean, powered, gate call; for the passing texts excess, deficits, kept
deficits; ZL3b's eligible, powered, excesses, deficits, displaced, replication counts and q
above ch baselines; the raw p table; the ranges in F774; and the call (Unusual). Other numbers
in the prose (line-loss shares, size ratios) are recorded as beside.

## Rule

supported: every deciding value matches and the call follows. refuted: one fails under the
reviewed code's reading, with a concrete case. undecided: a check cannot run. A tolerance that
proves too tight is still reported as a failure and is not changed.
