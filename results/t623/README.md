# T623 · Matching both ends weakens the pharmacy label contrast

**Undecided.** Pharmacy labels still favor herbal B over recipes relative to matched
nonmembers. Only ZL meets the fixed significance cutoff. The transcriptions cover the
same pages. They show how sensitive the result is to the reading.

| Reading | Matched / eligible | Bands alone | Bands and ends | Change | Lower-tail p |
|---|---:|---:|---:|---:|---:|
| ZL | 64/89 | −17.68 | −13.38 | +4.30 | .0082 |
| IT2a | 67/92 | −15.23 | −7.84 | +7.40 | .0504 |

Values are percentage points. Both columns use the same pharmacy labels. Restricting
to labels with matches already strengthens the negative contrast in both readings,
so comparing the original full sample directly with the adjusted sample hides some
of the attenuation. Matching cannot isolate content from other spelling habits.

The [T385bx table](../t385/bx_otherlabels.md) has smaller contrasts for some groups
than #35 suggests. In the [complete matched tables](t623.md), bath labels retain a
negative contrast in both readings. This is exploratory. Label sets can share types,
other groups were inspected, and text-page coverage is especially poor. The evidence
does not establish what any label names.

## Method and checks

See the [fixed plan](plan.md). The reference group excludes members of the current
label group. A control type may belong to another group. The full-band comparison
averages all matched peers. T385bx used the median over randomly sampled sets.
Each randomization preserves type counts per matched group. Its p conditions on
the observed readings and recipe samples. It does not include uncertainty over
transcriptions or paragraph sampling.

The synthetic spelling contrast disappeared on matching, the known within-group
difference was recovered, and the unmatched label dropped out. Omitting the planted
difference halted the run. A fresh process reproduced all rows.

From the voynich-log worktree with standard checkout locations, run

```sh
nice -n 10 python3 -I -B scripts/t623_labels.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t623/t623.md -
```

Use `--mutate=no-plant` on the Python command alone to reproduce the control failure.
