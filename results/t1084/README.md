# T1084 · T761 nearest-bin power gate

**Supported.** All [34 checks](checks.csv) matched. Both readings
fell short of the required 16 detections in 20 trials. Every plant
completed, so the misses came from the trend test. The control
increases just the nearest bin. The remaining four bins can still
rank in any order. T761 stays **undecided**. No actual trend,
graded plant or secondary arm was scored.

| Reading | Pairs | Pages | Rho cutoff | Completed | Detected | False calls |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 3311 | 196 | −.80 | 20 | 6 | 2 |
| IT2a | 3277 | 196 | −.80 | 20 | 2 | 0 |

| Difference in glyphs | ZL3b pairs | ZL3b expected | IT2a pairs | IT2a expected |
|---|---:|---:|---:|---:|
| 0–2 | 1321 | 90.5 | 1378 | 93.1 |
| 3–5 | 917 | 56.0 | 922 | 54.7 |
| 6–9 | 461 | 22.4 | 420 | 18.5 |
| 10–14 | 204 | 8.7 | 161 | 7.2 |
| 15 or more | 408 | 34.2 | 396 | 30.9 |

[Controls](controls.csv) retain full precision. Every [exchange mean](exchange.csv)
was within four Monte Carlo standard errors of its exact expectation.
The error is the population SD across draws divided by the square root
of the draw count. [Trials](trials.csv) gives each exchanged copy's
counts, nearest-bin goal, achieved total and tail probabilities.
The [plan](plan.md) fixes the thresholds.

## Independence

I wrote upstream T658. Another runner produced T759 and T761.
My generic inventories T793, T794, T807, T809 and T883 covered
this area. T794 screened last-word pair locators including the
ZL count. T807 screened bracket changes. I saw the published report
and plan. After filing I checked how T761 and its dependencies
parse, exchange and plant. This reimplementation uses Python's
standard library and imports no reviewed code. Shared inputs are the
transcriptions, conventions, seed and published comparison values.

Commit `b0540823` froze the [toy checks](toy.csv) before reading
either file. Treating compound glyphs as separate letters failed
the bin cutoff check. A second run verified all CSVs byte for byte.

## Unstated steps

I count each row as a parsing defect in the plan. The original plan
refers to earlier units without specifying these decisions.

| Step | Convention reproduced |
|---|---|
| Page and locator | Accept numbered r/v pages with optional panel digit and A or B metadata. Accept P with an optional suffix and prefix from `@+*=~&` or none. This excludes fRos. |
| Markup | Take the first bracket reading. Keep the content of braces. Split on periods, commas and `<->`. Strip other angle tags including `<~>`, which can join adjacent text. |
| Word selection | Keep only lowercase a–z words. Drop unreadable and rare-code words, then empty lines. This can move the last readable word and change which lines count as neighbors. |
| Paragraphs | Compare consecutive retained lines on the same page. Reject an upper `<$>` or a lower `<%>` or `@` start. The upper line can start a paragraph and the lower can end it. |
| Glyph count | Count cth, ckh, cph, cfh, ch and sh singly. Count the remaining letters separately, without spaces. Map the four three-letter initials to the middle letter for the first-glyph classes. |

The exchange visits groups sorted by bin then page. Each reading
uses one random stream. Generate all fresh copies before any plant.
The goal uses one Bernoulli draw per nearest-bin pair. Within each
page, list gain-one swaps before gain-two swaps in index order and
sample uniformly from all allowed swaps. A draw already at or above
goal is complete. The lower tail includes ties within 1e-12.

## Replay

Run from the worktree root. [Hashes](inputs.csv) identify both inputs
relative to DATA.

```text
/Users/nathan/Source/voynich-log/dl/ivtff/
├── ZL3b-n.txt
└── IT2a-n.txt
```

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1084_recount.py --toy
nice -n 10 python3 -I -B scripts/t1084_recount.py --verify
```

Omit `--verify` to regenerate the tables. This mutation must exit 1
on the synthetic cutoffs before any input is read.

```sh
nice -n 10 python3 -I -B scripts/t1084_recount.py --mutate
```
