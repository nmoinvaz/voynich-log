# T1077 · Recount of the paragraph room control

**Supported.** All [24 checks](checks.csv) match. Every cell fell short of
the required 16 detections in 20 trials. T716 stays **undecided**.
This recount covers only its power check. It computes no observed
contrast by room, deals or secondary analyses.

| Reading | Final | Left out | Used | Target | Published | Planted hits | Plain hits | Plain mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b A | 137 | 2 | 135 | .232420 | .232 | 1 | 0 | −.318 |
| ZL3b B | 420 | 59 | 361 | .132625 | .133 | 5 | 0 | −.135 |
| IT2a A | 158 | 6 | 152 | .234545 | .235 | 3 | 0 | −.278 |
| IT2a B | 435 | 73 | 362 | .077975 | .078 | 2 | 0 | −.177 |

Even a random final word gives a negative mean in the simulation.
A longer draw leaves less room on the line, so the draw itself can
move the line into the low-room group. The low detection rates leave
the actual role of available space unresolved.

[Controls](controls.csv) give the calibration means and the pooled
T667 checks. [Trials](trials.csv) gives the percentile intervals from
resampling whole pages with the simulated terciles held fixed.
The [plan](plan.md) sets the target tolerance and the stopping rule.

## Independence and gate

I wrote T667 and read T716's published gate table. My inventories
T763, T793, T794, T807, T809 and T883 list T716. T794 screened its
paragraph flags. Other runners produced T710 and T716. After filing,
I checked reader and calibration conventions. The new reader, weighted
draws and page bootstrap use only the Python standard library.
They share the source files, definitions, seeds and published
reference values. No reviewed code is imported.

Commit `1fc800a5` fixed the plan and [toy results](toy.csv) before
any count. The paragraph and tercile allocations and planted sign
passed. Reversing the difference failed the positive plant check.
A separate run verified the CSV files byte for byte.

## Unstated steps

I count each of the first three rows as a parse specification defect
in T716's plan. It delegates selection to earlier code. The last two
rows give further details needed to replay the simulation.

| Step | Convention used |
|---|---|
| Page and paragraph | Use P lines on numbered r/v pages with optional panel digit, by each file's own A/B tag. Start on page change, `@` prefix, `<%>` or after `<$>`. |
| Tokens | Keep the first bracket reading and brace contents. Remove comments and hand tags. Split on periods, commas and both drawing marks. Match cth, ckh, cph, cfh, ch and sh before single glyphs. Count rare codes and question marks as one each and apostrophes as zero in physical widths. Only lowercase letter strings are readable. |
| Split filter | Count readable interior tokens by section. At a readable junction flag an unseen lower opener or one less frequent than its joined form. Trim a flagged opener. Require a readable last word and at least four readable words left. Exclude continuing lines before flagged or unreadable openers from the SD pool. Physical width retains all pieces. |
| Calibration | Check the pooled means against T667 to five decimals. Halve the published means. Start at [0,1], double the upper bound as needed and retain the upper endpoint after 30 bisections on common draws. Center the exponents by a constant. |
| Resampling | Index pages in first appearance order. Reuse the same page draws for each trial in a cell. Pair tilted and plain trials on the same held-out uniforms. |

## Replay

Run from the worktree root. The default data folder is `dl/`.
This run used the two ledger files below. [Input hashes](inputs.csv)
are relative to `DATA`.

```text
/Users/nathan/Source/voynich-log/dl/ivtff/
├── ZL3b-n.txt
└── IT2a-n.txt
```

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1077_recount.py --toy
nice -n 10 python3 -I -B scripts/t1077_recount.py --verify
```

Omit `--verify` to regenerate the control tables. This negative check
must exit with status 1 before reading the transcriptions.

```sh
nice -n 10 python3 -I -B scripts/t1077_recount.py --mutate
```
