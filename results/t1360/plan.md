# T1360 plan: independent recount of T167 (ligature words)

Written before any count. Read so far: issue #963, the T167 section of `results/t162_169.md`
(lines 49 to 72), T167's `tasks.csv` row, finding F169, and the first lines of `ZL3b-n.txt` for its
format. Not opened: `scripts/t162_169.py`, its imports, T167's logs.

Exposure: in an earlier task (T1352) I read `t201_205.py`, `t156_161.py` and `vx.py`. None is T167's
script. The parse below is chosen from the file format and the report, not from those.

## Input

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`,
sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

## Parse steps

| # | Step | Choice |
|---|---|---|
| 1 | hand, section | `$H` and `$I` of the page header; missing gives `?` |
| 2 | loci kept | paragraph text only (locus type `P`) |
| 3 | comments and tags | `<!...>` removed; `<->` and `<~>` break words; other `<...>` removed |
| 4 | alternatives `[a:b]` | first reading |
| 5 | word breaks | `.` and `,`; empty tokens dropped |
| 6 | unreadable and rare | words with `?` or `@nnn;` are kept |
| 7 | ligature word | contains `{` after step 4 |
| 8 | position | first word of a locus line (also one-word lines), last, else mid |
| 9 | groups tested | those the report's table lists; other words leave that test and are logged |
| 10 | chi-square | Pearson, groups by (ligature, not) |
| 11 | page permutation | shuffle hand (or section) labels over the pages with tested words |
| 12 | within-page shuffle | shuffle words over the word slots of their page; line lengths fixed |
| 13 | p | (1 + draws with chi-square >= observed) / (1 + draws), 500 draws |
| 14 | seed | `random.Random` seeded from a string naming T1360 and the test |

## Deciding values and tolerances

| Rows | Values | Tolerance |
|---|---|---|
| words per group (hand 1 to 5 and ?, section B C H P S T, first last mid) | 15 | exact |
| share with a ligature per group | 15 | exact at two decimals of a percent |
| chi-square, hand, section, position | 3 | relative 1e-9 against the full values on the report's line 71, and equal at the printed integer |
| permutation p, hand and section; shuffle p, position | 3 | 4 sqrt(SE_target^2 + SE_own^2) + half of .001 |
| call per test (clustered if p < .01) | 3 | same side of .01 |

SE is sqrt(p (1 - p) / 500) from my own p, and SE_target equals it (500 draws each). Where either p is
1/501 or 1, both SE come from pbar = (hits_target + hits_own + 1) / 1002, as the issue states.

F169's numbers are all among these rows.

## Calls

The call for each test is read from my 500-draw p. If that p falls across .01 from T167's while the
value is within tolerance, a 100,000-draw p with the same null decides the call. The 100,000-draw p is
reported for all three tests in any case, and does not decide otherwise.

## Decision

supported: every deciding row passes. refuted: a deciding row fails under T167's convention, with a
concrete case. undecided: a check cannot run. The blind pass is committed as it comes out. Where the
reviewed code takes a different step, `unstated.csv` lists it with its effect and the verdict is judged
under the reviewed convention.

## Added after the first run stopped, before any count was printed

Step 1: the headers mark one page's hand as `$H=@`; no page lacks `$H`. `@` is counted as the
report's hand `?`.
