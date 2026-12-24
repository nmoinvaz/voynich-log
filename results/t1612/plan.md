# T1612 plan: is the line drift a habit of the B scribes or a rule of the script?

Written before any position, rightwardness or D value was computed. Measure only; no decoding.
IT2a decides. ZL3b is exploratory (run with the same code and the same bars, labeled exploratory).

## Question

Feaster's drift (words starting ch, o, or holding t sit further right in a paragraph line than their
sh, qo, k twins) shows in Currier B for all three pairs in T1600's ZL3b run and in A for none.
Habit of the B scribes (hands 2 and 3): A shows none, even at a sample as small as A's.
Rule of the script: A at equal size shows a drift close to B's.
The two readings are separable only if A's sample has the power to see a drift of B's size. The
positive control tests that first. If it fails, the pair is undecided.

## Data and loader

- Files: DL/ivtff/IT2a-n.txt (deciding), DL/ivtff/ZL3b-n.txt (exploratory). DL is a command-line argument.
- Page header `<fNN> <! ... >`: language is `$L` (A or B), hand is `$H`. Pages without `$L=A|B` are
  dropped and counted.
- Lines: loci `@P*` and `+P*` only (paragraph first and continuing lines; types P0, Pb, P1 ...), as T1600.
  Loci `*P`, `=P`, labels (L, R, C ...) are not used. Exploratory, not deciding: the same run
  with `*P` and `=P` added is reported as a sensitivity row.
- Markup, in this order:
  1. ZL `[a:b]` keeps the first reading `a`.
  2. `<...>` tags removed (`<%>`, `<$>`, `<@H=n>`, `<!...>` comments).
  3. ZL `{..}` keeps its content (T796 convention: letters inside braces are kept).
  4. Commas, `.` and drawing gaps `<->` and `<~>` all read as word breaks. A drawing gap does not
     split the line into segments (that is T1610's question, not this one).
  5. A word is kept only if it fully matches `[a-z]+` afterwards. Words with `?`, `!`, `'`, or an
     `@NNN;` code are dropped from the line before indices are counted.
- A line is eligible if it keeps at least 4 words. Rightwardness of a word r = index / (n - 1),
  n = kept words. Mid-line = neither first nor last. Scored tokens are mid-line only.
- Glyph units: `cth ckh cph cfh ch sh` one unit each (longest match), every other character one unit.

## Twin pairs (listed from type counts alone, before any position is computed)

Per scored set (a language, a hand cell, or an equal-size subsample), a type enters only if it has at
least 30 mid-line tokens in that set.

| Pair | A-form (expected further right) | B-form | Rule |
|---|---|---|---|
| ch/sh | first unit `ch` | `sh` + same rest | rest identical, units compared |
| o/qo | first unit `o` | `q` + the A-form | e.g. ol / qol |
| t/k | a unit `t` at position i | same type with unit i = `k` | all other units identical; `cth` and `ckh` are their own units and are not t or k |

A type can enter more than one pair (t/k at different positions). That is allowed; it is rare.
Pair lists are written to results/t1612/pairs_*.txt by the control stage.

## Statistic

Per twin pair p: d_p = mean r(A-form tokens) - mean r(B-form tokens).
D = sum_p w_p d_p / sum_p w_p with w_p = n_A + n_B (mid-line tokens of the two forms).
Also reported: number of pairs with d_p > 0, and the number of pairs.
(The rule says "token-weighted"; the weight w_p is my choice and is stated here.)

Percentile q of a list of N values: nearest rank, sorted[ceil(q N) - 1]; median = mean of the two
middle values for even N.

## Distributions

- A's null: 1,000 within-line shuffles of mid-line words (first and last fixed) of A's eligible lines,
  D computed on A's own pair list. Seed 16121. Gives A's p95 and p99.
- B at A's size: 200 draws; each draws A's eligible-line count from B's eligible lines at random
  without replacement (seed 1612, one set of draws shared by the three pairs). Per draw the twin pairs
  are re-found inside the draw with the 30-token threshold, so the whole procedure runs at A's size.
  A draw with no pair for a glyph pair is excluded for that pair and the exclusions are counted.
  Gives B's median, p2.5 and p97.5 per pair.

## Positive control (scored first, before A's D is computed)

Stage `control` computes: the line, token and twin-pair counts; B's 200 equal-size draws (needed for the
plant size, nothing else of A is scored); the control. It writes results/t1612/control_<src>.json.
Stage `score` refuses to run a pair whose control did not pass.

Per glyph pair, with A's own pair list:
1. Plant size Delta = B's median D at A's size for that pair.
2. Copy of A: every line's mid-line words are shuffled within the line (a fresh shuffle per draw).
3. Plant: scanning mid-line slots from right to left, each A-form token of a listed pair, with
   probability q, swaps with the word one slot to its right if that slot is still mid-line. Each pair
   is planted separately.
4. q is chosen by bisection on [0, 1] (14 steps) so that the mean planted D over 30 copies (common
   random numbers, seed 16124 + pair index) equals Delta. If q = 1 does not reach Delta, q = 1 is used and
   the shortfall is reported.
5. 20 planted copies (seed 16125 + pair index). A copy passes if its D exceeds A's null p99.
   Bar: at least 18 of 20, else the pair is undecided (control-failed).
6. Negative check, reported, not deciding: 20 unplanted shuffled copies (seed 16126 + pair index);
   expected at most 1 of 20 above A's null p99. A miss flags a fault in the null or the draws.
The report prints Delta, A's null p95 and p99 and the ratio Delta / p99 beside the pass count. The bar
is not changed whatever the ratio is.

## Decision rule (as in the issue, fixed)

A pair is decidable if A has at least 5 twin pairs for it and its control passed. A with fewer than 5
twin pairs: that pair is undecided and not scored.
For a decidable pair, with D_A the observed value in A:
- S (supports a B scribes' habit): D_A < B's p2.5 and D_A < A's null p95.
- R (supports a rule of the script): B's p2.5 <= D_A <= B's p97.5 and D_A > A's null p95.
- M otherwise.
Verdict over the three pairs:
- supported if S holds for at least 2 pairs;
- refuted if R holds for at least 2 pairs;
- mixed if at least 2 pairs are decidable and neither holds;
- undecided if fewer than 2 pairs are decidable (the 2-of-3 bar cannot be reached; the issue's "mixed
  otherwise" is read to need 2 decidable pairs; this is my choice);
- control-failed if the controls of all pairs that have 5 twin pairs failed.
Not deciding: D by hand 1, 2, 3 within A and within B (own pair lists at the 30-token threshold in
each cell, with a 1,000-shuffle null p99, seed 16127; cells with fewer than 5 twin pairs print n/a).

## Seeds and determinism

All random streams are `random.Random(seed)` objects with the seeds above. Every iteration over types
and pairs is over sorted lists, so output does not depend on set or dict order. Check: two runs, and
PYTHONHASHSEED 0 to 4, compared byte for byte.

## Open choices the issue leaves, fixed here

Loci (@P, +P only); the pair weight (n_A + n_B); the 30-token threshold inside each equal-size draw;
t/k excludes cth and ckh; the plant mechanism; seeds other than 1612; hand cells not deciding.
If one of these proves wrong, both readings will be reported; the bars stay.

## What the data can and cannot say

It can separate "A shows no drift while having the power to see B's size" from "A shows a B-sized
drift". It cannot separate a scribe's habit from a hand-by-language confound: hand 1 writes nearly all
of A, so a hand-1 habit and a language rule coincide in A (T065, F060; T496, F585). A supported
verdict means "the B hands' habit or an A-hand 1 trait", not a hand-only result.
