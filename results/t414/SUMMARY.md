# T414 summary: method fixes of #36

Log base a0a4184, archive 816e49d8. Rule fixed before any run at 0f969de (`RULE.md`). Tables: `part1_it2a.md`, `part2_within_page.md`, `part3_intervals.md`, `part4_bh.md`; T219 seed check `t219_seeds.md`; raw JSON in `raw/`, `boot/`, `bh.json`; run logs `*.log`, `*.err`.

Every old row reproduces exactly on ZL (T219, T225, T367, T326 combined z 1.02, T335 direction z, junction .099/.209 bits, echo peak .053, `m` excess .142, `m` stem z 2.58). Verdict: **stands** if the item's original rule passes under the fix in ZL and IT2a; **weakened** if in one; **fails** if in neither; **not applicable** with the reason. ZL-join (uncertain spaces joined) is a robustness row only.

## Deviations from RULE.md

1. **Bootstrap for word-level statistics (decided after the first run).** A quire drawn twice repeats its exact word pairs, which shuffle nulls never repeat, so plug-in word MI inflates several-fold (T225 a0b0 .079 → percentile .32–1.29; run kept as `boot/boot_item1_ZL_A.json`). Items 1, 3, 5 and 7 are judged by the delete-one-quire jackknife from the leave-one-quire-out (LOQO) runs. The T225 "95% of draws" bar becomes "every LOQO run" (17 of 18 is under 95%). T219 draws its own random 4,000-pair subsamples, which the jackknife amplifies (g − 1)-fold, so its jackknife interval is too wide; its LOQO drop is checked across five seeds instead (`t219_seeds.md`).
2. **Draws.** Machine load ~100 cut glyph-level draws to 200 for items 2, 4, 8 and 10; item 6 keeps 1,000 in both transcriptions.
3. **T326's T310-scribe rows** (context only, not in its rule) were not rerun.
4. **BH family for item 8** uses fresh p from T375's recomputed glyph table; one-sided (rise) as declared, two-sided shown as a check. Some rare glyphs (`b`, `c`, `ckh`) get large z from tiny null spread; they stay in the family as T375 produced them.

## Verdicts

PENDING_TABLE

## Not run

PENDING_NOTRUN
