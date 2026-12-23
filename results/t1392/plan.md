# T1392 plan: independent recount of T160 and T161

Written before any count. Sources read for the rule: results/t156_161.md (T160, T161 sections),
tasks.csv rows T160, T161, T1392, findings.csv rows F162, F163. Python standard library only.
Reviewed code (scripts/t156_161.py) not imported, not read until the counts file is written.

## Hypothesis
T160's and T161's printed values follow from the stated rules when recomputed by a runner who wrote neither.

## What the rules say
T160: share of paragraphs whose first word is also another paragraph's first word, also with the tall
glyph dropped, against 200 draws of a random word position per paragraph. Formulaic if p < 0.01.
Control: Apicius paragraphs must pass. T161: same with the last word.
Printed p values (0.005, 0.9701, 0.9751, 1.0) equal (1 + #draws >= observed)/(200 + 1): upper tail.

## Favors / refutes
- Favors: every deciding row below matches, Apicius passes (p < 0.01) and Voynich fails (p >= 0.01) in
  both tests, under the loader that reproduces the paragraph counts.
- Refutes: one deciding row fails under that reading (reported with file:line in checks.csv).
- Undecided: paragraph counts 285 / 170 cannot be rebuilt under any stated convention.
- "Word pair" in the T1392 hypothesis is not defined in the T160 or T161 rows. Pairs (first two words,
  last two words) are reported as descriptive extras and do not decide.

## Pre-registered conventions (unstated steps)
Voynich: ZL3b pages with $I=S and $L=B. A paragraph runs from a `<%>` mark to the next `<$>` mark across
loci (comment lines skipped). `<->` and `<~>` become word breaks, other `<...>` tags are deleted,
`[a:b]` becomes a, `.` and `,` break words (C1), empty words are skipped.
Loader axes tried: braces `{...}` deleted (L1, the early loader) or contents kept (L2); comma breaks a
word (C1) or is removed, joining (C2); words with `?` kept (Q1) or dropped (Q2). Tall glyph dropped =
delete every `p` and `f` letter from the word; a word that becomes empty never matches.
Apicius: the five thelatinlibrary files; each `<P>` block without `<b>`, not all capitals, with a leading
`N.` removed, is one paragraph; lowercase; a word is a run of a-z. Variants tried only if 170 is missed.
Null: per paragraph one uniform random word; the shared share is computed over the drawn words
(drop applied to drawn words for the dropped row). Exact null mean from
E = mean_i sum_w q_i(w) (1 - prod_{j != i}(1 - q_j(w))), with q_j(w) the share of paragraph j's words equal to w.
Own draws: 20000 per row, seed fixed (random.Random(1392)).
The loader that decides is the one reproducing 285 and 170 and the logged shares. If several reproduce,
the one matching the reviewed code's convention, read after the counts are written, decides; the
others are listed beside it.

## Tolerances
| Value | Rule |
|---|---|
| Paragraph counts, shares (as counts), commonest first and last words with counts | exact; shares to the printed digit (one decimal of a percent) |
| Null mean (printed, mean of 200 draws) | own exact mean within 4 * SE_t + 0.0005, SE_t = sd of one draw / sqrt(200) from own draws |
| p (T160 and T161 rows) | own p = (1+h)/(N+1), N = 20000. SE_own = sqrt(p(1-p)/N), SE_t = SE_own * sqrt(N/200). Match if |p_t - p_own| <= 4 * sqrt(SE_t^2 + SE_own^2) + 0.0005 |
| p at 0, 1 or the floor in either run | pbar = (h_t + h_o + 1)/(200 + N + 2), h_t = round(201 * p_t) - 1; SE_t = sqrt(pbar(1-pbar)/200), SE_o = sqrt(pbar(1-pbar)/N); same bound |
| Calls | Apicius p < 0.01 (passes); Voynich p >= 0.01 (no formula) for first, first dropped, last |

## Deciding rows
Paragraph counts (285, 170); five shares; printed commonest words and counts (Voynich first
tchedy 6, pol 5, polaiin 5, pchedal 4; last chedy 7, cheody 5, aiin 4, qokeey 4; Apicius first piper 11,
accipies 10, adicies 6; last inferes 50, apicii 5, liquamen 5); five null means; five p values; five calls.
Word-pair extras do not decide.

## Controls
Apicius control runs first. If Apicius fails to reproduce its counts or pass, the Voynich rows are not scored.
