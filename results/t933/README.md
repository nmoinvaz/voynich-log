# T933 (#536): do longer Voynich words have shorter inner syllables?

**undecided.** ZL3b and IT2a in eva units are off-natural (b -.247 and -.227, beyond every Bible by 2se). The same readings with `e` and `i` runs as units are neither (b -.210 and -.190). All four had to agree.

Plan and rule: [plan.md](plan.md). Redesign of T932, which was control-failed.

## Gate

| Row | Texts | Natural-like | Off-natural | Needed | Gate |
|---|---|---|---|---|---|
| Bibles | 38 | 71.7% | 1.3% | >= 65% and <= 5% | pass |
| Naibbe | 2 | 0.0% | 100.0% | off >= 95% | pass |
| Order-1 chain on Latin | 20 | 2.8% | 4.1% | natural <= 10% | pass |
| Order-2 chain on Latin | 20 | 5.8% | 2.0% | beside | |
| Order-3 chain on Latin | 20 | 70.8% | 0.0% | beside | |

## Manuscript ([results.csv](results.csv))

Natural-like needs b >= -.165 and b + 2se < 0. Off-natural needs b + 2se < -.165, or b - 2se > 0.

| Reading | Units | Types 3+ | b | se | b + 2se | Call |
|---|---|---|---|---|---|---|
| ZL3b | eva | 2,177 | -.247 | .027 | -.193 | off-natural |
| ZL3b | runs | 2,177 | -.210 | .023 | -.16496 | neither |
| IT2a | eva | 2,217 | -.227 | .029 | -.169 | off-natural |
| IT2a | runs | 2,217 | -.190 | .025 | -.141 | neither |

ZL3b in runs units misses off-natural by less than .0001. IT2a in eva units passes it by .004. Neither margin is wide.

## Where b sits (exploratory, not part of the rule)

All four b are below the lowest of the 38 Bible stretches (-.165).

| Text | b |
|---|---|
| Bibles, 38 stretches | -.165 to +.087 |
| Voynich, four variants | -.247 to -.190 |
| Timm's 20 texts (T932) | -.30 to -.10 |
| Naibbe, 2 stretches | -.48 and -.46 |

## Beside the verdict

Order-2 glyph chains trained on the Voynich words themselves ([chain.csv](chain.csv)). Every manuscript b is below all 20 chains of its variant.

| Reading | Units | Manuscript | Chain mean | Lowest chain | Chains natural-like |
|---|---|---|---|---|---|
| ZL3b | eva | -.247 | -.104 | -.142 | 20 of 20 |
| ZL3b | runs | -.210 | -.083 | -.113 | 20 of 20 |
| IT2a | eva | -.227 | -.102 | -.124 | 20 of 20 |
| IT2a | runs | -.190 | -.078 | -.110 | 20 of 20 |

A, B and fRos left out ([beside.csv](beside.csv)):

| Reading | Units | A | B | No fRos |
|---|---|---|---|---|
| ZL3b | eva | -.313 off | -.205 neither | -.247 off |
| ZL3b | runs | -.276 off | -.160 natural | -.210 neither |
| IT2a | eva | -.240 neither | -.203 neither | -.227 off |
| IT2a | runs | -.203 neither | -.162 natural | -.190 neither |

## Limits

- Syllables on EVA are a formal unit, not a sound.
- The vowel rule was chosen after T932 showed the per-variant vowel sets differing. No b had been computed.

## Run

```
t933_run.py DL REPO results/t933 gate
t933_run.py DL REPO results/t933 score
t933_run.py DL REPO results/t933 beside
```

`uv run --no-project --with numpy`, one process at nice -n 10, one BLAS thread. All CSVs and the verdict are byte-identical on a rerun with `python -I`.
