# T1537 · Independent recount of T681 (#1140)

Frozen before any count. Python 3.10 standard library, one process, below-normal priority.

## Sources

Read before the count: `results/t681/` (README, plan, tables), the READMEs of T680, T667 and T637,
the four task rows and F766. No t681, t680, t667 or t637 script or import has been opened.
The v101-to-EVA table is the data file `results/t442/t442b_tables.json`, key `GC`.

Not blind: a search of my memory folder, run to find same-reader notes, printed lines from earlier
recounts (T1304, T1197, T1036, T1340). They state reader conventions, among them the T663 line
filter. No further note was opened.

## Order

1. Commit and push this plan.
2. Count with `scripts/t1537_recount.py` under the guesses below; commit and push the output.
3. Read the reviewed code. Adopt its convention for each unstated step, list it, and recount.
4. Compare with `scripts/t1537_compare.py` into `checks.csv`.

## Guesses for the first count

- Pages `f<n>r/v`; loci of type `P*`; `[a:b]` first; `{..}` letters kept; `.`, `,`, `<->`, `<~>` split.
- Continuing line: no `<$>`. Words `[a-z]+`; four or more retained words.
- Split: a line ends split when its last word plus the next line's first word is a word found
  inside lines (positions 2 to n-1) of the same Currier language. That first word is then dropped.
- Glyphs `cth|ckh|cph|cfh|ch|sh|[a-z]`, parsed per word. GC: table applied per character or `@nnn;`.
- Exchanges visit sections A then B, lines in file order, classes o, closer, other.

## Tolerances

- Line, gap, disagreement and variable counts: equal.
- OR: equal to the last digit T681 printed (tables.md, 4 decimals; README and row, 2).
- Exact p (.0479683, and .048): equal to the last printed digit.
- Draw-based p or detection count: within 4*sqrt(SE_t^2 + SE_o^2) plus half its last printed digit,
  with n = the draws T681's code ran. At 0, 1 or the floor 1/(n+1), both SEs use the pooled value
  (hits_t + hits_o + 1)/(n_t + n_o + 2). A gate decided by one draw is judged the same way.
- Order dependence: hash seeds 0 to 4 on the final script.

## Deciding rows

1. Inventory: T667 lines, paired, readable and same-glyph lines, for A and B against GC2a.
2. ZL against GC2a: lines, variable lines, target and other disagreements, other gaps.
3. Its OR, sampled p and exact p.
4. ORs for A, B and the earlier gap.
5. Self comparison: zero disagreements.
6. Controls: at least 18/20 planted calls; at most 1/20 unplanted p < .01.
7. The call: crowding if OR >= 1.5 and p < .01; none if OR < 1.2 or p > .05; else undecided.

Reported but not deciding: plain-only, GC as base, ZL against IT2a, class cells, trial rows.

supported if every deciding row matches and the controls and call follow; refuted if one fails;
undecided if a check cannot run. A logged-era loader is used only if the committed one cannot
reproduce the values, and both are then reported.
