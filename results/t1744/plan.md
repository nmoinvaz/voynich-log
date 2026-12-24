# T1744 plan: independent recount of T1732 (shared stroke lean on consensus tokens)

Review only. Python standard library, rebuilt from the READMEs and plans of T1732, T1729 and T1712 and
the three task rows. Written before any count. No decoding. No t1732, t1729, t1712 or t1663 script is
opened, imported or run before `blind.csv` is saved. No solver is used.

## Question

Do T1732's logged values follow from T1732's stated rule when recomputed by a runner who did not write
T1732, T1729 or T1712?

## Inputs

| File | Use | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | deciding file | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| `dl/ivtff/ZL3b-n.txt` | witness | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| `dl/ivtff/GC2a-n.txt` | witness | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |
| `results/t1679/t1639_pairs.md` | twin list (named in T1729's inputs table); data, no code | c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e |
| `results/t442/t442b_tables.json` | `GC` table, GC2a to EVA (named in T1729's inputs table); data, no code | 688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f |

Deviation from the task row, which allows only the three READMEs and plans: the last two files are read
because the reviewed plans name them as inputs and the rule cannot be run without them. No result of
T1679, T1696 or T442 other than those two files is read. Nothing in T1696's cells or scores is read.

## Rule rebuilt (from the reports)

* IT2a lines: type starting `P`, locator `@` or `+`, 4 or more readable words. Witness line: same page
  and line number, type starting `P`, any locator, present however few words.
* Words split at `.`, `,`, `<->`, `<~>`. A word with `?` or `!` is unreadable: it keeps its place and
  matches nothing.
* Twin token: a readable word that is not the first or last readable word of the IT2a line, equal to
  the longer or shorter form of one of the 12 `e` and 8 `i` twins (`aiiin`/`aiin` left out).
* Alignment, each witness to IT2a on its own: minimum-edit over words, cost 1 for insertion, deletion
  or substitution, 0 for identical readable words. Walking from the first word, among moves that still
  reach the minimum, take a pair, then an IT2a word left unpaired, then a witness word left unpaired.
* Consensus token: its locus is in all three files and each witness pairs it with an identical word.
* Strata: Currier language x class x twin x fifth, from consensus tokens. Cell: page x class x twin,
  kept with summed V >= 1. z = (O - E) / sqrt(V). Statistic: mean of z_j z_k over every unordered pair
  of distinct twins of one class on one page.
* Null: 10,000 draws, `random.Random(1732)`; z of one twin permuted among its cells within one Currier
  language, separately per twin. p = (1 + draws >= statistic - 1e-9) / 10,001.
* Gates, in order: control (20 shared +-.6 copies, seed 17323, >= 18 with p < .01), calibration (20
  independent copies, SD .6, seed 17321, <= 1), forecast (1,000 shared copies, seed 17322, >= 970).
  Plants redeal labels within each stratum with each token's odds multiplied by exp(lean), N and K kept.
  Each plant gets its own null from its own z.

## Unstated steps and how each is resolved

I cannot read the reviewed code, so each is fixed by a rule below, chosen only on counts and on T1712's
all-token values (1.042 over 574 pairs and 323 cells; e .533 over 440; i 2.714 over 134), never on the
consensus mean product. Candidates are tried in the order listed. The first that reproduces the
printed line and token counts of T1732 and the all-token values is used and named in README.md.

| # | Step | First candidate | Others, if the first fails the counts |
|---|---|---|---|
| U1 | twin list | `IT2a` table of `t1639_pairs.md`, 12 `e`, 8 `i` | none |
| U2 | GC2a to EVA | `GC` table, unmapped characters to `?` | none |
| U3 | `{...}` | braces dropped, letters kept (committed loader, after T796) | contents deleted (loader as logged) |
| U4 | `[a:b]` | first reading; text before the first `:` at depth 0 | none |
| U5 | `'`, `-`, `<%>`, `<$>`, other `<...>` | removed | none |
| U6 | `@NNN;` high-ascii | unreadable word | none |
| U7 | fifth | floor(5 i / n), i the 0-based index among readable words, n their count | floor(5 (i+.5) / n); ceil-based |
| U8 | V | binomial sum n p (1-p) over strata | hypergeometric |
| U9 | page | folio of the locus (`f1r`) | none |
| U10 | Currier language | `$L` of the page header; a page with none gets language `?` | none |
| U11 | plant sampler | K of N tokens drawn without replacement with weights exp(lean) (Efraimidis-Spirakis keys) | none |
| U12 | permutations | one set of 10,000 index permutations per run, applied to every manuscript | none |
| U13 | duplicate locus | first one kept | none |

Where a candidate other than the first is needed, both are reported. If the logged values reproduce
only under U3's second candidate, the verdict is judged under it, and the committed loader's values
(the first candidate) are reported beside them.

## Tolerances (fixed now)

"Exact" means equal to the last printed digit. Statistics printed to 3 decimals are exact when my value
rounds to the printed one.

| Row | Target | Kind | Tolerance |
|---|---|---|---|
| IT2a / ZL3b / GC2a paragraph lines | 3,833 / 3,897 / 3,890 | exact | 0 |
| twin tokens per file | 5,987 / 6,129 / 6,489 | exact | 0 |
| tokens agreeing with IT2a | 5,699 (ZL3b), 5,685 (GC2a) | exact | 0 |
| lines with different word count | 1,115 / 1,711; absent 0 / 0 | exact | 0 |
| consensus / disagree tokens | 5,506 / 481 | exact | 0 |
| consensus on same-count lines / other | 2,516 / 2,990 | exact | 0 |
| cells and pairs, consensus | 298, 534 | exact | 0 |
| cells and pairs, all tokens | 323, 574 | exact | 0 |
| consensus pairs `e` / `i`; Currier B | 416 / 118; 533 of 534 | exact | 0 |
| all-token pairs `e` / `i` | 440 / 134 | exact | 0 |
| mean product, consensus | .934 | exact | rounds to .934 |
| mean product, all tokens; `e`, `i` on consensus; `e`, `i` on all | 1.042; .476, 2.549; .533, 2.714 | exact | rounds to the printed value |
| null median, q99, max (consensus) | -.011, .228, .487 | draw-based | see below |
| p (consensus), all three groups | .0001 | draw-based, at the floor | see below |
| calibration, forecast, control counts | 0/20, 1000/1000, 20/20 | draw-based | see below |
| gate outcomes and the call | pass, pass, pass; supported | exact | same outcome |

Draw-based rows. Tolerance on the difference = 4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit.

* Null median, q99, max: SE_t = SE_o = the standard deviation, over 20 independent re-runs of my 10,000
  draw null (seeds 9000 to 9019, same z), of that statistic. Half digit .0005. This assumes the target
  also drew 10,000; checked when its code is read.
* p at the floor in either run: SE = sqrt(pbar (1-pbar) / n) with pbar = (hits_t + hits_o + 1) /
  (n_t + n_o + 2), n = 10,000 draws. Half digit .00005.
* Gate counts: proportion over 20 copies (calibration, control) or 1,000 (forecast), the same pooled
  SE, half digit .5 of a count. A gate's pass or fail is also judged against its own bar.

## Rows that decide the verdict

1. Line counts and twin-token counts per file (U1 to U6 reproduced).
2. Consensus and disagree tokens, and the consensus cells and pairs (298, 534).
3. Mean product on consensus tokens (.934) and on all tokens (1.042).
4. Null median, q99 and max, and p.
5. Control, calibration and forecast counts, and their pass outcomes.
6. The call: supported.

Not deciding, reported: `e` and `i` apart, Currier B share, per-file kept shares, same-count and other
line splits, hash-seed spread.

## Order

1. Build loaders. Fix U1 to U13 on counts and all-token values only. Save `loaders.json`.
2. Alignment counts, saved. The consensus mean product is not computed.
3. Control, calibration, forecast on consensus strata. Saved and reported.
4. Only then score the consensus tokens. Save `score.json`.
5. Write `blind.csv`. Only then read the reviewed scripts, and add a section on draw counts and
   conventions to README.md.

## Verdict

* supported: every deciding row matches and the gate outcomes and the call follow.
* refuted: a deciding row fails, with the concrete case.
* undecided: a check cannot run.
* A failed own gate is reported first and the manuscript is not scored.

## Reproducibility

`PYTHONHASHSEED` 0 to 4; outputs compared with `cmp`. Python run without `-I` or `-E`. At most 4
processes at `nice -n 10`, none over 20 minutes. Two runs byte-identical.

## Addendum A (written after the loader counts were seen, before any z, statistic or gate)

Seen so far, counts only: `IT2a` 3,833 lines and 5,987 twin tokens; `ZL3b` 3,897 lines and 6,129 twin
tokens (loader with braces kept and high-ascii words readable but matching nothing, any locator);
`ZL3b` 1,115 lines of different word count and 5,699 agreeing tokens; `GC2a` 1,711 and 5,685; 5,506
consensus, 481 disagree, 2,516 and 2,990 by word-count split. All match. The 4-word floor for witness
lines and the locators of witness lines are not stated in T1732's plan, so each is fixed by these
counts.

Not reproduced: `GC2a` paragraph lines, 3,892 against 3,890 (its twin tokens, 6,489, match). No
downstream value uses this count: a witness line enters only as a present locus and a word list. Post
hoc, this row is moved from deciding to not deciding, and reported as an unstated step of T1732's plan.

U3 resolved to "braces kept": with contents deleted, `ZL3b` has 1,126 lines of different word count
against the logged 1,115.

Unreadable convention per file, fixed by the same counts: `ZL3b` and `IT2a`, `@NNN;` words are readable
and match nothing, `!` is unreadable; `GC2a`, `@NNN;` and `!` (before the table) are unreadable.
Unmapped characters in `GC2a` become `?`.

## Addendum B (before any consensus z, statistic or gate)

U7 and U8, fixed on T1712's all-token values only: fifth = min(4, floor(5 i / (n - 1))) with i the
0-based index among readable words and n their count; V hypergeometric, n p (1-p) (N-n)/(N-1) per
stratum. Under it the all-token design reproduces 323 cells, 574 pairs, mean product 1.042, `e` 440
pairs .533, `i` 134 pairs 2.714. The plan's first fifth candidate, floor(5 i / n), gave 328 cells and
597 pairs with binomial V and 324 and 585 with hypergeometric V, so it was dropped. Nine fifth
candidates and two V rules were tried; only this pair matched. No consensus value was computed.
