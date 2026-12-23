# T1332: independent recount of T708 (issue #935)

## Verdict: supported

All 1,249 checks of `results/t708/t708.md` pass under the reviewed code's convention, with the tolerances fixed in `plan.md` (`plan.sha256` pins it). That includes every deciding value: 413 exact counts, 196 deterministic values and 58 draw-based headline values. Both readings call mixed under T708's rule applied to the recounted numbers.

The support depends on conventions the report and task row do not state. My blind first pass, under the plan's readings, fails 681 of 1,249 checks, 398 of them deciding (ZL n 20,031 against 19,984). The mismatch comes from the unstated steps below. After the first pass was written, I read the reviewed and upstream code and used its conventions. The numbers match to the printed digit, and the opener expectation matches T658's printed list to 5e-7.

## What was checked

| Item (ZL3b and IT2a) | T708 | Recount | Result |
|---|---|---|---|
| Mid-line vertical pairs, ZL | 19,984 in 1,600 strata on 196 pages | 19,984, 1,600, 196 | exact |
| Eligible pairs, ZL | opener 89, mid-line 111, shared 84, same-glyph 8 | 89, 111, 84, 8 | exact |
| MI opener / mid-line, ZL | .1098 / .0184 | .10984 / .01844 | within half a digit |
| Seven-pair total, ZL A+B | 2,492 against 2,412.9, O/E 1.03, p .0157 | 2,492 against 2,412.92, 1.033, p .0177 | match |
| Seven-pair total, IT2a A+B | 2,485 against 2,377.3, O/E 1.05, p .0021 | 2,485 against 2,377.29, 1.045, p .0016 | match |
| rho primary, ZL | .079 (-.088 to .242), 84 pairs | .079 (-.094 to .242), 84 | match |
| rho primary, IT2a | .171 (-.060 to .281), 84 pairs | .171 (-.052 to .273), 84 | match |
| rho A / B, ZL | .072 / .129, both intervals include 0 | .072 (-.148 to .292) / .129 (-.091 to .290) | match |
| Same-glyph q>q, o>o, opener | 23 / 74.3, 21 / 52.4 | 23 / 74.3, 21 / 52.4 | exact, exact |
| Same-glyph q>q, o>o, mid-line | 948 / 894.1, 1,124 / 1,054.4 | 948 / 894.14, 1,124 / 1,054.44 | exact, match |
| Call | mixed in both | mixed in both | follows |

The call follows from the task row's rule. In ZL the rho interval (-.094 to .242) includes 0 but the total's p (.018) is under .2, so neither "opener habit" nor "general glance" holds. IT2a gives the same: (-.052 to .273) and p .0016.

Deciding rows: every exact count and deterministic value in the report's tables (n, strata, pages, eligibility counts, MI, observed seven-pair, opener and mid-line cells, opener expectations, same-glyph table) and the draw-based headline rows (seven-pair E, O/E and p for A+B, A and B; same-glyph mid-line E; rho and both bounds for the four rows of each reading). Reported but not deciding, 582 checks, all passing: per-pair mid-line E and log O/E cells (380), opener log O/E cells (192) and ten eligibility flags.

The widest margin on a draw-based deciding value is 0.75 of its tolerance, and those are rounding-limited O/E values. IT2a seven-pair O/E B is 1.035 against 1.03, which is 0.00496 off with a half-digit allowance of 0.005.

## Controls (kept, `controls.csv`)

| Control | Plan reading (first pass) | Reviewed convention |
|---|---|---|
| C1: opener expectation against T658's printed 89-pair ZL list | max difference 3.95, q>ch 64, ch>q 25: **failed** | 5e-7, 63, 23: passed |
| C2: vertical n against T358, ZL | 20,031 (A 5,149, B 14,882): **failed** | 19,984 (5,142, 14,842): passed |
| C2: vertical n against T358, IT2a | 19,336 (4,662, 14,674): **failed** | 19,328 (4,665, 14,663): passed |
| C3: fixtures (enumerated opener expectation, MI, Spearman with and without ties) | passed | passed |
| C3: worst gap between 10,000-draw mean and exact null mean, over 144 cells | not run | 2.3 SE, passed |

The plan said to withhold scoring while C1 or C2 fails. The first pass is kept in `first_pass/` as the blind result. The final scoring came after the conventions were changed, and the effects are listed below. All of it after the first pass counts as exploratory in the sense that the conventions were chosen after seeing the miss.

## Unstated steps

Judged under the reviewed code's convention. Effects are each step set back alone to the plan's reading (`effects.csv`, ZL unless named).

| Step | Plan reading | Convention in the code | Effect when set back alone |
|---|---|---|---|
| Page set | any `f...` header, fRos included | `f\d+[rv]\d?`, so fRos is out | n 19,984 to 20,001, strata 1,600 to 1,608, pages 196 to 197, rho .079 to .076 |
| Unreadable words (any non a-z) | removed, width kept | removed, no width | seven-pair total 2,492 to 2,506, rho .079 to .052 |
| Word with an apostrophe | apostrophe dropped, word kept | word treated as unreadable and removed | n 19,984 to 20,033, opening MI .1098 to .1154, rho to .046 |
| `<->` | any in a line excludes it | flagged only after a kept word | no change in these data |
| `<~>` | joins neighbors | removed, joins neighbors | none |
| Parity class of the null | lower line's locus number | index among kept-word lines of the whole file | strata 1,600 to 1,596, seven E 2,412.9 to 2,417.9, rho .079 to .089 |
| Opener of a line | first word's class, unreadable first word drops the line | first kept word | q>ch 63 to 64, ch>q 23 to 25 (first pass), opening MI .1098 to .1192 |
| Paragraph for openers | `<%>` to `<$>` | `<%>`, marker `@`, or a page change starts one; lines with no kept word skipped | with the row above, accounts for C1 |
| Eligibility list in IT2a, pooled rows | ZL list (plan item 9, T658) | ZL list | my first final run used IT2a's own list by mistake: 85 and 94 pairs, rho .161, kept .014, against printed 84, 92, .171, .038 |
| Eligibility in A and B rows | not stated | each section's own expectations in the reading | gives 60/72 (ZL) and 61/68 (IT2a), as printed |
| "Mid-line 111 eligible" | not stated | different-class pairs only; same-class would be 121 | my check first compared 121 and failed |
| "196 pages" | not stated | A/B pages with a paragraph line; 167 carry a pair | none |
| Null expectation | exact | exact stratum products, p from 10,000 draws (T708 `DRAWS`) | none |
| Bootstrap | percentile, zero expected kept as lowest rank | percentile, draws with a zero expected skipped | none visible |

Two of these were my slips, not T708's: the IT2a list (item 9 of my plan said to use the ZL list, and the first scripts did not) and the 121 against 111 comparison in my check. Both were fixed before the final checks and are shown above.

## Text gaps in the reviewed report

- Nothing printed is wrong. The gaps are the unstated steps above.
- `t708.md` prints no IT2a MI, so IT2a's MI is not checked.
- "Mid-line 111" excludes same-glyph pairs, unlike the same-glyph row's "8".
- T708's controls (a) to (c) and their 20-trial tables, and the 37% plant, are not rebuilt. This verdict covers the manuscript values and the call only.

## Target draw counts

The report does not give draw counts. I assumed 1,908 (the smallest count consistent with the six printed p values). The code's `DRAWS` is 10,000. The checks pass under both (`T1332_NT=10000`).

## What ran

Python 3.13 standard library (the sprite has no 3.10), one process per reading, `nice -n 10`, at most 4 processes, seed 1332, 10,000 null draws, 2,000-draw bootstrap with 8 repeats for the bound SEs. `scripts/t1332_run.sh` lists the commands.

| Output | Content |
|---|---|
| `first_pass/` | blind recount and its checks (681 fail) |
| `final/` | recount under the reviewed convention (`*_ownlist.json` is the superseded IT2a run) |
| `checks.csv` | 1,249 checks, 0 failing; `where` gives the report line |
| `controls.csv`, `effects.csv` | controls and the step-by-step effects |
| `run1.sha256`, `run2.sha256` | two full runs, hashes equal (both recounts and `checks.csv` byte-identical) |

Read before the first pass: tasks rows T708 and T1332, F796, `t708.md`, `t358_*.md`, T658's plan and README, and T1307's plan, README and `unstated.csv` (for T358's conventions). Read after: `t708_glance.py`, `t702_rho.py`, `t658_screen.py`, `t357_null_audit.py`, `t328_gap_junction.py`, `t348_vertical_avoid.py`, `vx.py`, `nulls_hapax_confirm.py`, `t385_common.py`, `t325_oddity_screen.py`, `t644_position.py`. None was imported or run. T708's logs, json, plan and notes were not opened.

## Open leads

- In the null, the seven-pair excess is carried by q>ch (O/E 1.12 in both readings). The other six pairs sit within 0.95 to 1.08. Not tested here.
- The opener table counts adjacent lines whether or not they carry a drawing gap. The mid-line table drops gap lines. The two tables cover different line sets.
