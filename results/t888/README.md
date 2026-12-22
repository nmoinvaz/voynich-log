# T888 · Longer paragraphs show no consistent excess of plain p or f

**Refuted at the gated strength.** The number of long paragraphs opening with p or f
is close to expectation in ZL and a little above in IT2a. Neither full reading clears
the upper-tail threshold. This leaves room for effects weaker than the twofold plant.

| Reading | Sample | Pages | p/f in long | p/f in rest | Expected p/f in long | Exact upper p |
|---|---|---:|---:|---:|---:|---:|
| ZL | All | 70 | 90/141 | 145/222 | 90.26 | .57517 |
| IT2a | All | 77 | 88/139 | 149/236 | 84.97 | .27024 |
| ZL | Exclude quire 20 | 47 | 35/57 | 44/77 | 33.05 | .27034 |
| IT2a | Exclude quire 20 | 54 | 41/63 | 45/84 | 35.86 | .03216 |

The last two rows are descriptive. Only IT2a crosses .05 there. F968 found that ZL
often leaves a final start unmarked relative to IT2a. A merge can remove one head,
lengthen another paragraph and shift the within-page mean. The samples thus differ in
more than their opening glyphs. This comparison cannot attribute the difference to one
cause or establish the scribe's intent.

## Sample and controls

Use T760's numeric A/B pages and explicitly marked paragraphs. Drop the first marked
paragraph on each page before selecting plain p, f, k or t heads. Require two or more
such remaining heads. Long means strictly above the retained page mean in P lines.
Exchange head classes within pages. The [scores](score.csv) use the convolution of
page hypergeometric distributions. The [plan](plan.md) fixes both tests and controls.

| File | Variable pages | Cutoff | Null calls / 200 | Exact null | Double odds calls / 200 | Exact power |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 44 | 98 | 11 | .03601 | 167 | .83134 |
| IT2a | 47 | 93 | 6 | .03321 | 173 | .83313 |

Both [margin](margins.csv) hashes matched. The exhaustive toy passed. Admitting a
bench or counting a tie as long each failed the fixture. Commit a60d311d records the
[controls](gate.csv) before scoring.

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. Each mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t888_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t888_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t888_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=bench
nice -n 10 python3 -I -B scripts/t888_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=tie
```
