# T1099 · Recount of T669's ZL page comparison

**Supported.** All [15 checks](checks.csv) match at the published
precision. The original call is **mixed**. T669 remains **undecided**.
Only the primary ZL comparison was scored.

The sign matters. For pages by the same hand, those in the same
illustration section have a slightly **lower** raw mean cosine than
those in different sections. The section shuffle usually makes the
gap more negative. The small upper-tail p therefore describes a smaller
shortfall than expected. It does not mean the raw difference is positive.
The other gap is positive and close to its shuffle mean.

| Cross-quire class | Pairs | Mean cosine |
|---|---:|---:|
| S · same hand and section | 3839 | .129647 |
| H · same hand only | 2611 | .131972 |
| X · same section only | 2936 | .065488 |

| Gap | Observed | Null mean | Null p99 | Draws at or above | Upper-tail p |
|---|---:|---:|---:|---:|---:|
| S−H | −.002325 | −.014894 | −.004788 | 20 | .002100 |
| S−X | +.064160 | +.063573 | +.064916 | 1477 | .147785 |

All 218 eligible pages enter the term weights. [Means](means.csv)
and [nulls](nulls.csv) give the unrounded results. The 99th
percentiles describe the randomized gaps. Each comparison used
10,000 valid draws. The upper tail includes the observed case.
Illustration categories proxy subject. Hand and language overlap,
limiting the hand exchanges described in the [original plan](../t669/plan.md).

## Independence and tests

I saw the original plan and published report. My generic inventories
T786, T793, T794, T807 and T809 include T669. T786 lists it as
external-hand. Another runner produced T656 and T669. I inspected
their conventions after filing. Shared material consists of inputs,
definitions, draw order, reference numbers and seeds. No reviewed
code is imported. Only random permutations use NumPy. Sparse word
counts, normalized weights and statistics use the standard library.

Commit `14eec338` fixed the [plan](plan.md) and [toys](toy.csv)
before any manuscript score. The planted section signal reached
the maximum in exactly two of 400 assignments. The known cosine,
pair classes and block checks passed. Admitting same-quire pairs
failed the intended toy. A second run verified all CSVs byte for byte.

## Unstated steps

Each row is a specification defect in the original plans. I used the
reviewed convention for each. None required changing a tolerance.

| Step | Convention |
|---|---|
| Locator scope | Numbered r/v pages with at most one panel digit. An optional locator prefix from `@+*=~&/!` precedes a capital and optional word character. This excludes fRos. |
| Markup | First bracket choice. Remove braces while preserving contents. Split at periods, commas and `<->`. Drop other angle tags, including `<~>`, without a space. Require the full token to match a–z. |
| Equal page sizes | Stable header order breaks ties. A zero-based rank r gets band floor(3r/N). Count single-letter words for size even though they drop out of the cosine. |
| Weight details | The referenced vectorizer defaults imply raw frequency times 1 + log((N+1)/(df+1)), with natural log, then unit Euclidean norm. |
| Random stream | Visit blocks and their pages in first-appearance order. Shuffle batches of 500 rows per block. Include constant-label blocks of size greater than one. |
| Numeric conventions | Use linear interpolation for p99. Count draws at least the observed gap minus 1e−12. |
| Decision wording | T669's code applies the two p-value thresholds without a separate sign check. Here a literal positive-gap requirement would also leave the call mixed. |

## Replay

[Input hashes](inputs.csv) are relative to DATA. The published hand
map supplies the hand, including the f101 aliases. All other labels
come from the ZL headers. Run from the worktree root.

```text
/Users/nathan/Source/voynich-log/dl/
├── ivtff/ZL3b-n.txt
└── t457_topic/repo/nmf-notebooks/nmf_out/nmf_6_map.csv
```

The run used Python 3.14.7 and NumPy 2.5.4.

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
export PY=/Users/nathan/Source/negative-mass/.venv/bin/python3
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 "$PY" -I -B scripts/t1099_recount.py --toy
nice -n 10 "$PY" -I -B scripts/t1099_recount.py --verify
```

Omit `--verify` to regenerate the tables. This negative check exits
with status 1 on the synthetic same-quire case.

```sh
nice -n 10 "$PY" -I -B scripts/t1099_recount.py --mutate
```
