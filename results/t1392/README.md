# T1392: independent recount of T160 and T161

Verdict: **supported, with one literal-tolerance miss** (T161 Apicius p, explained below).
Every count, share, commonest word, null mean and call reproduces. Nothing in the recount changes
F162 or F163.

Run: `cd ~/w995 && nice -n 10 python3 -I -B scripts/t1392_recount.py full dl/ivtff/ZL3b-n.txt dl/apicius results/t1392`
(two runs byte-identical; `counts` mode writes counts.csv). Standard library only, one process, about 1 min.
Order: plan.md written first; counts.csv and counts_exploratory.csv written before scripts/t156_161.py
was read; the reviewed code was read afterward for the unstated steps only.

## Deciding rows (conventions of the reviewed code; checks.csv "[reviewed]")

| Row | Printed | Own | Result |
|---|---|---|---|
| Paragraphs, Apicius / Voynich | 170 / 285 | 170 / 285 | exact |
| T160 first word shared: Apicius, Voynich, dropped | 53.5%, 24.2%, 34.0% | 91/170, 69/285, 97/285 (same) | exact |
| T161 last word shared: Apicius, Voynich | 58.2%, 33.3% | 99/170, 95/285 (same) | exact |
| Commonest first and last words, both texts | as printed | identical words and counts | exact |
| Null means (exact, closed form) | .407 .406 .406 .407 .406 | .4071 .4061 .4061 .4071 .4061 | all inside 4 SE |
| T160 p: Apicius / Voynich / dropped | .005 / 1.000 / .970 | .0014 / 1.000 / .978 | match |
| T161 p: Apicius / Voynich | .005 / .975 | .00005 / .986 | Apicius misses, see below |
| Calls (formula iff p < .01) | Apicius pass; Voynich none, three rows | same | match |

Null draws: 20,000 per row, seed 1392+row. Exact null means come from the closed form in plan.md.

## The one miss
T161 Apicius p. Target 0.005 is the floor (1+0)/(200+1). Mine is 0 hits of 20,000, p 0.00005. The
plan's pooled bound is 0.0025 and the gap is 0.00495, so the literal rule fails it (results/t156_161.md:59).
The cause is the two floors, 1/201 against 1/20001, not the null. Compared as hit rates, 0/200 against
0/20000, it passes (post-hoc row in checks.csv, not deciding). The T160 Apicius p (own .0014) passes the
literal rule by a wider bound. Read strictly, the rule gives "refuted" on this one row; I judge the plan's
tolerance at fault, since the call (Apicius passes) is unchanged.

## Unstated steps (plan defects, not failing checks)

| Step | Reviewed convention | Effect |
|---|---|---|
| Null positions | draw from words 2 to n-1, never the first or last word; the report says "a random word position" | Drawing from all positions gives null means .386 (Voynich), .395 (Apicius) against .406 and .407 printed; calls unchanged |
| Null for the "tall glyph dropped" row | the draws are not stripped, so 34.0% is compared with the unstripped null, the same .406 as the plain row | Stripping the draws too gives null .421 and p .994 against .970 printed; call unchanged |
| "Tall glyph" | the first glyph of the word, if t, k, p or f | Deleting every p and f gives 84 shared (29.5%), not 97. Found by trial after the plan (exploratory), then confirmed in the code |
| Paragraph (Voynich) | `<%>` to `<$>` over B-section ($I=S, $L=B) loci; 285 | matches |
| Loader | `{...}` deleted, comma breaks a word, words containing `?` dropped | With `?` words kept, last-word shares fall to 93 (32.6%). With `{...}` kept (committed loader) dropped-row share is 95/285 (33.3%) and the rest hold (counts_exploratory.csv); nulls not rerun under it |
| Minimum length | paragraphs of 3 or more words (Voynich, none lost); Apicius 6 or more | needed for 170 |
| Apicius paragraph | text from each `<p` to the next `<p` or `</body`, tags removed; blocks opening `I.`/`1.` skipped; lowercase a-z words | My own reading (one `<P>` block, headings and caps skipped) gave 215, not 170 |
| Apicius page furniture | the five page heads ("de re coquinaria ... gavii apicii") and five footer menus ("apicius the miscellany ... classics page") count as paragraphs | 10 of 170. They supply "apicii 5" among the printed last words. Without them Apicius first-word p is about .007 (5000 draws, exploratory), last .0002; control still passes, with less margin on the first word |
| Word pairs | not computed by T160 or T161 | pairs_extra.csv, descriptive: 2 of 285 Voynich first pairs and 0 of 285 last pairs are shared; Apicius 35 of 170 and 74 of 170 ("et inferes" 44) |
| Draw count | 200 draws, seed 8 | the T160 plain and dropped rows use the same draws, so their null means are equal by construction |

## Files
plan.md, counts.csv, counts_exploratory.csv, checks.csv (FAIL rows carry file:line), own_values.csv,
pairs_extra.csv; script scripts/t1392_recount.py. The `[plan]` rows in checks.csv are the plan's own null reading
(all positions, draws stripped) and fail on null means by design; they are listed for the unstated-steps table.
