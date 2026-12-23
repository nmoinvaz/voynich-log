# T1486: independent recount of T299 (nest order)

**Verdict: supported.** All 96 deciding rows of checks.csv match, as do the 18 non-deciding ones.
The control outcome (FAIL) and the call (no verdict) follow. F301 stays control-failed.

## Two passes

The blind pass (scripts/t1486_count.py, pushed before any T299 code was read beyond its docstring)
matched the 11 strata, 45 leaf pairs and 174 page pairs. The reports do not define D, so its slopes
differ (Voynich +0.522, p .0344). It took the scribe slopes as printed.

The second pass (scripts/t1486_reviewed.py) uses the reviewed conventions with its own loader,
layout, D, slope, permutation and seriation. The scribe is not independent: it runs the S79 scripts
of the research repository and the one generator function of scripts/t289_fuse.py, read from the
file without importing it. No t299, t287 or t300 script is run or imported.

| Deciding values | T299 | Recount |
|---|---:|---:|
| Voynich slope, p | +0.500, .0103 | +0.500, .0103 |
| Voynich A, B slopes | +0.132, +0.589 | +0.132, +0.589 |
| Nest-order seeds 21-23 | +2.469, +1.044, +1.132 | same |
| Binding-order seeds | +0.819, +0.323, +0.048 | same |
| Shuffled-sheet seeds | -0.091, +0.330, -0.133 | same |
| Binding pooled slope, two-sided p | +0.397, .040 | +0.397, .040 |

The binding gate is .040 against .05, 3.5 standard errors of the permutation draw.
Permutation seed 1 gives .042.

## Loader

The committed loader keeps the letters in `{...}` and reproduces the logged values. Deleting them
gives Voynich +0.509, p .0097 (reviewed_drop.json). The control outcome is the same.

## Exploratory, after the results were seen

Scribe seeds 24-43 (explore.txt). p values were not computed for them.

| Writing order | Mean slope | SD | Range | Positive |
|---|---:|---:|---|---:|
| Nesting | +1.072 | 0.315 | +0.480 to +1.611 | 20/20 |
| Binding | +0.334 | 0.293 | -0.413 to +0.777 | 17/20 |
| Shuffled sheets | +0.137 | 0.286 | -0.517 to +0.487 | 15/20 |

* The positive binding-order slope behind F301 is not peculiar to seeds 21-23.
* The Voynich +0.500 is not below every nesting-order seed over seeds 24-43 (lowest +0.480). The
  statement in F301 holds for seeds 21-23; 1 of these 20 falls below.
* F301's explanation, page size, is not computed by t299_nest.py or t299.md. In the recount, the
  within-stratum slope of mean page words on nesting distance is +19.8 (p .0002): +25.1 in quire T
  and +19.2 in quire M (p .13). Leaf-pair D correlates +0.68 with page words across quires. Both
  agree with the explanation and neither isolates it.

## Unstated steps

See unstated.csv; effects.csv holds the variants run.

## Text slips

None found in results/t299.md, the T299 row or F301.

## Commands

Run from the worktree root. All exited 0.

```sh
python3.14 -I -B scripts/t1486_count.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt keep results/t1486/blind_keep.txt
python3.14 -I -B scripts/t1486_count.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt drop results/t1486/blind_drop.txt
env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1486_reviewed.py ~/Source/voynich-research keep results/t1486/reviewed_keep.json
env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1486_reviewed.py ~/Source/voynich-research drop results/t1486/reviewed_drop.json
env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1486_checks.py ~/Source/voynich-research
env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1486_explore.py ~/Source/voynich-research > results/t1486/explore.txt
```

All were run at nice -n 10. Both blind outputs and reviewed_keep.json were byte-identical on a
second run, the latter also at hash seeds 0 to 4. reviewed_drop.json was also identical on a second run. checks.csv and effects.csv were byte-identical
between hash seeds 0 and 4. The dl copy of ZL3b-n.txt is identical
to the research repository's.
