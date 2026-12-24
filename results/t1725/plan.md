# T1725 plan: independent recount of T966 (F1096)

Issue #1331. Written before any trait value of a scrambled or plain text was computed. Nothing is committed
or pushed from this sprite (no credentials); the file's sha256 is recorded in README.md instead.

## What is reviewed

T966's values: a two-pass letter scramble of the Latin, Italian and German Bibles (one key per line, then
one per page) meets the one-edit trait that neither pass alone nor plain text meets.
- sort+swap meets it in 3 of 3 Bibles, sort+disk in 2.
- No two-pass arm misses fewer core traits than plain in both layouts.
- Median core traits missed of 9: plain 6 (A) and 7 (B).
- Line full meets one-edit in all 6 cells, medians 89.6 to 92.7.
- Plain medians 57.7 to 71.3, none in band; Timm 97.3 in both layouts.

## Inputs read before counting

Only `results/t966/{README,plan}.md`, `results/t963/plan.md`, the T963/T966 rows of `tasks.csv`, and the
column names of `results/t966/*.csv`. Shared (not t963/t966) code read: `scripts/scorecard.py` and the
helpers it imports. No t963 or t966 script is opened before `blind.csv` is saved.

## What is rebuilt (own code, `scripts/t1725_recount.py`)

- Bible loader (words = maximal letter runs inside `<seg>`, HTML unescaped, lower-cased, NFC).
- Layout: A and B Voynich line skeletons, greedy wrap, stream from word 0 (A) or 30,000 (B), scale =
  mean length of the stream's first 20,000 words over the Voynich mean glyphs per word.
- Passes: disk, swap, turn, sort, full, fixed substitution, fixed sort; two-pass composition (line first).
- Trait `oneedit` (share of types with count >= 2 among the first 10,000 tokens that have a one-edit
  neighbor among all those types), the drift step as T966 words it (fsum, midranks, all-tied rho 0),
  the band test, the 9-core-trait count, the 8-of-10-seeds cell rule, the 2-of-3-Bibles arm rule.

## What is taken from shared code (listed as unstated steps)

`scorecard` functions `structure`, `skeleton`, `edge`, `within`, `reset`, `word_mi`, `near`, `halves`,
`equal_pages`, `FLOOR`, and `results/scorecard_targets.json` (T209). The Voynich target values are the
published ones; the manuscript is not rescored except for the one-edit control below.

## Unstated steps (take the reviewed convention, judge under it)

| # | Step | Convention taken |
|---|---|---|
| 1 | Unit of a Bible word | one letter (Unicode L or M), per `slot_types.bible` as it stands |
| 2 | Braces `{..}` in Bible segs | not deleted (the loader on main keeps letters inside) |
| 3 | Glyph units of Voynich/Timm | `song_check.TOK` via `vx.glyphs` (cth, ckh, ... as one) |
| 4 | Voynich A/B parse (ZL3b, `[a:b]`, `{..}`, commas, `<->`, `<~>`, fRos) | `zl_lines` as `scorecard.structure` |
| 5 | Draw order inside a key stream | free: own `Random('1725:...')`, so draws differ and values are compared by tolerance |
| 6 | Alphabet draws: disk 4 alphabets per pass and seed, a line/page picks one at random | as plan |
| 7 | swap: first page random alphabet, each later page swaps the images of two random letters | as plan |
| 8 | turn: k in 1..3 per line, rotation of first k letters, k mod length | as plan |
| 9 | sort: a per-line (page) random alphabet order for the line (page) pass; one order everywhere for "fixed sort" | inferred from "one fixed sort" |
| 10 | full: a fresh uniform random permutation per line | as row |
| 11 | Fixed key: one random permutation of the alphabet used on all text | inferred |
| 12 | Median of core misses | over 3 Bibles x 10 seeds (30 values) per layout; the median of the three per-Bible medians is also shown |
| 13 | Drift test | equal-page cut `scorecard.equal_pages`; 200 reps `Random(6)`, p=(1+hits)/201; drift = rho >= .1 and p < .01 |
| 14 | Word stream cap | stop at the first seg end after 60,000 words (the loader's cap; sets the stream and the alphabet "every letter of that Bible"). Changed from "none" after the first gate run showed 534,301-word Latin; the only trait value seen was plain Latin A one-edit in a control line (unchanged by the cap) |
| 15 | R and reset | miss if edge excess < .02, else normal band (plan) |
| 16 | Band | `abs(v-t) <= max(.25|t|, FLOOR)`; one-edit floor .03 so band starts at .7492 (A) and .7479 (B) |
| 17 | Seeds | 0..9; a seed sets keys (`Random('1725:{level}:{pass}:{text}:{layout}:{seed}')`) and the `traits` sampling seed |

## Texts and counts

Arms: plain, line sort, line full, page swap, page disk, and two-pass disk+swap, disk+disk, disk+sort,
sort+swap, sort+disk, turn+swap, turn+disk. Controls: Timm (A and B), fixed substitution, fixed sort.
10 seeds, 3 Bibles, 2 layouts.

## Controls, run first, output kept even if failed

1. Word counts per layout equal T963's gate line: Latin/Italian/German A 11194, B 22996 (exact).
2. Fixed substitution scores identically to plain on all 9 core traits (exact, every cell, 60 of 60).
3. Line full key plus page key (full line then swap/disk) equals the composed line key (letter for letter).
4. Line turn then page sort equals page sort (letter for letter).
5. First-line gain, line-final shortening, last-line fill of every arm equal plain's (layout traits).
6. Positive control: Timm in place of a two-pass arm calls `oneedit` as a new trait against plain
   (Timm meets in both layouts, 10 of 10; plain does not).
7. Negative control: fixed substitution text calls no new trait.
8. Positive planted check: `oneedit` of a text with a known neighbor structure (own toy) equals the hand count.
9. One-edit trait on Voynich A and B recomputed by my code equals the published .9989 and .9972 to 4 digits.
If any control fails: report it, do not score the arms, verdict control-failed.

## Decision rule and tolerances (fixed now)

Deciding rows (all in blind.csv):
- D1 oneedit median over 10 seeds for each of the 12 arm/text arms x 6 cells in the claim: plain, line sort, page swap,
  page disk, line full, sort+swap, sort+disk (7 arms x 6 cells = 42), and Timm A, B.
- D2 calls: oneedit Bibles met per arm (target: plain 0, line sort 1, page swap 1, page disk 0, line full 3,
  sort+swap 3, sort+disk 2); new traits of sort+swap and sort+disk = oneedit.
- D3 median core missed of 9, plain A 6, B 7.
- D4 call: for each of the seven two-pass arms, "misses fewer than plain in both layouts" is false.
- D5 line full oneedit: all six cells in band, medians 89.6 to 92.7.
- D6 gate outcomes: all pass as T966 reports.

Tolerances:
- Counts, word counts, plain and Timm oneedit (deterministic given text): exact; the value matches to
  the printed digit (|diff| <= half the last printed digit, .05 percentage points).
- A draw-based median over 10 seeds (oneedit of scrambled arms, core missed): match if
  |own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit. SE = 1.2533*sd/sqrt(10),
  sd the sample sd over the 10 seeds of the same cell. SE_t from the target's own per-seed rows in
  `results/t966/arms.csv` (a result file, not a script); SE_o from my seeds. Core-missed medians use the
  per-cell sd of the missed count averaged over the 6 cells (variance mean) and n = 30; half digit .25.
- Seeds-in-band counts k of 10 (draw-based): pbar=(k_t+k_o+1)/22, SE=sqrt(pbar(1-pbar)/10) each,
  difference tolerance 4*sqrt(2)*SE (+ .05 for the printed integer). Reported, not deciding alone;
  used for a call only when my call differs from the target's (the differing call matches if the
  cell counts match under this rule, and is then flagged "within draw noise").
- Calls (Bibles met, new trait, "misses fewer"): must equal the target's.
- Dependence on hash seed: my numeric paths use sorted order and `math.fsum`; I run the full script under
  PYTHONHASHSEED=0 and 1 and compare bytes; also hash seeds 0..4 on the one-edit and drift values.

Verdict:
- supported: every deciding row passes, all controls pass.
- refuted: one deciding row fails, naming the cell (file:line of the row in blind.csv/checks.csv).
- undecided: a control or step cannot run.
- control-failed: a control fails (arms are not scored).
Where the loader as logged differs (braces deleted vs kept): if the values reproduce only under the old
loader, judge under it, say so, and show the committed loader's beside it. Not expected: tested on the data
by counting braces in the Bible segs.

## Not attempted

No decoding of the manuscript. The solver is not used (`git log -1 --format=%h -- solver` not applicable).
