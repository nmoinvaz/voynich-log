# T958 · Does an independent recount reproduce T943's e and i runs?

**Supported.** A recount from T943's plan, its README and the #546 rule
reproduces every published count, both upper p values, both critical X,
both frozen hashes and all 800 synthetic gate draws. 69 checks, 0 fail.
[checks.csv](checks.csv) lists each one.

| Reading | Quantity | T943 | Recount |
|---|---|---:|---:|
| ZL3b | eligible lines | 1,462 | 1,462 |
| ZL3b | groups / variable | 794 / 88 | 794 / 88 |
| ZL3b | both long X | 311 | 311 |
| ZL3b | expected | 306.03 | 306.03 |
| ZL3b | upper p | .1798 | .1798 |
| ZL3b | critical X | 315 | 315 |
| IT2a | eligible lines | 1,481 | 1,481 |
| IT2a | groups / variable | 823 / 93 | 823 / 93 |
| IT2a | both long X | 317 | 317 |
| IT2a | expected | 315.06 | 315.06 |
| IT2a | upper p | .3838 | .3838 |
| IT2a | critical X | 324 | 324 |

Also identical: the variable-group split (424 lines, X 100, expected
95.03, fixed 211 for ZL; 460, 117, 115.06, 200 for IT), the exact size
(.04122, .04178) and power at 2^X (.94824, .94951), every row of
margins.csv and groups.csv, the exact upper tails in tails.csv as
fractions, and gate calls 7/188 and 8/187. T943's refusal to call
either reading follows.

## What was done

1. [plan.md](plan.md) was written before any count.
2. Controls ran first ([controls.txt](controls.txt)): 20 pair fixtures
   (both orders, ties, line edges, gaps, repeated runs, unreadables,
   alternatives, braces), a brute-force pair selector against a second
   selector on every real line (0 disagreements), the convolution
   against full enumeration on 40 small random strata sets, and a seeded
   exchange on the real data (4000 draws per reading; mean X 305.97 and
   314.97, upper p .1800 and .3827 against exact .1798 and .3838).
3. Stage A recounted from the plan's words and my own defaults, before
   reading any T943, T806, T854, T862 or T867 code. It already matched
   every count above.
4. Stage B read that code, adopted its convention for each unstated step
   and compared with T943's published tables. Stage B decides the verdict.
   Both stages give the same numbers.
5. The comparison script was checked to fail: against a P0-only recount
   and shifted draws it reports 1,940 failures, each with file:line
   ([negative_control.txt](negative_control.txt)).

One control failed on the first attempt
([controls_first_attempt.txt](controls_first_attempt.txt)). The cause was
my own fixture, a "tie" case whose farthest pair was not a tie. Both
selectors agreed with each other. The fixture was corrected and the
whole run repeated. No Voynich count was scored in between.

Two runs of both scripts are byte-identical. No step uses Monte Carlo
draws except the seeded cross-check in the controls. The p values, the
expected counts and the gate probabilities are exact.

## Unstated steps

Where T943's plan is silent, this recount took the reviewed code's
convention. "Effect" is the change when the other choice is used.

| Step | Plan | Reviewed convention | Effect of the other choice |
|---|---|---|---|
| Which loci are P lines | "P lines" | locus type is P plus at most one more character: P0, Pb, P1, Pc, Pr, Pt | P0 only: ZL 1,432 lines, X 298, E 293.69, p .2167; IT 1,450, 303, 301.56, .4232. Counts fail, verdict unchanged |
| `@NNN;` extended characters (ZL only) | "keeps unreadables in the slot count" | one unreadable unit, ineligible, slot kept | Dropped instead: ZL 1,464 lines, X 312, E 307.03, p .1798; 5 lines change pair. IT unchanged |
| `[a:b]` | "first alternative" | first alternative; an empty first alternative leaves nothing and the word stays as an unreadable slot | None in these files |
| Word with nothing left after dropping braces and apostrophes | not stated | stays as an unreadable slot | None in these files |
| Other `<...>` tags, `<!...>` comments | not stated | removed | Not varied |
| `<~>` | "both drawing gaps" | same as `<->` | Not varied |
| Slot numbering across a gap | "slot distance", "whole line" | one count along the line; a gap is not a slot | None, since pairs stay inside a segment |
| Glyph units cth ckh cph cfh ch sh | not stated | multi-letter units, other letters single | None. No unit contains e or i, so runs and eligibility are the same |
| Apostrophes, braces | stated | dropped | |
| Commas | stated | separate tokens | |
| fRos | "including fRos" | page taken from its own header; it has B in its header | None. fRos has no P lines |
| Pair per line or per segment | plan: one per line, README: "in the same uninterrupted segment"; task text: "per segment" | one pair per line, the farthest over all segments | The per-segment reading has no defined X and was not computed |
| I frame | "replaces the i run with a single marker" | tuple of glyph units with marker `E*`, the same marker T854 uses for e | Stratification is identical for any marker (794 and 823 groups either way). Only the frozen hash needs this form |
| Hash row layout | "UTF-8 repr of sorted ((page, I frame), long E, short E, long I) rows" | `repr` of a list of tuples with the frame as a unit tuple | 27 string markers in 3 layouts all failed to match. Matches with the unit tuple |
| Weight scale for gate draws | "cumulative integer weights in increasing X order" | counts of every exchange, fixed groups included, indexed from X = 0, `randrange(total)` | A reduced scale (variable groups only) gave 7/191 and 7/188 against 7/188 and 8/187. That earlier run was not kept |
| Critical X | not defined in the plan | smallest X with upper tail ≤ .05 | |

None of these changes the verdict. The first three rows are the only
ones that move a count, and only the P-line row moves both readings.

## Plan defects

- The P-line definition, the treatment of `@NNN;` and the frame
  representation are needed to hit the published counts and hash, and the
  plan states none of them.
- "Per segment" in the task text and "one pair per line" in the plan
  describe different statistics.
- The plan gives the draw procedure but not the integer scale of the
  weights, which changes every synthetic draw.

## Limits

- T943 publishes no pair positions. Pairs are compared through its
  group margins, both-long counts per group and the 800 draws. Two
  different pair rules could in principle give the same margins, though
  not the same margins, X and draws together.
- Same data, same parse family. This recount did not test whether the
  parse itself is right (for example whether `@NNN;` characters should
  be unreadable), only that the stated rule gives the published numbers.
- Page and I-frame strata are T943's design. This review does not
  assess it.

## Files

| File | Content |
|---|---|
| [plan.md](plan.md) | rule, method, decision, amendments |
| [checks.csv](checks.csv) | 69 comparisons, with file:line for any failure |
| [counts.csv](counts.csv) | recount under own defaults, reviewed conventions and each flip |
| [convention_effects.csv](convention_effects.csv) | lines whose pair or token count changes per flip |
| [controls.txt](controls.txt), [controls_first_attempt.txt](controls_first_attempt.txt) | controls and the corrected first attempt |
| [negative_control.txt](negative_control.txt) | the comparison failing on purpose |
| pairs_ZL.csv, pairs_IT.csv | one row per eligible line: file line, slots, words, flags, frame |
| margins_ZL.csv, margins_IT.csv | the frozen margin rows, with both-long counts |
| tail_ZL.csv, tail_IT.csv | exact upper tails as fractions |
| hash_ZL.txt, hash_IT.txt | recomputed margin hashes |
| gate_replay.csv | replay of the 800 synthetic draws |

## Replay

```sh
cd ~/w561
nice -n 10 python3 -I -B scripts/t958_recount.py dl/ivtff results/t958
nice -n 10 python3 -I -B scripts/t958_compare.py results/t958 results/t943 results/t958/checks.csv dl/ivtff
nice -n 10 python3 -I -B scripts/t958_compare.py results/t958 results/t943 /tmp/neg.csv dl/ivtff negative
```
