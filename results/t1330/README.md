# T1330: independent recount of T702 (openers against in-line neighbors)

**Verdict: supported.** Under the reviewed loader's conventions every deciding value matches
(0 of 1,614 checks fail, 0 of the deciding ones), and T702's calls follow: ZL3b mixed, IT2a unlike.
Under my own first reading of the stated rule the numbers differ slightly (table below), so the
match depends on parse steps that T702's report and task row leave unstated. That is a plan defect,
not a failing check.

## What was done

Python standard library only. Plan and tolerances: `plan.md`, written before any count.
Inputs before the recount: `results/t702/t702.md`, the T702 and T658/T643 task rows, F783,
STRUCTURE.md. No T702 script or log was opened until pass 1 was frozen (`pass1/SHA256SUMS`).

| Step | Output |
|---|---|
| Pass 1: my reading of the rule | `pass1/` (frozen, sha256 recorded) |
| Read reviewed loader and scripts | after pass 1 |
| Pass 2: reviewed loader conventions, own code | `pass2/` tables, eligible lists, rho |
| Draws: 20,000 shuffles for the seven raw p; 10 x 2,000 page-bootstrap draws per table | `pass2_draws/draws.json` |
| Comparison with the report | `checks.csv` (1,614 rows) |
| One-at-a-time effect of each unstated step | `ablate.csv` |

Scripts: `scripts/t1330_lib.py`, `t1330_conv2.py`, `t1330_count.py`, `t1330_draws.py`,
`t1330_check.py`, `t1330_ablate.py`. Two full runs are byte-identical (`pass1/`, `pass2/`,
`pass2_draws/draws.json`, `checks.csv`); `draws_run.log` holds timings and is not.

## Results (pass 2, ZL3b; IT2a beside)

| Value | Report | Recount |
|---|---|---|
| Eligible pairs: vertical, horizontal, junction, both V+H, both V+J | 89, 122, 63, 87, 48 | 89, 122, 63, 87, 48 |
| Pages | 196 | 196 |
| rho vertical vs horizontal | .200 (IT2a .201) | .2002 (.2009) |
| Page-bootstrap interval, horizontal | .021 to .287 (IT2a -.009 to .277) | .028 to .291 (-.009 to .276) |
| rho vertical vs junction, interval | -.023 (-.184 to .118); IT2a -.110 (-.270 to .052) | -.0228 (-.185 to .127); -.1102 (-.275 to .053) |
| Seven pairs, horizontal obs and exp | y>o 207/206.3, y>d 122/108.6, o>q 771/876.5, d>q 195/290.9, s>q 30/87.1, q>ch 827/686.1, q>sh 410/437.2 | identical (exp to 0.05) |
| Raw p, q>ch; y>d; y>o | .0001; .0632; .4878 | .00005 (floor at 20,000 draws); .0676; .4840 |
| Vertical O/E o>q, d>q, s>q | 1.39, 1.36, 1.26 | 1.39, 1.36, 1.26 |
| sh>q horizontal O/E; vertical obs vs exp | 1.95; 31 vs 31.6 | 1.95; 31 vs 31.6 |
| Pairs with horizontal O/E > 1 and p < .05 | 1 of 7 | 1 of 7 |
| Call | ZL3b mixed, IT2a unlike | same |

All 1,440 non-deciding table cells (every observed count, expected count and log O/E in the report's
three full tables, both corpora) also match: counts exactly, expected within 0.05, log O/E within 0.005.
The bootstrap bounds differ from the report by at most 1.6 standard errors of the difference (tolerance 4).

## Unstated-steps table

What each step does to ZL3b if left at my first reading (`ablate.csv`; pass 1 = all off; report values:
pages 196, q>ch V 63, y>o H 207, q>ch H 827, rho .200, junction rho -.023).

| Unstated step | My pass 1 | Reviewed code (pass 2) | Effect when taken alone from pass 1 |
|---|---|---|---|
| Pages and lines kept | every page with P-type lines (207) | only pages whose header has `$L=A` or `$L=B` (196) | pages 196; junction eligible 63; junction rho -.005 to .037 |
| `<->` drawing gap | removed, word joined | word break (`.`) | y>o H 183 to 208; rho .212 to .203 |
| Words with `?`, `@nnn;`, `'` or other non a-z | kept with `?` or `@` as class other; apostrophe dropped | whole word dropped | vertical eligible 89 to 90; rho .212 to .179 |
| Paragraph end `<$>` | closes the paragraph | ignored; only `<%>` or an `@` locus starts one | none in pass 2; rho -.002 to +.001 in pass 1 |
| Locus marker `~` | not accepted | accepted | none visible |
| Commas | word break | word break | same |
| `[a:b]`, `{xy}` | first alternative; braces removed | same | same |
| Glyph units cth ckh cph cfh ch sh; bench gallows class | as stated in the T658 row | same | same |
| Vertical null | exact; first, second, last lines fixed, middle shuffled (from T702's control b) | same (T658 `means`) | same |
| Horizontal and junction null | exact within-line, words 2 onward | same | same |
| Raw p | upper tail, (1+k)/(N+1) | same, N = 10,000 | same |
| Bootstrap | page resample, ratio of sums, percentile 2.5 and 97.5, 2,000 draws; draws with a zero expected skipped | same | same |
| Junction word set | words 2 onward | words 2 onward | same |

Only the first three rows move any deciding value, and no single one of them reproduces the report.
Together they do. The one-line fix for T702's plan: state that running text is the A and B pages only,
that `<->` breaks a word, and that words with any non a-z character are dropped, not repaired.

## Notes

- Not rerun: T702's controls (a) and (b), which are synthetic and outside the task's rebuild list.
  The 17 of 20 and 20 of 20 in F783 are therefore not checked here.
- F783's wording "four of the seven reverse inside a line" is loose. Three are below 1 (o>q .88,
  d>q .67, s>q .34). y>o is 1.003 (207 against 206.3) and y>d is 1.12 at p .068, so neither reverses.
- The p of q>ch is at the floor of my 20,000 draws (.00005); the report's .0001 is the floor of its
  10,000. Both read as p < .0001 at their draw counts.
- The solver was not used.
