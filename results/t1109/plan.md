# T1109 plan: independent recount of T774

Written before any count. Source for the rule: results/t774 README, plan and F865 only. No T774 or
T772 script is read, imported or run until the counts below are written to disk.

## Hypothesis

T774's counts follow from its stated rule when recomputed without its code: over 442 ZL3b
same-page paragraph breaks the seven-pair total between the previous paragraph's last opener and
the new paragraph's line 2 opener is 56 against 56.4 expected (O/E .99, interval .86 to 1.12),
IT2a O/E 1.02, gate passed (20 and 19 of 20), adjacent continuing lines on those pages 1.63.

## What would favor it over the strongest alternative

The alternative is that the published numbers depend on parse choices T774's plan does not state
(word split, markup, unreadable words, gallows set, paragraph edges). The recount favors T774 if
the counts survive the plain reading of the plan, and if a recount under the reviewed code's
conventions (read after the first counts are on disk) also matches. A gap between the two readings
shows a plan defect.

## Refutes

Any of: unit count not 442, O not 56, E not 56.4 to one decimal, O/E not equal to two decimals
(ZL across the head 0.99, IT2a across the head 1.02, controls 1.63), or a gate that fails in either
reading. Refutation needs a concrete case (page, line or count) in checks.csv.

## Rule (fixed before running)

Supported if the 442 breaks and the 56 are exact, E matches to one decimal, the O/E ratios to
two, and the gate passes in both readings. Draw-based values (null mean, null SD, p, interval,
gate detections) match if within 3 Monte Carlo standard errors of the published value under my own
seed. Exact where computable without draws. Undecided if a check cannot run.

## Pass 1: conventions chosen by me from the plan text alone

| Step | Convention |
|---|---|
| Lines | loci whose type is P (`@P0 +P0 *P0 =P0 =Pt +Pb ...`). Other loci (L, R, C) are ignored and do not break a paragraph. |
| Paragraph edges | a paragraph starts at a P line carrying `<%>`, at the P line after one carrying `<$>`, and at a page's first P line. A start without `<%>` is "no paragraph mark". |
| Page | the folio header `<fNNx>`; language from `$L=` on it (A or B). |
| Words | split on `.` and `,`; drop `<!...>` comments, `<%>`, `<$>`, `<->`, `<~>`; `[a:b]` takes a; `{xy}` keeps xy; apostrophes dropped; `@NNN;` becomes `?`. |
| Unreadable | a word whose first glyph is `?`. |
| Glyph units | cth ckh cph cfh ch sh are single units, every other letter one unit. |
| Gallows head | first glyph in p t k f cth ckh cph cfh. |
| Class of first glyph | the unit itself; the seven pairs use y o d s q ch sh. |
| Unit | consecutive paragraphs on one page, both with at least two lines, new one marked `<%>` with a gallows first word, upper and lower glyphs readable. |
| Upper | first glyph of the previous paragraph's last line. Lower: first glyph of the new paragraph's line 2. |
| Seven pairs | upper>lower in y>o y>d o>q d>q s>q q>ch q>sh. |
| Exact E | per page, every upper against every lower on that page, averaged over lowers: E = sum_i mean_j [pair(u_i, l_j)]. |
| Exact null SD | Hoeffding's variance of a permutation statistic, per page, summed over pages. |
| Control | adjacent lines inside a paragraph, neither the paragraph's first line (so lines k, k+1 with k >= 2), on pages that have a unit; lower exchanged within page. |
| p | 10,000 exchanges of lowers within page, `Random(1109)`; p = (1 + draws at or above O) / 10,001. |
| Interval | 2,000 whole-page bootstrap draws of sum O / sum E, `Random(1109)`; 2.5 and 97.5 percentiles. MC error from 40 seeds. |
| Gate | 20 copies. Each copy: draw an exchange, draw a goal G ~ Binomial(n_units, 1.37 E / n_units), push the total to G by swapping lowers within pages (greedy), call it completed if G is reached. Detected if the total is at or above the p < .05 cut of the exchange null. Passes with 16 or more of 20 completed and detected. The observed total is not used. Also: exact chance of detection per copy and of 16 or more of 20, from the binomial. |

T774's plan leaves "T762's `written` loader", "T760's lines and classify", "T767's split", "T658's class" and "T708's plant" by reference. Each is listed as unstated.

## Pass 2 (after pass 1 is on disk)

Read T774's and its loaders' code for the conventions in the table, rerun under them, and report
each convention that changes any count. Pass 2 is labeled as reading the reviewed code; it is not
independent.

## Controls

Exchange-null mean must equal the exact E within MC error. The control must give p < .05 and
O/E > 1 (T774's own void rule). A hand-built toy page set with known units checks the unit builder.

## Run

`cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w712/scripts/t1109_recount.py ~/w712/dl/ivtff ~/w712/results/t1109/pass1`
Standard library only. Reruns must be byte-identical.

Solver: not used. `git log -1 --format=%h -- solver` gives fbb0674 (checkout base).

## Amendments after pass 1 (written after pass 1 was on disk)

Pass 1 gave 436 units, O 58, E 57.48 (ZL3b). The plan text alone does not reproduce 442 and 56.
Per the task rule, pass 2 adopts the reviewed code's convention for each unstated step. Code was
read only after `pass1/` was written. Pass 2 flags: `langs=AB rare=yes ext=other tags=all pct=rank`.
`pass2_interp/` is an earlier pass 2 with linear percentiles, kept because it was run before `pct`
was added. Single-flag ablations are in `ablation.txt` (exploratory). `seed774.csv` is exploratory.
The gate's plant is my own; T708's plant was not read.
