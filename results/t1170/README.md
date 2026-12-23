# T1170 · Replay of T697

**Verdict: supported.** T697's script, rerun unchanged, wrote `tables.md` byte for byte as
committed, in two separate processes. All 690 table cells match and 0 differ. All
21 checks of README, F778 and rule-line statements hold, with 0 misses.

See [plan.md](plan.md) for the rule and [compare.csv](compare.csv) for every table cell.

## Deciding numbers

| ZL | Number | T697 | Replay |
|---|---|---:|---:|
| A | Lines before | 525 | 525 |
| A | Lines kept | 434 | 434 |
| A | Slope from word 2 | +0.806857 / +0.387277 / +1.228427 | +0.806857 / +0.387277 / +1.228427 |
| A | Slope from word 3 | +0.029282 / -0.531743 / +0.530465 | +0.029282 / -0.531743 / +0.530465 |
| A | Paired change | -0.777575 / -1.512137 / -0.133910 | -0.777575 / -1.512137 / -0.133910 |
| A | Word 2, glyphs | -0.240148 / -0.358768 / -0.126242 | -0.240148 / -0.358768 / -0.126242 |
| A | Word 2, text SDs | -0.153953 / -0.229998 / -0.080931 | -0.153953 / -0.229998 / -0.080931 |
| B | Lines before | 1043 | 1043 |
| B | Lines kept | 999 | 999 |
| B | Slope from word 2 | +0.565999 / +0.266793 / +0.864961 | +0.565999 / +0.266793 / +0.864961 |
| B | Slope from word 3 | -0.245969 / -0.553057 / +0.057287 | -0.245969 / -0.553057 / +0.057287 |
| B | Paired change | -0.811968 / -1.221284 / -0.388259 | -0.811968 / -1.221284 / -0.388259 |
| B | Word 2, glyphs | -0.149250 / -0.243470 / -0.058491 | -0.149250 / -0.243470 / -0.058491 |
| B | Word 2, text SDs | -0.093820 / -0.153047 / -0.036768 | -0.093820 / -0.153047 / -0.036768 |

Slopes and changes read mean / low / high of the 95% page interval.

## All tables

| Table | Cells | Differ |
|---|---:|---:|
| Original baseline and sample losses | 161 | 0 |
| Matched slopes | 207 | 0 |
| Original word 2 minus interior mean | 161 | 0 |
| Matched word 2 minus interior mean | 161 | 0 |

## README, F778 and rule-line statements

| Source | Number | Rebuilt from the replay | Found |
|---|---|---|---|
| README | ZL A slope table row | A / 525 / 91 / 434 / +0.807 (+0.387 to +1.228) / +0.029 (−0.532 to +0.530) / −0.778 (−1.512 to −0.134) | yes |
| README | ZL B slope table row | B / 1,043 / 44 / 999 / +0.566 (+0.267 to +0.865) / −0.246 (−0.553 to +0.057) / −0.812 (−1.221 to −0.388) | yes |
| README | ZL A word 2 table row | A / −0.240 (−0.359 to −0.126) / −0.154 (−0.230 to −0.081) | yes |
| F778 | ZL A slope with and without word 2 | +.807 to +.029 in A | yes |
| F778 | ZL A paired change | A -.778 (-1.512 to -.134) | yes |
| F778 | ZL A lines kept | 434 of 525 (A) | yes |
| F778 | ZL A word 2 in glyphs | A -.24 | yes |
| F778 | ZL A word 2 in text SDs | A -.154 (-.230 to -.081) | yes |
| README | ZL B word 2 table row | B / −0.149 (−0.243 to −0.058) / −0.094 (−0.153 to −0.037) | yes |
| F778 | ZL B slope with and without word 2 | +.566 to -.246 in B | yes |
| F778 | ZL B paired change | B -.812 (-1.221 to -.388) | yes |
| F778 | ZL B lines kept | 999 of 1,043 (B) | yes |
| F778 | ZL B word 2 in glyphs | B -.15 | yes |
| F778 | ZL B word 2 in text SDs | B -.094 (-.153 to -.037) | yes |
| F778 | six Voynich word 2 intervals below 0 | all six Voynich readings below 0 | yes |
| F778 | manuscripts with a short second word | H7, H11 and H12 among the ordinary manuscripts also have a short second word | yes |
| F778 | H4 lines kept | H4 keeps 63 | yes |
| README | H4 lines kept | H4 retains only 63 | yes |
| F778 | both paired changes below 0 | both paired changes wholly below 0 | yes |
| tables.md | rule on matched lines | Exploratory rule on matched ZL lines — word 2. | yes |
| tables.md | rule on original baselines | Using original baselines — word 2. | yes |

## Files

| File | Against | Result |
|---|---|---|
| `replay/tables.md` | `results/t697/tables.md` | identical |
| `replay/tables2.md` | `results/t697/tables.md` | identical |
| `replay/t697.svg` | `results/t697/t697.svg` | identical apart from the host line |

No replayed file is over 100 kB, so all are committed and there is no `texts.sha256`.

## Commands and exit codes

`scripts/t1170_run.sh DL`, with `DL` as described in [plan.md](plan.md), then
`python3.14 -I -B scripts/t1170_compare.py`. The six faults are meant to fail.

```
report exit=0 seconds=12 
second exit=0 seconds=11 
mutate-minimum exit=1 seconds=1 ValueError: line minimum failed
mutate-retain exit=1 seconds=0 ValueError: first-third removal failed
mutate-mean exit=1 seconds=0 ValueError: interior mean failed
mutate-touch exit=1 seconds=0 ValueError: decision boundary failed
mutate-tables exit=1 seconds=12 ValueError: T688 reproduction failed
mutate-baseline exit=1 seconds=11 ValueError: first-third baseline failed
graph exit=0 seconds=0 
```

The stderr tracebacks are not committed. `run.log` holds each error line.

## Notes

- Changes: none to old scripts. `scripts/t1170_graph_patched.py` only moves the graph's folder.
- The `t641_*` and `t652_*` sources are missing from `~/Source/voynich-log/dl`. The replay used
  copies from a session scratch folder, which a reboot can remove. Both SHA-256 lists passed.
- T697's interpreter path, `~/Source/negative-mass/.venv`, does not exist on this machine. The
  replay used Python 3.14.10 with NumPy 2.5.5.
- The replay shows the numbers reproduce. It does not test T697's reading of them, which stays
  exploratory.
