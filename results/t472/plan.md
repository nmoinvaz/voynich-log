# T472 plan: glyph-group tables used in turn

Written before any scoring.

## Process under test (a scribe's physical process)

The scribe keeps n tables of word halves. They are the same strip of spellings, started at n different places
(a strip of 23 spellings read from a different mark each time, or n slips cut from one sheet). Each time he writes a
half-word unit he takes the next table in turn. When the pen starts a new line (or paragraph, or page) he goes back
to table 0. A unit's table is therefore its position mod n counted from the restart.

## Statistic

- Units: T423's blind word halves (mdl segmenter, role-labeled whole word W, prefix P, suffix S), one list per word,
  seed string `423-seg-{A|B}` as in T423, on ZL3b layouts A and B (T325 `build`: paragraphs of lines).
- Position: units since the restart, counted per line, per paragraph, per page. Class = position mod n, n = 2..26.
- IC(n) = pooled same-unit pairs inside classes / all pairs inside classes (all pages pooled, since the tables are global).
- Null (the stated one): units shuffled inside each paragraph, 1000 shuffles, one shuffle swaps units only among
  slots of the same role (so the P/S/W layout of each paragraph is kept). The same shuffles without the role
  restriction are reported as a check.
- Literal rule: z_L(n) = (IC(n) - null mean) / null sd.

## Strongest alternative and the guard

Alternative: no tables. The text has local repetition, a line-start and line-end register, junction effects and page
vocabulary. Any of these lifts IC(n) over a within-paragraph shuffle at every n, smoothly. The literal z_L can pass for
that reason alone (z_L would be large at most n, in A and in B, at line restart especially).

Cycling through n tables predicts a spike: IC(n) above the IC at nearby n, and at multiples of n. So the guard is

    D(n) = IC(n) - mean of IC(m) for m in {n-3 .. n+3}, m != n, 1 <= m <= 29
    z_G(n) = (D(n) - null mean of D) / null sd of D

with the same shuffles. IC(1) is the pooled IC. A smooth layout effect gives z_L large and z_G near 0.

## Controls, run first, output kept even if failed

1. Positive: Naibbe plaintext in Naibbe's own word shapes (W or P+S, from the T420 parse of its ciphertext), each unit
   re-spelled from the alpha strip of its role, rotated: table k = strip rotated by floor(k*23/n) + a random phase,
   tables in random order, table = position mod n from the restart. Poured into the real line and paragraph shape of
   layout A and of layout B (a random window of the Naibbe stream). Planted n in 2, 3, 6, 13; restart at line,
   paragraph, page; 8 replicates per cell (new window, phase, table order). Units: blind (T423 mdl segmenter run on the
   re-spelled words, as on the Voynich) and oracle (true units, for reference).
   Detected = z at the planted n above 4, at the matching restart. Reported for z_L and z_G.
   Pass for a restart level: >= 90% detected (blind units) at all four n in both layouts, for z_L. A level that
   fails is untestable and does not enter the verdict. If every level fails: control-failed, the Voynich is not scored.
2. Negative: the original Naibbe ciphertext (tables picked by chance) and a re-spelling with one table (n = 1), poured
   into the same layouts, 12 replicates each. False alarm = any z above 4 at any n 2..26 at a level.
   Expected: below 5% per level for z_L and z_G. If higher, the null is not calibrated and the Voynich is not scored.
3. Limits stated now: n above 23 cannot be planted (the strip has 23 spellings), so the control covers n <= 13 only.
   The control uses Naibbe's segmentation accuracy; the Voynich's is unknown.

## Voynich scoring (only if the controls pass)

A and B, three restart levels, n 2..26, z_L and z_G. Segmenter seed 0 = T423's. Seeds 1 and 2 are a robustness check.

## Decision rule

- Favored: some restart level and n with z_L > 4 and z_G > 4 in both A and B (seed 0), at a testable level.
- Refuted: controls pass, and no level and n has z_G > 4 in both A and B. A z_L > 4 without a spike is reported as a
  layout trend, not support.
- Undecided: z_G > 4 in one language only, or only at untestable levels, or not stable over segmenter seeds 1 and 2.
- Control-failed and untestable as defined above.

## What would favor over the alternative, and what refutes

- Favors: a spike at one n (and its multiples) in both languages, absent at the neighbors, at the same restart level.
  A smooth layout effect cannot make that.
- Refutes (for rotated tables of the tested kind, n <= 26, these units): no spike at any n although the control
  shows the guard detects planted spikes.
- The evidence can give both outcomes only if the guard keeps power; that is measured in control 1, not assumed.

## Anything beyond this is exploratory

Word-level positions, other neighbors for the guard, other offset schemes, and any n above 26.

## Amendment 1 (before any Voynich scoring)

Control design v1 failed to give the segmenter units to find (results/t472/control_v1_failed.md). v2 changes the strip only:
the strip of each role is the six Naibbe tables (alpha, beta1-3, gamma1-2) one after the other, 138 spellings. Table k is the
23 spellings starting at floor(k*138/n) + a random phase, so letter j is spelled strip[(start_k + j) mod 138] and one spelling
can stand for different letters in different tables. For n = 6 and phase 0 the tables are Naibbe's own, used in turn.
Everything else (layouts, replicates, thresholds, null, rule) is unchanged. n = 1 and 2 and 3 still have few spellings per
letter, so the blind segmenter may fail for small n; that is reported as a control result, not repaired.

## Amendment 2 (before any Voynich scoring)

The control run (results/t472/control.jsonl) showed that z_L alone is not specific: with blind units it passes at the
planted n at line restart for every n while z_G fails (blind detection with z_G: 0% for n 2, 3; 0-62% for n 6; 100% for
n 13 in A only). The decision rule needs z_G, so a restart level is testable only if z_G also passes its control. The
original gate (z_L alone) is replaced by this one. Both readings give no verdict beyond undecided for the Voynich.
