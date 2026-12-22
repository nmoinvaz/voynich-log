# T678 · Is line-final m shared by every hand? (#281)

Written and committed before any per-hand m excess. The only observed values seen so far are the pooled ZL3b +.142, z 36.2 (F391), which the panel's `item8` reproduces.

## Rule (fixed before running)

- Readings: ZL3b-n primary, IT2a-n beside. Hand per page from ZL's `$H` header, read as T668 reads it. Pages with no hand are dropped.
- Statistic: T389's item 8 on a hand's own lines, unchanged: `t375_final_forms.side(tokens(L, "end"), Random(375), 500)`. The m excess is the centered line-end excess and z is against the shuffle of positions within each head. p is one-sided from z (normal).
- Gate, per hand and reading: shuffle the hand's own positions within each head (20 fresh shuffles), plant an m excess of +.071 (half the pooled ZL value) by turning that many line-final tokens into m, and score with the same function. Detected means p < .01 (z >= 2.326). A hand is testable if at least 16 of 20 are detected. Hands under 50 lines are skipped.
- Verdict:
  - shared: at least two testable hands and every testable hand has p < .01.
  - one hand's: exactly one testable hand has p < .01 and the other testable hands have p > .05.
  - untestable: fewer than two testable hands.
  - mixed: anything else.
- Beside: each hand's excess with a page bootstrap 95% interval (200 resamples, 20-draw shuffle mean), and Currier A without hand 1 (`A-1`).
- Controls: fixture for the plant (adds exactly round(.071 k) line-end m, moves no head or position), the hand split (including A-1), and the item 8 wrapper against T375's function. `--mutate=plant` and `--mutate=hands` each fail the fixture.

## Gate result

| Reading | Hand | Lines | Tokens | Line-end tokens | Planted | Detected | False positives | Median z | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL3b | 1 | 1,477 | 9,731 | 893 | 63 | 20/20 | 0/20 | 7.6 | testable |
| ZL3b | 2 | 1,227 | 10,343 | 830 | 59 | 20/20 | 0/20 | 7.8 | testable |
| ZL3b | 3 | 1,180 | 11,030 | 631 | 45 | 20/20 | 0/20 | 5.4 | testable |
| ZL3b | 5 | 94 | 836 | 39 | 3 | 5/20 | 1/20 | 1.5 | untestable |
| ZL3b | A-1 | 80 | 721 | 39 | 3 | 5/20 | 0/20 | 1.3 | untestable |
| IT2a | 1 | 1,477 | 9,771 | 891 | 63 | 20/20 | 0/20 | 7.5 | testable |
| IT2a | 2 | 1,228 | 10,426 | 838 | 59 | 20/20 | 0/20 | 7.2 | testable |
| IT2a | 3 | 1,179 | 11,107 | 642 | 46 | 20/20 | 0/20 | 5.4 | testable |
| IT2a | 5 | 94 | 841 | 36 | 3 | 3/20 | 0/20 | 1.3 | untestable |
| IT2a | A-1 | 80 | 710 | 37 | 3 | 1/20 | 0/20 | 1.4 | untestable |

Hands 1, 2 and 3 are testable in both readings, so the verdict can be shared, one hand's or mixed. Hand 5 and A-1 have about 39 line-end tokens, so the +.071 plant is 3 tokens and cannot be seen. They are scored and shown but do not enter the verdict. Hand 4 has no paragraph lines. Hand-less pages (45 lines) are dropped.
