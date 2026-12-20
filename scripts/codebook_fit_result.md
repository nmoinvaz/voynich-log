| Target | Types/10k | Top-10 share | Lag 1 | Lag 2 | Mean 3-10 |
|---|---:|---:|---:|---:|---:|
| Voynich A | 2,894 | 16.3% | 1.25 | 1.38 | 1.28 |
| Voynich B | 2,273 | 14.7% | 1.24 | 1.57 | 1.29 |

Positive control target: 1,321 | 17.2% | 1.21 | 1.42 | 1.19
  0 grid settings match; true setting among them: False; closest: alpha 0.5, s 32, uniform, nulls 30% of 20 (distance 1.22)
Traceback (most recent call last):
  File "/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/codebook_fit.py", line 132, in <module>
    best_l, matches_l = search(latin, Counter(latin), targets)
                        ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/codebook_fit.py", line 97, in search
    d = distance(st, t)
  File "/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/codebook_fit.py", line 44, in distance
    return max(abs(math.log(a / b)) / math.log(1 + t) for a, b, t in zip(st, target, TOL))
  File "/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/codebook_fit.py", line 44, in <genexpr>
    return max(abs(math.log(a / b)) / math.log(1 + t) for a, b, t in zip(st, target, TOL))
                   ~~~~~~~~^^^^^^^
ValueError: expected a positive input, got 0.0
