# T869 · Independent recount of T860's i-run direction

Review of results/t860 (plan.md, README.md, scripts/t860_*.py read for set iteration and the cap) and
T412b's pairing rule. Recount written without importing or copying T860 code: scripts/t869_recount.py.
Inputs: dl/ivtff/ZL3b-n.txt, IT2a-n.txt (sha256 as in results/t860/sources.csv).

## Hypothesis
T860's counts (3,866 comparable; 71 discordant; ZL longer 52, IT2a longer 19; unsigned rate .018),
its page tables and its exact page-swap p follow from its stated rule when recomputed independently.

## Rule reimplemented (from t860 plan/README, T412b.agreement, and the loader it names)
Loader (T412b `lines`, read at scripts/t328_gap_junction.py:12-28, reimplemented): paragraph loci
(type P*) on pages whose header says $L=A or $L=B; first alternative of [a:b]; `<->` is a word space;
other <...> tags deleted; {x} unwrapped; `,` and `.` split words; keep words that are only a-z; keep lines with
one or more words. Page keyed by folio; ZL layout A/B labels the sample.
Pairing: pages in both files with equal retained line counts; lines paired in order; equal retained word
counts; words paired by index. A word counts when it has exactly one maximal run of `i` on each side and the
remaining glyph frame (text before the run, text after it) is identical. Length = min(run, 4).
Discordant: lengths differ. D = (ZL longer) - (IT2a longer). Page swap null: each page's signed contribution
(ZL longer - IT2a longer) flips sign independently; exact two-sided p = P(|D*| >= |D|) with ties counted;
supported at p <= .05. Numeric sample: ZL A/B P keys present in both files, equal positive raw token counts
(unreadable slots kept), both words readable at the focal position, same frame and cap rules.

## Checks (all fixed before any count)
| id | check | pass if |
|---|---|---|
| C1 | denominator | 3,866 |
| C2 | unsigned rate | 71/3866 rounds to .018 |
| C3 | counts | ZL longer 52, IT2a longer 19, D +33 |
| C4 | pooled p | .000707 (6 s.f. match of exact fraction) |
| C5 | A and B rows | 1,182 13/7 p .148438; 2,684 39/12 p .003598 |
| C6 | page tables | per-page comparable, ZL, IT counts equal results/t860/pages.csv and unsigned.csv; differences.csv rows equal |
| C7 | numeric restricted row | 4,182 comparable, 55 against 23, p .002461; A 13/7; B 42/16 |
| C8 | p arithmetic | pooled p from independent DP (integer array) equals the dict convolution result; brute force over all flips on random reduced page sets equals DP; Monte Carlo of the swap null within 3 s.e. of exact p |
| C9 | self-copy | pairing a file with itself gives zero discordances |
| C10 | cap | 4+ pooled: a run of 5 against 4 is not discordant; check against T860's tables as well as a hand case |
| C11 | gap marks | no retained word is formed by joining letters across `<->` or `<~>` in a line that enters the pairing |

C11 follows the coordinator's note: `<->` and `<~>` are word spaces. A joined word is a failing case, reported
with file:line. Its effect on the headline is measured separately as exploratory (marks read as spaces in both
files; D, p recomputed). That variant is not part of the verdict.

## What would refute
Any of C1-C11 fails with a concrete case (file:line, or page/line/word). C3/C4 are the claim; C11 is a
parse-hygiene failure and counts against the rule as written.

## Decision rule
supported: every check passes. refuted: any check fails with a concrete case. undecided: a check cannot run.
Anything done after seeing results is labeled exploratory.
