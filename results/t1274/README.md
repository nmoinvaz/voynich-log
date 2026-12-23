# T1274: independent recount of T495

**Verdict: supported.** All 152 deciding rows match under the reviewed code's convention for the two
unstated control steps. One row of 218 fails, and it does not decide.

## What matched
| Value (ZL3b and IT2a) | T495 | Recount |
|---|---:|---:|
| Testable rings / layout clusters | 4 / 3 | 4 / 3 |
| Clusters hit, p | 1, .4568 | 1, .4568 |
| Rings hit, p | 2, .2174 | 2, .2174 |
| Group starts, arc in degrees | 28, 82.5 | 28, 82.5 |
| Earliest and latest start | 08:45, 11:30 | 08:45, 11:30 |

The controls pass at TOL 12 and the verdict word is `refuted` again.

| Cluster test rate, TOL 12 | T495 | Convention | Blind |
|---|---:|---:|---:|
| Planted | 1.000 | 1.000 | 1.000 |
| Half planted | .735 | .685 | .205 |
| Unplanted | .025 | .050 | .005 |

## Failing row
`results/t495/results.md:161`: "a uniform draw would span about 347". The smallest arc holding 28
uniform points averages 309.5 degrees (100000 draws, SE .04). The script uses 360 x (1 - 1/n)
(`scripts/t495_decan_arcs.py:181`). The observed 82.5 degrees is still far below it.

## Blind pass
With my own reading of the control steps, the half and unplanted rates above fail their tolerances.
They fail in five deciding rows (two in the report, three in F584) and four other rows. Every exact
count and p value already matched. `recount.json` holds the blind pass and `reviewed.json` the pass
under the convention. The `blind_recount` column of `checks.csv` keeps both.

## Unstated steps
`unstated.csv` lists them. The two that change numbers:

* Which clusters the half control plants. The code plants every other one of the seven page layouts.
* Jitter. The code draws it per label and snaps each label to the 7.5-degree grid.

## Text slips
* `results/t495/results.md:161`: the 347 above.
* `results/t495/plan.md:30`: names a 5+16+10 layout. No page has it.
* `results/t495/controls.md:1`: titled "T495 results". The file is the head of `results.md`.
* `results/t495/plan.md:21`: the 7.5 sensitivity cannot differ from TOL 12 on the manuscript. Clocks
  are in 15-minute steps, so every offset is a multiple of 7.5. The two control rows at
  `results.md:55` and `results.md:65` differ only by their draws.
* `results/t495/results.md:79`: the TOL 36 control fails, yet the TOL 36 scores are listed with no
  note. The plan says not to score after a failed control. The code gates on TOL 12 only.

## What ran
From the repository root, Python 3.14, `nice -n 10`, one process.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1274_recount.py ~/Source/voynich-log/dl/ivtff results/t1274/recount.json` | 0 |
| `python3.14 -I -B scripts/t1274_recount.py ~/Source/voynich-log/dl/ivtff results/t1274/reviewed.json reviewed` | 0 |
| `python3.14 -I -B scripts/t1274_checks.py` | 0 |

Each was run twice and `cmp` found the outputs identical.

`plan.md` and the blind pass were committed and pushed before any T495 or T482 script or log was
opened. T495's script was read afterwards and not run. F584's "rerun here, identical" is therefore
not checked.
