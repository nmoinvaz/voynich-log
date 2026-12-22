# T947: does an independent recount reproduce T940's slot-class null? (#550)

**Supported, under T940's code conventions for the steps its plan leaves open.** All four cells
match T940 on words, types and R exactly. Every D_slot matches within .0007 (shuffle error of
T940's 20-draw null mean is about .0013). The plan alone does not reproduce the numbers: with my
plain reading of its open steps, B gives D -.038, not -.052. Two unstated steps decide the
second decimal (glyph units, the class cut). They are plan defects, reported below, not failing checks.

Rule and plan: [plan.md](plan.md) (sha256 in plan.sha256, written before any count). Script:
`scripts/t947_recount.py`, edges: `scripts/t947_edges.py`. Written from `results/t940/plan.md` and
`README.md` only. T940's scripts, T936's and the T865 loader were read after my first count, to find
the open steps, and never imported or run.

## Controls (run first, kept)

| Control | Bar | Result |
|---|---|---|
| Hand toy: `abca abcd aabc` | R 1/3, D 0, classes a1 b2 c3 d4 (worked by hand) | pass |
| 20 iid-glyph lexicons, 4,400 types | mean D within .003 of 0 | mean -.0003 (range -.009 to +.007), pass |
| Forced-repeat lexicon | R 1.0, D > .05 | R 1.0, D +.201, pass |
| Deficit plant: repeats removed from 35% of types | D falls by more than .04 | +.008 to -.105, pass |

The first deficit plant (a banded lexicon, run 1) failed: its R was .08, leaving no room to fall
(`controls_output_run1_FAILED_deficit_plant.txt`). The plant, not the code, was degenerate. I
replaced it with the iid lexicon above before any manuscript count. Output: `controls.csv`.

## Result (T940's reading, 4,000 shuffles)

| Cell | Words | Types 4+ | R | null mean | D_slot | T940 D_slot | p_low | T940 p_low |
|---|---|---|---|---|---|---|---|---|
| IT2a-B | 22,797 | 4,470 | .3919 | .4438 | -.0518 | -.0519 | .001 | .001 |
| ZL3b-B | 23,002 | 4,402 | .3971 | .4513 | -.0542 | -.0539 | .001 | .001 |
| IT2a-A | 11,081 | 2,926 | .4440 | .4476 | -.0036 | -.0036 | .290 | .316 |
| ZL3b-A | 11,194 | 2,887 | .4368 | .4415 | -.0048 | -.0041 | .266 | .248 |

Words and types equal the plan's and README's counts in all four cells. Null mean is a Monte Carlo
mean over 4,000 shuffles (sd of the mean about .0001); the rule fixes 20 shuffles, so T940's value has
about .0013 of its own noise, and the gap to mine is inside it. The p_low floor in B (.001) is the
minimum with 1,000 shuffles and does not depend on draws. A rerun gives identical rows
(`counts_primary.csv`; checks in `checks.csv`, no failing row).

Not recomputed: the Bible natural range and the "natural-like" calls. The rule asks only for D_slot
and the bin edges.

## Bin edges

Under T940's reading, glyph classes are cut by cumulative glyph count before each glyph, so a
glyph that straddles a 20% mark falls in the lower class. Membership is unchanged when means are
summed in a different order. Sizes (class 0 to 4):

| Cell | Glyphs | Class sizes | First glyph of each class at its mean position |
|---|---|---|---|
| ZL3b-B | 25 | 8,334 / 5,270 / 4,113 / 4,388 / 4,418 | q .090, f .363, x .505, s .565, r .697 |
| IT2a-B | 22 | 8,411 / 5,353 / 4,015 / 4,480 / 4,444 | q .088, f .365, l .509, x .531, r .697 |
| ZL3b-A | 25 | 3,581 / 3,840 / 2,585 / 3,897 / 2,764 | q .089, k .356, d .505, a .531, j .668 |
| IT2a-A | 22 | 3,635 / 3,900 / 2,640 / 3,948 / 2,797 | q .090, k .359, d .498, a .537, y .714 |

The classes are not "equal glyph-occurrence counts": class 0 holds 31% in B, 4,113 to 4,418 in the
others, because `o` and `e` are large glyphs. Full lists: `edges_*.csv`, `edges_summary.csv`. The
edges match T940's code line 69 to 70 by my own implementation of that line; I did not run T940's code.

## Unstated steps

D is the manuscript D_slot (B cells; A in `sensitivity.csv`), one step changed at a time from
T940's reading, 1,000 shuffles. "Moves 2 decimals" means the rounded value leaves -.05.

| Step | T940's convention (file:line) | Alternative | IT2a-B / ZL3b-B D | Moves 2 decimals |
|---|---|---|---|---|
| Glyph units | `ch`, `sh` only; `cth ckh cph cfh` are three glyphs (`t859_surprisal.py:28`, `t940_slot.py:48`) | `cth ckh cph cfh` single | -.041 / -.043 | **yes** |
| Class cut | cumulative count before the glyph (`t940_slot.py:70`) | by midpoint | -.048 / -.049 | no (3 decimals differ by .003 to .006) |
| Class cut | same | by count after | -.048 / -.049 | no (A: +.016 / +.011, A only) |
| Word filter | keep `[a-z]+` words only (`t865_alternation.py:40`) | keep words with `?`, apostrophes, `@NNN;` as glyphs | -.051 / -.052 | no |
| Word filter | same | drop only words with `?` | -.0515 / -.0518 | no |
| Commas | space (`t865_alternation.py:39`) | join | -.0515 / -.049 (ZL words 21,372) | no |
| Drawing gaps `<-> <~>` | space (`:38`) | join | -.051 / -.0535 | no (A flips sign: +.009 / +.010) |
| ZL `[a:b]` | first reading (`:39`) | second | -.0515 / -.0544 | no |
| `{..}` | keep letters (`:39`) | drop | -.0515 / -.052 | no |
| fRos | excluded: its page name fails `f\d+[rv]\d?` (`:34`, `:36`) | included (37 more B words) | -.0515 / -.0541 | no |
| Circle and ring text | excluded: only `P` loci (`:37`) | included | -.050 / -.0525 | no |
| Other inline tags (`<@H=2>`) | all `<...>` removed (`:39`) | only `<!...>` removed | not isolated; costs 2 words in IT2a-B | no |
| Pages with no `$L` | excluded (`:37`) | n/a | n/a | n/a |
| Tie order of glyph means | mean, then glyph id by first appearance (`t940_slot.py:69`) | summation order changed | none; same membership in 4 of 4 | no |
| Null seed and draw order | `Random('940:{label}')`, draw order in code (`t940_slot.py:31,85,278`) | not reproducible from plan | 20-draw null mean has noise about .0013 | no |

My plain reading (full units, midpoint cut, apostrophes dropped, no word filter, fRos in) gives
words 22,823 and 23,188, types 4,440 and 4,458, D -.038 and -.038 in B (`sensitivity.csv`,
variant `my_plain`). It would read as a refutation at 2 decimals, but the miss comes from the
glyph-unit and filter steps the plan does not fix. Per the task's rule I judge under the code's
convention.

## Findings for the record

1. The plan says "Glyphs as in T859" and the task note lists `cth ckh cph cfh` as units. T859's tokenizer
   splits only `ch` and `sh`. T940's `CORE` and `MANTLE` sets name `ckh cth cph cfh` (`t940_slot.py:21`),
   but they are reachable only in the unused "stolfi" mode. Treating the gallows digraphs as units gives
   D -.041 and -.043, not -.052 and -.054. T940's own text should state which tokenizer it used.
2. The plan says classes of "equal glyph-occurrence counts". The code's cut gives sizes from 31% down
   to 16%. The two cut readings that come nearer to equal (midpoint, after) still give -.05 at two
   decimals in B, so the call survives; the third decimal does not.
3. No decoding was attempted.

## Verdict

**Supported.** Every D_slot reproduces within shuffle error at two decimals under T940's conventions
and the bin edges match its code. One plan defect (glyph units) is large enough
to flip the second decimal and should go on T940's record.

## Files

`plan.md`, `plan.sha256`, `controls.csv`, `controls_output.txt`,
`controls_output_run1_FAILED_deficit_plant.txt`, `counts_primary.csv`, `sensitivity.csv`, `checks.csv`,
`edges_*.csv`, `edges_summary.csv`, `run.sh`; scripts `t947_recount.py`, `t947_edges.py`.
