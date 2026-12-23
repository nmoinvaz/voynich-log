# T1142 plan: independent recount of T430 (issue #745)

Written before any count. Sources read so far: issue #745, `results/t430/t430.md`, the T430, T216,
T328 and T442 rows of `tasks.csv`, findings F485, F337 and F520-F524, and T1128's issue (#731).
No T430 script or log has been read. Python 3.10.0 standard library, one process, below-normal
priority. Solver commit 73d38a1c (not built: this task runs no solver).

Inputs (sha256)

- `dl/ivtff/ZL3b-n.txt` bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- `dl/ivtff/IT2a-n.txt` 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5

## Scope

The four Voynich rows of `t430.md` (pen and Stolfi, ZL and IT2a), the two pair counts, and each
partition's verdict. The synthetic controls and the exploratory greedy merging are not recomputed.

## Stated by T430 (row of tasks.csv)

- Pen: exit {y l m} {n o s d} {r e a k t}; entry {o ch sh d a y s cth ckh cph e} {k t p f} {q l r}.
- Stolfi: end {o a y} {d l r s} {n m} {e} {k t}; start {o a y} {d l r s} {ch sh e} {k t p f}
  {cth ckh cph} {q}.
- S = excess MI of the classes / excess MI of the glyphs, excess over a within-page permutation
  null (50x). Class-led if S is above the 99.5th percentile of 1,000 random partitions with the
  same class sizes in both transcriptions, refuted if at or below the median in both, else
  undecided.

## Blind defaults for unstated steps

These follow T328's parser as I remember it from earlier recounts, so they are not fully blind.

1. Pages `f<n>r|v` (with panel digit) whose header has `$L=A` or `$L=B`; `P` loci only.
2. Comments and `<...>` tags removed; `<->` and `<~>` are gaps, and no pair crosses a gap or line.
3. `[a:b]` takes `a`; braces dropped, letters kept; `'` dropped; `.` and `,` split words.
4. Glyphs: `cth ckh cph cfh ch sh`, `@nnn;` as one, else one character.
5. A pair counts only if the left word's last glyph is one of the 12 exit glyphs and the right
   word's first glyph one of the 18 entry glyphs. Unfiltered counts are reported beside.
6. Null strata: (page, right word is the last word of its line); 50 permutations of the right glyph.
7. Plug-in MI in nats. Random partitions shuffle each side's glyphs and cut to the class sizes.
   p = share of the 1,000 with S >= observed. 99.5th percentile by linear interpolation.

A step the reviewed code settles differently is adopted after the blind counts are pushed, and
listed in the unstated-steps table with its effect.

## Tolerances

SE is the standard deviation of the value over 40 reseeded runs, each with T430's draw counts
(50 permutations, 1,000 partitions). My central value pools all 40 runs. Half a printed digit is
added for rounding.

| Value | Match if |
|---|---|
| Pair counts | exact |
| Glyph excess MI | within 3 SE + .00005 |
| S | within 3 SE + .0005 |
| p | within 3 SE + .00005 |
| Random median and 99.5th (reported, not in the verdict) | within 3 SE + .0005 |

Before any run, the binomial part alone puts 3 SE for p near .016, .013, .019 and .019 (rows in
order).

## A conflict in the issue's rule

The verdict clause says "the MI matches to 4 decimals". The glyph excess MI, the only MI that
`t430.md` prints, subtracts the mean of 50 random permutations, and the rule says a draw-based
value matches within 3 SE. I judge it by the draw clause (table above) and report the 4-decimal
comparison beside it. If the two disagree, the report says so and the coordinator decides.

## Verdict

- supported: pair counts exact, and excess MI, S and p match in all four rows.
- refuted: one of them fails under the reading above, with the case in `checks.csv` as file:line.
- undecided: a check cannot run.
