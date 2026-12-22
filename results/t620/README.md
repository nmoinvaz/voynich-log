# T620 · A peak inside quire M

Both transcriptions put the strongest split between f75v and f76r. The illustration label changes from
B to T and returns to B on f76v. Quire M continues. The section change is a one-page interruption,
so the peak gives no evidence for a lasting change of subject.

Neither order test meets the fixed cutoff. The two transcriptions describe the same leaves.
Even perfect coincidence cannot meet the location cutoff here. Four of fifteen eligible positions
cross a quire or illustration boundary. The rule therefore leaves the link **undecided**.

The early and late page halves reproduce T383b2. That fixed comparison permuted individual pages.
Here both sides of a leaf stay together, and every permutation searches all eligible cuts.
The order p values refer to this search, without implying a unique or abrupt change.

[Fixed plan](plan.md) · [Controls and all cuts](t620.md)

## Reproduce

Run from the voynich-log worktree with the standard checkout locations.

```sh
nice -n 10 python3 -I -B scripts/t620_drift.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

Append `--mutate=no-plant` to omit the planted shift. This stopped at the first source with no
detections before the manuscript scan. The positive control tests a strong injected shift.
It does not measure sensitivity to a smaller effect.
