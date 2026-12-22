# T863 · First-word o in multiword labels

**Supported in both readings.** Within multiword labels, words beginning with o occur first more often
than uniform word order predicts. The difference persists on labels with identical word sequences in
both readings and after excluding commas. The shared labels supply one common sample.

| Sample | First o | Later o | Expected first count | Upper p |
|---|---:|---:|---:|---:|
| ZL3b, deciding | 70/115 (60.9%) | 32/145 (22.1%) | 46.78 | 6.18e-9 |
| IT2a, deciding | 74/120 (61.7%) | 28/150 (18.7%) | 46.33 | 1.10e-10 |
| ZL3b, no commas | 45/79 (57.0%) | 27/95 (28.4%) | 33.75 | .000449 |
| IT2a, no commas | 74/120 (61.7%) | 28/150 (18.7%) | 46.33 | 1.10e-10 |
| Identical sequences, both | 32/46 (69.6%) | 9/59 (15.3%) | 18.92 | 4.63e-7 |

The raw later share weights longer labels more heavily. The test gives each locus one first slot,
fixes its own count of o-words and sums its probability k/n. The upper tail includes ties.
Only mixed labels can change the count under shuffling. Uniform exchange assumes independent
permutations across loci. Neither o's function nor the direction of writing follows from this result.
The two transcriptions describe the same manuscript.

## Coverage

| Reading | T409 eligible words | L keys | Duplicate | Under two pieces | Invalid multiword | Kept | Mixed |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 1,072 | 1,028 | 0 | 893 | 20 | 115 | 69 |
| IT2a | 945 | 882 | 0 | 752 | 10 | 120 | 80 |

T840 reproduced T409's ordered word lists exactly. The stricter rule drops a whole multiword
locus for any unreadable or single-glyph piece. See [coverage](coverage.csv) and [scores](score.csv).

## Controls

The [plan](plan.md) and [gate](gate.csv) precede observation of the first slots. The toy matched exhaustive
enumeration. Deliberately promoting a later word after a failed first word triggered the exclusion check.

| Reading | First-slot odds | First significant count | Calls out of 200 | Required | Exact call probability |
|---|---:|---:|---:|---:|---:|
| ZL3b | Uniform | 54 | 8 | <=16 | .049882 |
| ZL3b | Fourfold | 54 | 200 | >=160 | .999946 |
| IT2a | Uniform | 55 | 2 | <=16 | .031647 |
| IT2a | Fourfold | 55 | 200 | >=160 | .999976 |

The [trials](trials.csv) use only [unordered counts](margins.csv) per label.

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t863_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t863_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t863_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=promote
```
