# T886 · Single-reader starts cluster at the last boundary

**Supported.** The last paragraph start was marked by only one reader on 19 pages out of 73.
Exchanging the paired marks within pages predicts 10.64. The exact inclusive upper p is .000785.
This is one paired comparison. It does not establish that either reader omitted a genuine boundary.

## What happens to the closing paragraph

Inserting only the missing last start in each reading reverses the short-paragraph gap on the
paired sample. The residual is small. This is a descriptive sensitivity check on T885.

| Reading | Earlier paragraph still open | Already closed | Short before | Short after |
|---|---:|---:|---:|---:|
| ZL3b | 16 | 1 | 14/73 (19.18%) | 29/73 (39.73%) |
| IT2a | 2 | 0 | 26/73 (35.62%) | 27/73 (36.99%) |
| ZL minus IT, percentage points | | | −16.44 | +2.74 |

T784 keeps counting lines until a start or end. A missing start when a paragraph is open
therefore merges material. At f84v.46 the paragraph had already ended. ZL's loader skipped
six lines that become a separate paragraph after insertion. Twelve of the seventeen insertions
in ZL yield a one-line closing paragraph. Each [changed page](repairs.csv) lists its original
and modified P-line counts. All ends and other lines stay fixed. The intervention uses the
union of the marks, so physical evidence would be needed to choose between the readings.

## Coverage and controls

| Stage | Pages |
|---|---:|
| T784 eligible ZL3b, 33 short closings as in T885 | 131 |
| T784 eligible IT2a, 49 short closings as in T885 | 136 |
| Eligible in both | 131 |
| Identical ordered P keys | 131 |
| At least two union starts after the first P line | 73 |
| Variable under exchange | 28 |

The sample excludes pages with just one usable boundary because there is no other boundary
to exchange it with. Across the [paired pages](margins.csv), 33 of 221 eligible starts
are single-reader. On each page, k such starts among n give probability k/n for the last.
The test convolves those probabilities. A page can contribute at most once.

| Arm | Calls / 200 | Exact probability | X cutoff |
|---|---:|---:|---:|
| Null | 5 | .025109 | 16 |
| Fourfold odds | 186 | .935621 | 16 |

All T784 lengths, T885 totals and the [plan](plan.md) hash matched. Enumeration and the
two states of the preceding paragraph passed. A spurious start and a swapped endpoint
each failed the toy as intended. [Controls](gate.csv) were committed at cf5068eb before
scoring. See the [test](score.csv) and [insertion totals](summary.csv).

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. Each mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t886_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t886_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t886_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=swap
nice -n 10 python3 -I -B scripts/t886_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=insert
```
