# T1027 plan: independent recount of T861

Written before any check ran. Only the data layout of `dl/ivtff/ZL3b-n.txt` was looked at (locus
lines, clocks, types), no count, label or edge was computed. Python 3.10 standard library only.

## Inputs read before the plan

- `results/t861/README.md`, `results/t861/plan.md`, and the rule on #464 (as the issue says).
- T861 defers the ring set and label cleaning to T527 and the clock angle to T542. Those are not
  in the three documents above, so I also read the *plans* (not code) of T517, T527 and T542 and
  the bodies of #133, #143 and #158. This goes beyond the issue's list; the README says so too.
- Not read before the blind pass: any `scripts/t861*`, `t527*`, `t542*`, `t517*`, and any file in
  `results/t861/` other than README.md and plan.md (no rings.csv, edges.csv, slots.csv, margins.csv).

## Claim recounted

347 eligible circular edges, 108 matching finals, expectation 105.550 (105.6 to one decimal),
upper-tail p .3692 (9,999 draws), over 32 rings, 363 label positions, 8 unreadable, 16 edges
removed.

## Rebuild rule (from the documents above)

1. Ring: maximal run of consecutive locus lines on one page with the same locus type (the text
   after the marker character, so `@Lz` and `&Lz` are one type), a `<!HH:MM>` clock on every locus,
   at least 4 members.
2. Order: by clock angle (30 degrees per hour, 0.5 per minute), ties by numeric locus number.
   Positions are the sorted indexes. Consecutive pairs, last to first.
3. Label cleaning (T527): `[a:b]` takes `a`; `{..}` keeps its content; other `<..>` tags dropped;
   `.` `,` `<->` split words. A label with any character outside a-z after cleaning is unreadable.
4. Final glyph: last glyph of the last word; `cth ckh cph cfh ch sh` are single glyphs, else one letter.
5. Edge eligible iff both ends are readable. No bridging.
6. Per ring with m readable labels, glyph counts c, h eligible edges: E = h * sum c(c-1) / (m(m-1)).
   Pooled O and E over rings.
7. p: upper tail of the pooled match count under uniform within-ring permutation of readable labels
   into the readable positions, ties included, (1 + #null >= O) / (N + 1).

## Checks (decided now)

| ID | Check | Pass if |
|---|---|---|
| C01 | rings | exactly 32 |
| C02 | label positions | exactly 363 |
| C03 | unreadable | exactly 8 |
| C04 | edges removed | exactly 16 |
| C05 | eligible edges | exactly 347 |
| C06 | matches | exactly 108 |
| C07 | expectation | rounds to 105.6 (T861 prints 105.550; I report my value to 6 decimals) |
| C08 | p, seeded stdlib draws, N = 9,999 | within .015 of .3692 (3 SE of a 9,999-draw estimate) |
| C09 | p, exact | within .015 of .3692, if an exact tail can be computed; else the MC at 1,000,000 draws replaces it and the exact row is marked not run |
| C10 | published tables (`rings.csv`, `edges.csv`, `slots.csv`, `margins.csv`) vs mine | read only after the blind pass; each differing ring or edge is one row with file:line |
| C11 | expectation by brute force on every ring with m <= 8 (all ordered pairs and, for m <= 8, full enumeration of permutations) | equals formula |
| C12 | negative controls | dropping the closing edge, bridging unreadable labels, and sorting by locus number each change a count (the check can fail) |
| C13 | two runs | byte-identical output |

Verdict: supported if C01 to C07 pass (plus C08/C09), refuted if one of C01 to C07 fails under the
reading of the documents plus the reviewed code's conventions, with the concrete case; undecided if a
check cannot run. The p rows are reported but follow the issue: rings, edges, matches exactly and the
expectation to 1 decimal decide.

## Unstated steps to resolve (toggle each, rerun, report effect in `unstated.csv`)

1. Ring type key: with or without the marker character.
2. Clock `12:xx` versus `00:xx` (mod 360 or not).
3. Run break: page change only, or also a non-clocked locus between (the latter is the rule).
4. `[a:b]` reading: first or second; `[a:b:c]` or `[a|b]` forms.
5. Unreadable test: any non a-z, versus `?`/`@NNN;` only; handling of `'`, digits, uppercase.
6. Final glyph tokenizer: left-to-right greedy, right-to-left, or last letter only.
7. Last word: empty trailing words from `,` and `.` ignored.
8. Locus number for ties: integer after the dot, not string order.
9. Which pages count as fRos or subpage forms (`f72r1`).
10. p stream: stdlib `random`, not NumPy PCG64, so the p is a different estimate of the same tail.

Any convention taken after the blind pass is listed in the README as fitted, not as independent
confirmation. Outputs: `scripts/t1027_recount.py`, `scripts/t1027_compare.py`, `results/t1027/`.
Runs: `python3 -I -B`, one process, below normal priority set inside the script.
