# T1293: independent recount of T743

**Verdict: refuted under the rule fixed in plan.md, on one deciding value.** F800 quire A in IT2a:
T743 has 159 of 200 binomial detections (79.5%), the recount 136 (68.0%), tolerance 19.8.

The failure comes from a tolerance that was too tight, and it is still reported as failing. The
tolerance is 3 standard errors of one 200-trial count, applied to the difference of two such counts.
An exploratory run of 20,000 trials (explore.csv, chosen after the checks) puts the rate at 73.9%.
T743's count is 1.8 standard errors above that and the recount's 1.9 below. Both put the unit under
160, so its call does not change.

Every number in F847 passes. All 104 units rebuild with T743's n and E.

## Results

| Set | Checks | Failing |
|---|---:|---:|
| Deciding | 153 | 2 (one quantity, as count and as percentage) |
| Not deciding | 883 | 20 |

| Value | T743 | Recount |
|---|---:|---:|
| Logged null units keeping 80% | 6 | 5 (4 to 6 allowed) |
| Logged null units weak | 12 | 13 (12 to 14 allowed) |
| Cross-break ZL3b | 53.5% | 57.0% |
| Quire F ZL3b | 46.5% | 55.5% |
| Quire F IT2a | 35.5% | 33.0% |
| Quire A IT2a | 79.5% | 68.0% (FAIL) |
| Label under line ZL3b | 21% | 26.0% |
| Label under line IT2a | 22.5% | 21.5% |
| Quire M, both readings | 200 of 200 | 200 and 198 of 200 |
| Testable hand-1 quires | only C | none; A and C (ZL3b), C and G (IT2a) are within tolerance of 160 |

The recount's own calls differ from T743's on one null unit: F814 line n's opener in ZL3b has 155
detections against 168. 160 is within tolerance, so the plan accepts either call. No reading has 4
testable hand-1 quires, so the drift rule could not have run.

The plan's deciding rows 2 and 3 cover the twelve hand-1 quire units, including their pairs and E.

## Failing checks that do not decide

| Kind | Rows | Note |
|---|---:|---|
| Cut off by one step | 2 | F760 2 in ZL3b and IT2a |
| Observed p across .05 | 2 | F800 1 / A ZL3b .0526 (T743 .0490); F821 IT2a label pairs .0511 (.0498) |
| Total of excess units | 1 | 63 for 65, from the two p values above |
| Binomial detections | 6 | F743 GC2a turned, F760 IT2a 5, F795 GC2a 1→2, F824 ZL3b hand 5, IT2a section H and currier B |
| Completed plants | 3 | F800 IT2a 1 / F, F822 IT2a M3, F840 ZL3b line n's opener |
| Plant-free rate | 5 | Each of these units has a cut one step from T743's |
| Hand-1 quires testable by plant-free rate, ZL3b | 1 | 1 for 2, from the cuts above |

In the exploratory run, F840 ZL3b line n's opener completes 17.2% of plants. T743 has 17 of 200
(8.5%), 3.3 standard errors low. The cause was not traced.

## What ran

All with `python3.14 -I -B` at nice 10, standard library only.

| Command | Exit |
|---|---:|
| `scripts/t1293_recount.py counts.json` (twice, second to counts_second.json) | 0, 0 |
| `scripts/t1293_check.py counts.json` (twice) | 0, 0 |
| `cmp` of the two counts files and of the two checks files | 0, 0 |
| `scripts/t1293_explore.py > explore.csv` | 0 |
| `scripts/t1293_toggles.py > toggles.txt` | 0 |

The second run's copies matched byte for byte and are not committed.

The first pass (counts_first.json, checks_first.csv, committed before any reviewed code was opened)
had 232 failing rows, 40 of them deciding. They came from parsing steps the plans do not state.

A first run under the reviewed conventions (checks_before_t662_fix.csv) had 27 failing rows. Five
were the F743 fixed gate, which this recount planted as round(1.3701 E). T743's plan says T662 added
its own number of hits. That was corrected and both runs redone.

The reviewed loaders and unit builders were read after the first pass. Their results files used as
data: results/t442/t442b_tables.json (the GC2a glyph table). No reviewed script was run or imported.

For part of the work, the short toggle counts ran while a main run was still going, so two processes
overlapped.

## Unstated steps

Each was judged under the reviewed code. unstated.csv has the source and toggles.txt the counts.

| Step | Convention | Effect |
|---|---|---|
| Unreadable words | A token not all a-z is dropped | 65 of 101 units, 11 null |
| Currier filter | Line-pair and paragraph units use pages with $L only | 38 units, 11 null |
| Page names | fRos is not read | 11 units, 3 null |
| Label under line | An unreadable paragraph line clears the line above | 1 unit, null |
| Alignment | Glyph offsets with 1 per space; no unit dropped | 1 unit |
| Paragraph end | New paragraph at a start mark or new page | none |
| Drawing gaps | `<->` splits only after a readable word; `<~>` is not a break | not toggled |
| T662 pages | All pages with a header, neighbors in header order | not toggled |
| T662 fixed plant | Adds 4 or 5 hits to each copy | F743 Fixed column |
| GC2a glyphs | The T442 pooled table | GC2a E |
| T732 mapping | Same token count in both lines, word at ZL's index | M 172, M3 120 |
| Section, quire | ZL3b headers for T701, T712, T736; own $I for T705, T707 | none seen |
| Glyph classes | A bench gallows is not ch | none on the seven pairs |
| Plant moves | Uniform over swaps that do not pass the goal | none |

## Text slips

- results/t743/t743.md:24 and notes.md:24, and F847 in findings.csv: "only quire C is testable in
  either reading" holds for hand 1 only. Hand 2's quire M is testable (already noted by T1216).
