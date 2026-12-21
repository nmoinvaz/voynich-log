Method fixes recommended by #31 (T388 methods audit; F409–F411). Gaps 1 and 6 go to #32 (calibration panel). This issue holds gaps 2, 3 and 5.

1. **Gap 5, within-page nulls.** `mx.pair_excess` and `t362.excess_mi` shuffle across the whole text. Under a within-page null A's core-pair link falls 45% (.142 → .080, F410). Make within-page the default and rerun T219, T225 and T367, keeping the old results.
2. **Gap 3, intervals.** Wrap each STRUCTURE item's statistic in a quire bootstrap and a leave-one-quire-out run, and report effects in bits or O/E with intervals, not z ratios (F411: the junction is 4x / 9x Pliny's in bits).
3. **Gap 2, multiplicity.** Give each task a question id, apply Benjamini–Hochberg within each family, and freeze each rule by commit hash before its run. Items at their bars: 6 (peak .053 vs .05) and the stem part of 8 (z 2.6 vs 3).
4. **Gap 6 (part), IT2a.** Run items 1, 3, 5 and 7 on IT2a, with uncertain spaces handled separately.

**Depends on:** #31.
