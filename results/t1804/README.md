# T1804 held-out scoring time

**Pass.** The A swap forecast took 12.89% less time by the median of
the three paired changes. It ran faster in two pairs and slower in one.
All timed commands, profiles and byte comparisons exited 0.

## Elapsed time per command

| Command | Pair | Before | After | Paired time change |
|---|---|---:|---:|---:|
| Selftest | 1 | 572.04 ms | 528.54 ms | −7.60% |
| Selftest | 2 | 479.27 ms | 448.03 ms | −6.52% |
| Selftest | 3 | 460.98 ms | 464.90 ms | +0.85% |
| Selftest | Median | 479.27 ms | 464.90 ms | −6.52% |
| A swap | 1 | 86.854 s | 61.193 s | −29.54% |
| A swap | 2 | 67.672 s | 58.951 s | −12.89% |
| A swap | 3 | 85.404 s | 98.493 s | +15.33% |
| A swap | Median | 85.404 s | 61.193 s | −12.89% |

Each column has its own median. The last column uses
`100 × (after / before − 1)` within each pair, before rounding.
The shared Mac showed substantial variation. The selftest spends much
of its time on imports and data loading. It never calls `KN.bits`.

## Checks and profiles

The baseline toy probabilities summed to 1.0 before the forecast.
Both memory checks passed. Each selftest matched the baseline stdout.
Every forecast matched all 15 stored section A rows byte for byte.
The forecast scores planted targets only.

| A swap profile | Before | After |
|---|---:|---:|
| Calls to `KN.prob` | 8,340,408 | 2,150,118 |
| Time in `KN.prob` including callees | 96.63 s | 23.13 s |
| Total profile time | 215.02 s | 124.70 s |

Training and scoring read the same overlapping tuples. Each score
caches one log probability per distinct tuple, preserving the input
order of subtractions. The cache expires when the score returns
because the next test vocabulary can change the probabilities.

Synthetic checks compared 750 unrounded scores using exact float
representations. All matched. They covered orders 1 through 6, empty
training data, repeated and unseen symbols, line boundaries and changes
in test vocabulary on the same fitted counts.

## Reproduction

Run from the repository root. Use a fresh scratch directory for `d`.
The baseline is 75adce12 and the updated scorer is 355de3dc.

```sh
d='<scratch>'
export PYTHONHASHSEED=0
nice -n 10 git archive 75adce12 scripts > "$d/scripts.tar"
nice -n 10 tar -xf "$d/scripts.tar" -C "$d"
nice -n 10 jq -Rr 'select(fromjson.section=="A")' \
    results/heldout_junction_swap_forecast.jsonl > "$d/reference"

s="$d/scripts"
nice -n 10 python3.14 -B -s -m cProfile -o "$d/self.prof" \
    "$s/heldout.py" selftest > "$d/self"
nice -n 10 python3.14 -B -s -m cProfile -o "$d/forecast.prof" \
    "$s/heldout_junction_forecast.py" A swap > "$d/profile.out"
nice -n 10 cmp "$d/profile.out" "$d/reference"
```

Repeat the forecast profile with `s=scripts` for the updated call count.
For each timed command use `s="$d/scripts"` for before and `s=scripts` for
after. Run before first in pairs 1 and 3, after first in pair 2.
Time each fresh process with `time.perf_counter()` around
`subprocess.run` at inherited nice level 10. Include startup and
stdout writes. Exclude profiles and comparisons.

```sh
nice -n 10 python3.14 -B -s "$s/heldout.py" selftest > "$d/test.out"
nice -n 10 cmp "$d/test.out" "$d/self"
nice -n 10 python3.14 -B -s "$s/heldout_junction_forecast.py" A swap > "$d/swap.out"
nice -n 10 cmp "$d/swap.out" "$d/reference"
```
