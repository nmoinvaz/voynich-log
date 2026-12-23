# T958 · Does an independent recount reproduce T943's e and i runs?

Review of T943 (results/t943/plan.md, README.md, and the T943 rule on #546,
which is the T943 row of tasks.csv). Written before any count.

## Hypothesis

T943's published numbers follow from its stated rule when recomputed
without its code:

| Reading | Lines | Groups | Variable | Both long (X) | Expected | Upper p | Critical X |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 1462 | 794 | 88 | 311 | 306.03 | .1798 | 315 |
| IT2a | 1481 | 823 | 93 | 317 | 315.06 | .3838 | 324 |

Also published: variable-group X 100 / 117, variable-group expected
95.03 / 115.06, lines in variable groups 424 / 460, fixed contribution
211 / 200, exact size .04122 / .04178, exact power at 2^X .94824 / .94951,
and margin hashes dce0a624... (ZL) and f98be7f3... (IT).

## Method (independent)

New script scripts/t958_recount.py. Reads dl/ivtff ZL3b-n.txt and
IT2a-n.txt only. Does not import or run scripts/t943*, t806*, t854*,
t862*, t867*. Reading them is deferred until after stage A.

1. Pages: header lines with `$L=B`, each file's own (fRos included).
2. Lines: P-type loci. Tokens split on `.`, `,` and whitespace. `<->` and
   `<~>` end a segment and are not tokens. `[a:b]` takes `a`; braces and
   apostrophes are dropped; other `<...>` tags are dropped.
3. Slots: token index within the line, unreadable tokens included.
   First and last slot of the whole line are never eligible. Eligible
   words match `[a-z]+` after parsing.
4. E word: exactly one maximal run of e, no i. I word: exactly one
   maximal run of i, no e. Long = run of 2 or more.
5. Pair: E and I in the same segment, at least one token between, maximum
   slot distance in either order, ties to earliest E then earliest I. One
   pair per line, chosen over all segments of the line.
6. I frame: the word with the i run replaced by one marker.
7. Null: strata (page, I frame). Long-E flags fixed, long-I flags
   exchanged inside a stratum. Per stratum the joint count is
   hypergeometric(n, long E, long I). X = sum; exact convolution in
   integer arithmetic; inclusive upper p = P(X >= observed); expected =
   sum (long E x long I / n).
8. Critical X = smallest X with upper tail <= .05. Exact size and exact
   power under weights 2^X (no draws needed).

## Controls (run first, output kept)

- Pair selector: hand-built fixtures (both orders, tie, line edge, gaps,
  multiple runs, unreadables, adjacency), and a second selector that tries
  every pair by brute force; both must agree on every real line.
- Null: hypergeometric convolution against full enumeration of
  exchanges on small random strata sets, and a seeded Monte Carlo
  exchange on the real data.
- Determinism: two runs byte-identical.
If a control fails, the Voynich counts are not scored.

## Unstated steps

Where the plan is silent, stage A uses the defaults written above, then
the reviewed code is read and its convention adopted in stage B. Each
step goes into the unstated-steps table with the effect of flipping it
on X and p. The stage B numbers decide the verdict. A plan gap is a
defect to report, not a failing check.

## Decision rule (from the task)

- supported: every count reproduces exactly, and E and p to 3 decimals.
- refuted: one fails, with a concrete case as file:line in checks.csv.
- undecided: a check cannot run.

## Exploratory (not part of the rule)

- Hash reproduction needs the I-frame marker and row layout, which the
  plan does not state. Several markers are tried and labeled exploratory.
- Monte Carlo gate counts (7/188 ZL, 8/187 IT) depend on the draw
  procedure, which is only sketched in the plan. A best-effort replay is
  reported; a mismatch there is not a count failure.
- Wording conflict: the task says "farthest pair per segment", the plan
  says one pair per line. The plan is followed; the per-segment reading
  is shown beside.

## Amendments (written before the final run)

- Stage order as run: (A) recount with the defaults above, before reading
  any T943, T806, T854, T862 or T867 code; (B) read that code, adopt its
  convention for each unstated step, rerun, and compare with T943's
  published tables with scripts/t958_compare.py. Stage B decides.
- The per-segment reading of the pair rule is not computed. It has no
  defined X (a line could hold several pairs), so only the one-pair-per-line
  rule in plan.md is tested.
- Pair positions are not published by T943. Pairs are compared through
  its margins.csv and groups.csv rows (page, long E, short E, long I,
  both long) group by group, and through the 800 synthetic draws in
  trials.csv.
- A negative control for the comparison (T943 numbers against a P0-only
  recount and shifted draws) is run to show checks.csv can fail.
