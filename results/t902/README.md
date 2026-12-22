# T902: the core link does not cross the line break

**Verdict: refuted.** From a line's last word to the next line's first word, the link between cores
is .05 (ZL) and .07 (IT2a) of its mid-line strength, with upper bounds of .21 and .25. Both
line-edge arms carry, at .45 to .71.

`R` is the arm's link as a share of the mid-line link; 1 means as linked as mid-line.

| arm                  | ZL pairs | ZL R (se)  | ZL z | IT2a pairs | IT2a R (se) | IT2a z |
| -------------------- | -------: | ---------: | ---: | ---------: | ----------: | -----: |
| cross (line break)   |     2516 |  .05 (.08) |  0.5 |       2478 |   .07 (.09) |    0.8 |
| skip (two lines on)  |     1880 | -.05 (.10) | -0.5 |       1847 |   .12 (.10) |    1.1 |
| first-second         |     3155 |  .71 (.07) | 10.5 |       3123 |   .71 (.07) |   10.0 |
| penultimate-last     |     3181 |  .48 (.08) |  6.1 |       3133 |   .45 (.08) |    5.5 |

## Limits

- **B carries the verdict.** B's cross arm is .05 and .03 (se .08). A's is .02 and .28 (se .26
  and .32), which decides nothing.
- **The edge arms test each edge word in the other role.** `first-second` has the line's first word
  as the source, `cross` has it as the target. `penultimate-last` has the last word as the target,
  `cross` has it as the source.
- **A line's edge words link less than mid-line words.** The plants assumed full strength at both.
  Post hoc: if the two losses multiplied, a carried link would read about .34 (ZL) and .32 (IT2a).
  Both cross upper bounds are below that.

## Beside, no verdict

- Across a drawing gap: ZL .15 (se .22, 567 pairs), IT2a .57 (se .25, 590 pairs). Too few to
  decide.
- Near-copies kept: cross .00 and .02.

## Gate

Committed and pushed before the run (`gate.csv`). Of 500 trials:

| case                  | bar                        | ZL       | IT2a     |
| --------------------- | -------------------------- | -------- | -------- |
| carried, supported    | >= 450                     | 500      | 500      |
| reset, refuted        | >= 350 (supported <= 10)   | 474 (0)  | 449 (0)  |
| near, supported       | <= 50                      | 14       | 10       |
| 40% altered, supported | none                      | 492      | 483      |
| 60% altered, supported | none                      | 364      | 344      |

## Checks

- Gate and run rerun without `-I` under `PYTHONHASHSEED=17`, and with `-I`: all four CSVs
  byte-identical.
- A separate parser and scorer reproduces pairs, R and se of the four arms in both readings.
- Scores match the formula computed by hand on 300 cells a reading. The exact exchange mean and
  variance match 200,000 shuffles of one page.
- The tokenizer matches T896's on every P line.

## Files

`plan.md`, `gate.csv`, `arms.csv` (every arm, A and B, near-copies kept), `conditions.csv`,
`verdict.csv`; `scripts/t902_corebreak.py gate|run REPO`.
