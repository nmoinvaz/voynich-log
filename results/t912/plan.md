# T912 plan (issue #515)

Question: do common word types prefer an early or a late place inside the line interior, beyond what the line's own word set, its length and its edge words explain?

## Reading and base

- ZL3b-n and IT2a-n, P-lines, T865 parse (`t865_alternation.parse`), split A / B by page language.
- Lines with 7+ words only. Interior = words 3 to n-2. Place u = (j-2)/(n-5), j the word's 1-based position; u runs 0..1.
- K = types with 40+ interior tokens in the cell. A: 9 (IT2a) and 11 (ZL3b) types. B: 52 and 58.
- Page = a folio page in the parse. Words are matched as written (no merging of types).

## Statistic and effect

- Q = 12 * sum over K of n_t (mean u_t - .5)^2.
- Null 1 (plain): permute each line's interior words among that line's interior slots, 10,000 draws. E0 is exact (sum of c(m-c)/(m-1) * place variance per line).
- Null 2 (length-held): permute only among interior words of equal glyph count inside the line, 10,000 draws. E0 is computed from the layout.
- d = sqrt(max(0, Q - E0) / (12 * sum n_t)), per null. p = (1 + draws with Q* >= Q) / 10,001.
- Interval for d: page bootstrap, 10,000 resamples, 97.5th percentile of d. Each resample drops the pages' own squared terms (Q_b = 12 sum (D_b^2 - sum c_p^2 D_p^2) / N_b), so duplicated pages add no bias. Interior of the plain-null d only.

## Cell calls

- "template": p <= .0025 and d >= .03 under both nulls.
- "free": not "template" and the bootstrap upper bound of d < .03.
- Otherwise "undecided".

## Verdict

- SUPPORTED if both readings of B are "template".
- REFUTED if both readings of B are "free".
- CONTROL-FAILED if any gate or control below fails.
- Otherwise UNDECIDED.
- A is reported, not decisive. No bar changes after this plan is frozen. A failed gate ends that arm as control-failed.

## Plants (gates)

All plants rearrange real interior words inside their own lines, so each plant keeps the cell's word sets, lengths and K counts. 1,000 copies per cell, seed `Random(f'912:{label}')`, nulls drawn once per cell.

- Source plant: key = random + a * pref(type), pref = +1 / -1 alternating over K by frequency rank; words sort by key inside the line. `a` is bisected so the mean d (plain null) over 8 calibration copies equals the target: **B .06, A .10**.
- Null plant: words re-dealt uniformly inside the line.
- Weak plant: source plant at d .02.
- Length-gradient plant: key = random - b * glyph count (long words drift to line start, no type preference); target d **B .05, A .07**.

## Gates

| gate | bar (of 1,000 copies) | applies |
|---|---|---|
| source plant called template (both nulls) | >= 900 | all four cells |
| null plant called template | <= 30 | all four cells |
| weak plant called template | <= 200 | all four cells |
| length plant fires the plain null | >= 900 | all four cells (shows the length-held null is needed) |
| length plant called template (length-held null) | <= 30 | all four cells |
| null plant called free | >= 700 | B cells; A is info only |

## Controls

- 190 Bible stretches (19 languages x 2 sizes x 5 positions, T859 stretch list) wrapped into lines drawn from the ZL3b line-length counts of the cell size, same rule with generic glyph counts (letters): called template in <= 9 of 190 (5%).
- 10 within-line shuffles of each stretch: called template in <= 30 of 1,900 (the null plant at the control end).
- Determinism: `python -I -B` with `PYTHONHASHSEED=random` reproduces `gates_*.csv` and `controls_part*.csv` byte for byte.
- Beside, no verdict: Timm texts, Naibbe cipher, Dante lines under the same rule.
- Score refuses unless `plan.sha256` matches this file and every gate, control and determinism row passes.

## Beside (no verdict, after scoring)

- Types in K with mean place, z and token counts (`types.csv`).
- Rates of K types at the 2nd and 2nd-last word of a line (`beside_edges.csv`).
- First lines of pages versus later lines (K >= 15 for first lines).
- Not run: hands 1/2/3 and quire halves (the parse carries no hand or quire labels); Macer lines (no local text); A's top types one by one (the z column of `types.csv` covers it).

## Changes from the filed rule, made before any manuscript statistic

- The filed power table gave detection at d = .03 from the p-value alone. The call also needs d >= .03 as a point estimate, so detection at a true d of .03 is about 50%, not 91%. Pilots on plants only (200 copies): a plant at d .04 is called template in 73% (IT2a B), at .05 in 94-99% (B), at .08 in 84-90% (A), at .10 in 100% (A). Source plants are therefore B .06 and A .10 instead of .04 and .06.
- The plain page bootstrap doubles the null mean of Q (a re-dealt copy had an upper bound of .0445 for d). The duplicate-free form above replaced it; a re-dealt B copy is then called "free" in 75-78% of copies, so the bar for the free gate is 700.
- A's "free" call is out of reach (a re-dealt A copy gets "free" in about 4%); A can only show "template" or "undecided".
