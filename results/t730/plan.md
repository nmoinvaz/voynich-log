# T730 plan: when the line above has no stem split, what does a restart pair with?

Written and committed with the power gate (`gate_ZL3b.json`, `gate_IT2a.json`), before any observed seven-pair count. Computed before this plan: the fixture only. The gate computes the unit inventory, the exact expectation (E) of each partner and plant trials on exchanged data.

## Question

T721 and T724: after a plant stem, the restart pairs with the restart above, not with line n's opener. If the scribe glances at where the run above began, a restart under a line with no split has no such word and should pair with nothing above. If he glances at whatever word stands above him when he restarts, it should pair with the word straight above.

## Units and partners

Consecutive lines n and n+1 of one paragraph on one page (T724's rule: same page, line n+1 not a paragraph start, line n not a paragraph end). Line n has no split, line n+1 has one. The lower word is the first word after the first split of line n+1. Classes are T658's 12 first-glyph classes. The upper word is, per partner:

| Partner | Upper word |
|---|---|
| (i) above | the word of line n that covers the start of the lower word, T358's d = 0 alignment (`t348_vertical_avoid.offsets` and `cover`, as `t357_null_audit.word_pairs` with d = 0, which T708 uses; the script checks each unit against `word_pairs`) |
| (ii) open | first word of line n |

## Statistic

T721's, for each partner: the seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, upper then lower) with the lower words exchanged among the units of the same page, exact `t705_break.expected`, 10,000 exchanges, `Random(730)`, upper-tail p = (1 + number of draws at or above the observed total) / 10,001. The simulated mean must match the exact total within four standard errors. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(730)`, percentiles 2.5 and 97.5.

## Power gate (run first)

For each partner separately: 20 fresh exchanges of the real units, each pushed by T708's plant to a total of round(1.37 x exact E). Detected when p < .05 against that partner's exchange null. A partner detected in fewer than 16 of 20 is untestable. Gate run on ZL3b and IT2a. No observed total is computed in the gate.

## Verdict (ZL3b, primary)

The issue's rule, applied in this order.

| Verdict | Rule |
|---|---|
| word-above glance | (i) above expectation at p < .05 |
| opener recall | (i) is not, and (ii) is above expectation at p < .05 |
| run-start glance | neither is, and (i) is testable |
| untestable | neither is, and (i) is untestable |

The issue's "else mixed" is only the last row. It is reported as untestable, since the gate calls it that. (ii)'s gate is shown and does not change the verdict. If both partners are above expectation the first row applies, as the rule is written; the table shows both.

IT2a is scored the same way beside and does not change the ZL3b verdict.

## Beside

- Unit counts: units, pages, units where the word straight above is line n's first word, units where the restart is the second word of line n+1.
- The same-glyph table for each partner.
- T708's mid-line d = 0 pairs (`t708_glance.midline_rows`, its own strata) on the same pages, scored with the same statistic, for reference.
- O/E per pair for each partner.

## Fixture

T721's fixture; a toy set of lines checks the units (page, both partners' classes, lower class, position above, split position) against a hand-written list, including a line n with a split, a line n+1 without one, a paragraph start and a page change, and checks the above word against `word_pairs`; eight verdict cases; the 16-of-20 threshold. `--mutate=cut` (15 of 20) and `d1` (alignment shifted one word) each fail it (both checked).

## Data

`dl/ivtff` is absent on dh170, so the readings come from `~/Source/voynich-research/voynich_20261028/data/` through `T730_IVTFF`. Their sha256 equal `sources/ivtff.csv`: ZL3b-n.txt `bf5b6d4a…beccafc`, IT2a-n.txt `7f27a8b0…3f536fb5`.

## Run

`scripts/t730_run.sh gate`, commit, then `score`, then `report`. One process at nice 10.
