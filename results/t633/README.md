# T633 · Few one-edit neighbors among the selected one-offs

The [fixed rule](plan.md) gives **refuted**, but the test has little power for these spellings.
Neither transcription has a same-page pair one glyph apart among the top one-offs. All the
one-edit pairs in the same illustration section lie on separate pages. The [counts](t633.md)
include both the target words and the comparison group.

IT2a has only one possible pair in the whole comparison. Even if it landed on the same page,
the fixed draws put it together 100 times in 2,000 tries. Its best attainable upper p would be
101/2,001, about .0505. The joint criterion of p below .01 is therefore unreachable here.
The positive controls establish detection for ten strong pairs in a synthetic ranking.
They cannot show that one or a few pairs would be detectable in the manuscript.

The placement null also removes the page clustering seen in T622. A high count could result
from having more pairs on a page, even without enrichment for one-edit spellings among them.
The transcriptions cover the same pages. These results leave the roles of the words open.

## Reproduce

From the voynich-log worktree with standard checkout paths, run

```sh
nice -n 10 python3 -I -B scripts/t633_variants.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

T622 returns summary counts. A temporary Python trace reads its ranking and exposure lists at
function return. The adapter matches the ranking to spellings by eligible-token order. It checks
section, page, uniqueness of each rank record, and the published T622 totals and p values.
The code depends on the local variable names in T622.

A rerun produced an identical table. A separate ranking pass using the same T622 token scores,
seeded tie draws and T383's edit distance reproduced every one-edit count. Append
`--mutate=disperse` to separate the positive pairs. This gave zero detections and stopped the
script before manuscript scoring.
