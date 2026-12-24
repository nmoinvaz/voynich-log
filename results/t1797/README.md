# T1797: Do neighboring recipe pages share paragraph openings?

**Undecided.** Heads of neighboring recipe pages match more often than pages at random distance (p .023
ZL3b, .012 IT2a), but not at the supported bar of .005. Against the line-2 placebo, p_D is .092 and .055
(bar .01). Neither reading is refuted either.

This measures order only. No head is decoded.

![Gaps against page-order shuffles](t1797_gap.svg)

## Deciding values

| Reading | Value | Observed | p | Supported bar | Refuted bar | Reads |
|---|---|---:|---:|---|---|---|
| ZL3b | heads' gap | +.0219 | .0230 | p <= .005 | p > .05 | undecided |
| ZL3b | D (heads less placebo) | +.0169 | .0924 | p_D <= .01 | p_D > .05 | |
| IT2a | heads' gap | +.0213 | .0120 | p <= .005 | p > .05 | undecided |
| IT2a | D (heads less placebo) | +.0174 | .0545 | p_D <= .01 | p_D > .05 | |

The placebo gap is +.0050 (ZL3b) and +.0039 (IT2a). Each p comes from 100,000 page shuffles. IT2a's p_D sits
near .05, but that reading cannot be refuted anyway, since its p is .012.

The manuscript's counts match T889's: 292 and 298 heads, 292 and 291 openers, 42 and 41 adjacent head
matches, 21 and 21 opener matches.

## Gate (committed in da0840eb, before any manuscript key)

| Arm, ZL3b layout, generated keys | Seeds | Supported | Bar | Gap range | D range |
|---|---|---:|---|---|---|
| Sorted list | 100 to 104 | 5 of 5 | 5 of 5 | +.025 to +.040 | +.026 to +.042 |
| Page habit .5 | 100 to 104 | 0 of 5 | 0 of 10 together | -.005 to +.003 | -.008 to +.005 |
| Generator | 20 to 24 | 0 of 5 | (with page habit) | -.004 to +.006 | -.012 to +.008 |

All ten negative runs read refuted.

## Beside, not deciding

**Within page.** Shuffling paragraph order inside each page keeps each page's mix of heads.

| Reading | Heads: observed / expected | p | Openers: observed / expected | p_D |
|---|---|---:|---|---:|
| ZL3b | 39 / 36.5 | .33 | 18 / 20.3 | .23 |
| IT2a | 38 / 34.3 | .24 | 18 / 19.8 | .17 |

T889 counted 42 and 41 matches against 25.3 and 24.4 expected. Most of that excess comes from pages having
different head mixes. A sorted list and a page habit both do that, and the forecast showed this statistic
cannot see a sorted list.

**By page distance.**

| Reading | Distance | Heads' gap | p | Placebo gap | D | p_D |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 1 | +.0219 | .023 | +.0050 | +.0169 | .092 |
| ZL3b | 2 | +.0174 | .062 | +.0005 | +.0168 | .100 |
| ZL3b | 3 | -.0002 | .49 | -.0076 | +.0074 | .28 |
| ZL3b | 4 | +.0093 | .21 | -.0093 | +.0186 | .091 |
| IT2a | 1 | +.0213 | .012 | +.0039 | +.0174 | .055 |
| IT2a | 2 | +.0176 | .035 | -.0002 | +.0178 | .057 |
| IT2a | 3 | -.0015 | .54 | -.0052 | +.0037 | .36 |
| IT2a | 4 | +.0140 | .089 | -.0042 | +.0182 | .064 |

**Shared head keys** per neighboring pair are in `pairs.csv`. `che` is shared by 16 of 24 pairs and `ol` by
14, in both readings.

**Herbal A**, 95 pages:

| Reading | Heads used | Heads' gap | Placebo gap | D | p | p_D |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | all paragraphs | -.0031 | +.0242 | -.0274 | .58 | .91 |
| ZL3b | first paragraph | +.0299 | +.0143 | +.0156 | .12 | .36 |
| IT2a | all paragraphs | -.0120 | +.0127 | -.0247 | .80 | .89 |
| IT2a | first paragraph | -.0088 | +.0143 | -.0232 | .71 | .81 |

## What the rule got wrong

- **Generator seeds.** At seeds 100 to 104 the forecast's generator arm starts at line 5,820 of a
  3,000-line text and raises IndexError. Amended on #1405, before any manuscript key, to seeds 20 to 24.
- **Unseeded keys.** `alpha_page_forecast.py` does not seed `random` before Naibbe encoding, and 3,454 of
  4,134 pool keys differ between two encodings. Its sorted-list and page-habit rows therefore do not
  reproduce exactly from its stated command. The amendment seeds it with `random.seed("1797")`.
- **Libraries.** The rule says standard library only, but both imported scripts need numpy, and the encoder
  needs pandas.

## Caveats

- A list less than about 75% sorted mostly reads undecided or refuted in the forecast, so this result does
  not rule out a partly sorted list.
- Pages follow the present binding. A misbound bifolio breaks neighbors.
- The 25 pages include f58r and f58v, so f58v neighbors f103r. f108v neighbors f111r.

## Run

| Command | Exit |
|---|---|
| `scripts/t1797_run.sh gate <scratch>` (`PYTHONHASHSEED` 0 and 1, then `cmp`) | 0, 0, compare 0 |
| `scripts/t1797_run.sh run <scratch>` (the same) | 0, 0, compare 0 |
| `python3.14 -B scripts/t1797_graph.py` | 0 |

One process at nice 10 on an Apple M5 Pro. `git diff 2e21ecc6` is empty for `scripts/t889_order.py` and
`scripts/alpha_page_forecast.py`.

Files: `plan.md`, `gate.csv`, `gate_summary.csv`, `gate.log`, `verdict.csv`, `result.csv`, `within.csv`,
`distance.csv`, `pairs.csv`, `herbal_a.csv`, `null.csv`, `run.log`, `t1797_gap.svg`.
