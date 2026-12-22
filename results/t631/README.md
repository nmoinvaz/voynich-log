# T631 · The control missed the planted line-start form

**Control failed.** Both readings reproduced [T375's corrected end-side m result](end.md).
Neither recovered the known ch-to-y replacement at later-line starts. The [fixed rule](plan.md)
stops at the failed pairing. No unshuffled manuscript starts were scored. This result leaves
the question open.

## What failed

The [positive controls](t631.md) and a run with the change removed gave the following shares
of y-tokens whose remainder occurs in-line after ch. Each reference uses the opening sample's
remainder-length distribution. The exact upper tail tests total opening hits conditional on
length-specific margins. The sign of the weighted gap is a separate requirement. The two
statistics need not rank permutations identically.

| Reading | Plant probability | Changes | Opening share | Weighted reference | Adjusted p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 0% | 0 / 299 | 16.83% | 50.38% | 1 |
| ZL3b | 30% | 103 / 299 | 35.65% | 54.05% | 1 |
| IT2a | 0% | 0 / 324 | 18.71% | 44.18% | 1 |
| IT2a | 30% | 111 / 324 | 36.38% | 49.09% | 1 |

The positive plant raised opening hits but left the gap negative. Even replacing every changed
token's hit status with a hit would leave opening shares below the references.

The [post hoc breakdown](diagnosis.md) shows that most changed tokens did match ch. About a
third of the already-y openings had no in-line match after **any** glyph. T375 permutes
position labels within each remainder. That breaks dependence on the first glyph conditional
on the remainder, yet keeps the number of opening and in-line occurrences of every remainder.
Matching on length alone leaves that imbalance. The test missed a known change on this
background. This does not establish how the manuscript's y arose.

## Reproduce

From the log worktree with both data repositories under ~/Source, run each command separately.
The end check succeeds. The next two runs intentionally exit nonzero at the failed control.
The diagnosis uses only the shuffled controls.

```sh
REPO="$HOME/Source/voynich-research"
DL="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --end > results/t631/end.md
nice -n 10 python3 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --mutate=drop-plant
nice -n 10 python3 -I -B scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" > results/t631/t631.md
nice -n 10 python3 -I -B scripts/t631_diagnose.py "$REPO" "$DL/bible" scripts "$DL" > results/t631/diagnosis.md
```
