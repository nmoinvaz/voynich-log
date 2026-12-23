# T1085 · Independent recount of T752's 1.37 power gate (#688)

**Verdict: supported.** Under the reviewed code's parse conventions the recount reproduces every T752 count exactly,
E and the mean goal within .05, the null SD within .005, and both readings are testable at 20 of 20.
One disagreement with the text: the exact null SD and cut differ from the sampled ones (below). T752 stays exploratory.

| Check | FG2a recount | FG2a T752 | CD2a recount | CD2a T752 | Status |
|---|---|---|---|---|---|
| Pairs | 3190 | 3190 | 1932 | 1932 | pass |
| Paragraphs | 729 | 729 | 243 | 243 | pass |
| Pages | 194 | 194 | 131 | 131 | pass |
| E (exact) | 458.629 | 458.6 | 289.393 | 289.4 | pass |
| Null SD (10,000-draw null) | 13.1026 | 13.10 | 11.3751 | 11.38 | pass |
| Cut (10,000-draw null) | 482 | 482 | 309 | 309 | pass |
| Mean goal | 631.05 | 631.0 | 396.85 | 396.9 | pass |
| Completed | 20 | 20 | 20 | 20 | pass |
| Detected (testable at 16 of 20) | 20 | 20 | 20 | 20 | pass |
| False | 0 | 0 | 0 | 0 | pass |
| Exact E equals enumeration | 655 paragraphs, 0 mismatches | | 204 paragraphs, 0 mismatches | | pass |
| Plant keeps fixed lines and inventory | yes | | yes | | pass |

`checks.csv` has every row; no case fails, so no failing file:line is listed.

## Where the recount disagrees with the text

| Quantity | Exact null (this recount) | T752 (sampled null, 10,000 draws) |
|---|---|---|
| FG2a null SD | 13.1486 | 13.10 |
| FG2a cut (smallest t with tail < .05) | 481 (tail .0483; at 480 it is .0564) | 482 |
| CD2a null SD | 11.3968 | 11.38 |
| CD2a cut | 309 (tail .0471; at 308 it is .0564) | 309 |

T752's SD and cut come from a sampled null. The exact SD is higher by +.049 (FG2a) and +.017 (CD2a), which is
outside the .005 tolerance if the tolerance is read against the exact value. The FG2a exact cut is 481, one lower
than T752's 482. Detection is unaffected: the smallest planted totals are 585 (FG2a) and 370 (CD2a), far above both cuts. I did not
rerun the false-positive count at the exact cut. I judged the SD against the sampled null T752 describes. The t752 text calls
the SD a null SD without saying it is sampled. It should say so.

## Unstated steps

The plan left these parse steps unstated. I took each from the reviewed code (`t742_pairs.read_records`,
`t752_pairs.paragraphs`, `t643_order.shuffled`) **after** my counts were committed (bdbb9fd9), so the matching
conventions are fitted, not confirmed independently. Each row shows what the counts do if only that convention is
turned off (`unstated.csv`).

| Convention | Reviewed code | FG2a without it (pairs / paragraphs / pages / E) | CD2a without it |
|---|---|---|---|
| Page must carry `$L=A` or `$L=B` | yes | 3225 / 737 / 202 / 463.36 (fail) | unchanged |
| `@` locus marker starts a paragraph, besides `<%>` | yes | 3193 / 726 / 194 / 457.70 (fail) | 1939 / 236 / 131 / 288.57 (fail) |
| Line class from the first readable token | yes | 3168 / 729 / 194 / 457.58 (fail) | 1918 / 243 / 131 / 286.87 (fail) |
| Paragraphs of every length counted (including 1 line) | yes | 3190 / 702 / 194 (paragraphs fail, E ok) | 1932 / 242 / 131 (paragraphs fail, E ok) |
| Lines with no readable token dropped | yes | unchanged | unchanged |
| `{x}` keeps its letters | yes | unchanged | unchanged |
| `[a:b]` takes the first reading | yes | unchanged | unchanged |
| `<->` splits tokens | yes | unchanged | unchanged |
| FG units DZ, HZ, PZ, FZ | yes (toy check fails if ignored) | unchanged | unchanged |
| `<$>` ends a paragraph | yes | unchanged | unchanged |
| All of the above off (my blind first pass) | no | 3228 / 708 / 202 / 458.61 | 1939 / 235 / 131 / 285.09 |

Rows marked unchanged did not move the counts on these two files. They are still conventions the reviewed code
takes; the toy checks cover the compound and flag cases on synthetic input.

The null and plant conventions are also fitted from the reviewed code and reproduce its numbers exactly:

* Null: Random(752), 10,000 draws; only paragraphs of 5 or more lines are shuffled, positions 0, 1 and last fixed.
* Cut: smallest x with (1 + count(null >= x)) / (1 + 10,000) < .05. SD is the population SD of the draws.
* Gate: per trial one fresh draw, a goal as a sum of n Bernoulli(min(1, 1.37 E / n)) draws, then swaps in a random
  paragraph of 5 or more lines with two independent middle positions, kept if the total moves toward the goal
  without passing it, limited to 400,000 attempts.
* With this stream every trial's goal, planted total, completed and detected flags match `results/t752/gate_*.json`
  (compared after the run).

## Blind first pass (my own defaults, before reading the reviewed code)

| Reading | Pairs | Paragraphs | Pages | E | Null SD | Cut | Mean goal | Completed | Detected | False |
|---|---|---|---|---|---|---|---|---|---|---|
| FG2a | 3228 | 708 | 202 | 458.612 | 13.174 | 481 | 625.95 | 20 | 20 | 1 |
| CD2a | 1939 | 235 | 131 | 285.087 | 11.373 | 305 | 389.45 | 20 | 20 | 0 |

Under my defaults the counts missed the targets in both readings (FG2a E hit by luck at 458.61; CD2a E 285.09 missed).
The plan's description of the page filter, paragraph starts, first readable token and paragraph counting was not enough
to fix the counts. Nothing in the gate depends on those choices once they are fixed: both readings detect 20 of 20
under either set, with one false at FG2a under mine.

## How independent

* Written by me from `plan.md`, `t752.md`, #355 and the T442b tables. Exact tools (closed-form expectation with
  Fractions, brute-force enumeration, role-merged multiset DP for the exact distribution) are my own.
* Not independent: the parse conventions in the table above, the sampled-null stream and the plant rule. I read
  `t742_pairs.py`, `t752_pairs.py`, `t658_screen.py` and `t643_order.shuffled` after committing the blind pass, and
  copied their conventions. I did not read `gate_*.json` or `gate_*.log` before the run; I compared against them after.
* The exact null and exact cut are independent of the reviewed code, and they are where the two computations differ.
* The soft prior from earlier recounts on this laptop (page-name and flag conventions) was used in the plan and is
  listed in plan.md.

## Files

| File | Content |
|---|---|
| `plan.md` | Written before any check (650d935c) |
| `toy.csv` | 5 checks pass, 6 mutations fail as required (8c3befa1) |
| `blind/` | Blind first pass with my defaults (bdbb9fd9) |
| `run1/review.json` | Gate under the reviewed stream, per-trial goals and totals |
| `checks.csv`, `unstated.csv`, `exact.json` | Acceptance rows, toggle table, exact SD and cut |
| `run1/compare.log` | Output of `scripts/t1085_compare.py` |

Run: `python3 -I -B scripts/t1085_review.py DL TABLES run1/review.json`, then
`python3 -I -B scripts/t1085_compare.py DL TABLES run1 .`. A second run is byte-identical for `review.json`,
`checks.csv`, `unstated.csv`, `exact.json` and `compare.log`.
