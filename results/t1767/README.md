# T1767 (#1373): joined prefixes and the word junction

**Verdict: refuted.** Across 78 counted languages the start share F does not predict the junction J (rho +0.022, one-sided p 0.42).

![F against J](t1767.svg)

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Power: simulated sets passing at rank correlation .5 | 991 of 1,000 | at least 970 | pass |
| Null rate: simulated sets passing at rank correlation 0 | 8 of 1,000 | at most 20 | pass |
| N1: J of word-shuffled Latin | +0.0002 | within .005 of 0 | pass |
| P1: J with a planted junction | +0.0798 | at least .03 | pass |
| P2: rise in F with planted prefixes | +0.3385 | at least .05 | pass |
| Spearman rho of F and J, 78 languages | +0.022 | | |
| p, one-sided | 0.4210 | supported below .01, refuted above .05 | refuted |

The counted list and forecast (`gate.md`) and the controls (`control.md`) were committed before any language was scored.

## Not deciding

| Reading | Languages | rho | p |
|---|---:|---:|---:|
| Without the pairs touching the 30 commonest words | 78 | +0.095 | 0.20 |
| End share in place of F | 78 | -0.184 | 0.95 |
| T402's tokenizer | 78 | +0.113 | 0.16 |
| `Vietnamese-tok` added | 79 | +0.035 | 0.38 |
| Words end only at spaces and full stops (added after the score) | 78 | -0.031 | 0.60 |

## The Voynich

| Text | J | J without top 30 | F | End share | Counted languages with higher J | with higher F |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | +0.198 | +0.149 | 0.913 | 0.505 | 4 | 0 |
| IT2a | +0.182 | +0.136 | 0.911 | 0.507 | 4 | 0 |
| ZL3b A | +0.139 | +0.110 | 0.857 | 0.490 | 14 | 0 |
| ZL3b B | +0.250 | +0.191 | 0.898 | 0.428 | 2 | 0 |
| IT2a A | +0.114 | +0.114 | 0.881 | 0.503 | 19 | 0 |
| IT2a B | +0.234 | +0.180 | 0.891 | 0.422 | 3 | 0 |

Languages with J above the Voynich's pooled value, both transcriptions:

| Language | J (plan) | J (spaces reading) |
|---|---:|---:|
| Malagasy | +0.263 | +0.116 (no longer above) |
| Tagalog | +0.261 | +0.249 |
| Q'eqchi' | +0.246 | +0.249 |
| Cebuano | +0.207 | +0.206 |

Coptic-NT (J +0.161, F 0.553) and Latin (J +0.030, F 0.113) are close to the exploratory +.165 and +.028.

## What the plan got wrong or left weak

- **F is not a clean measure of joined prefixes.** Vietnamese reads 0.70 (0.50 with words cut at spaces) without joining grammar to the front. Short, densely packed words raise F by chance. The refutation is of F as the predictor.
- Languages that do join grammar to the front still read low. This was noticed after the score and is not a test.

  | Language | J | F |
  |---|---:|---:|
  | Zulu-NT | +0.025 | 0.46 |
  | Shona | +0.040 | 0.53 |
  | Xhosa | +0.041 | 0.49 |
  | Syriac-NT | +0.055 | 0.61 |
  | Arabic | +0.059 | 0.53 |
  | Hebrew | +0.077 | 0.67 |

- **Splitting at apostrophes and hyphens** was listed as a limit. It matters more than expected: it more than doubles Malagasy's J and lifts French from +0.089 to +0.162. `posthoc.md` lists every text that moves by .02 or more. The verdict is the same either way.
- **The selection has two readings.** T402 kept `Vietnamese-tok`, T392 does not. Both give refuted.

## A bug in the earlier tokenizer

`bible_u` (`scripts/t227_228.py`), used by T392 and T402, ends a word at every combining mark. That cuts words inside and raises J:

| Text | J, marks kept inside words | J, `bible_u` |
|---|---:|---:|
| Camsa-NT | +0.081 | +0.237 |
| Kabyle-NT | +0.170 | +0.274 |
| Barasana-NT | +0.171 | +0.259 |
| Cabecar-NT | +0.055 | +0.107 |
| Lukpa-NT | +0.063 | +0.102 |

Whether it changes any earlier finding was not checked. T402's end-lock values for these texts are the obvious place to look.

## Commands

| Command | `PYTHONHASHSEED` | Exit |
|---|---:|---:|
| `sh scripts/t1767_run.sh gate results/t1767` | 0 | 0 |
| `sh scripts/t1767_run.sh control results/t1767` | 0 | 0 |
| `sh scripts/t1767_twice.sh results/t1767 <scratch>` (score, plus a full second run) | 0 and 1 | 0 |
| `cmp` of `gate.md`, `control.md`, `score.md`, `score.json` between the runs | | 0 |
| `sh scripts/t1767_posthoc.sh results/t1767 <scratch>` (two runs and `cmp`) | 0 and 1 | 0 |
| `python3.14 -B -s scripts/t1767_plot.py results/t1767 > results/t1767/plot.txt` | | 0 |

The code iterates no set in an order-dependent way, so two hash seeds were run rather than five. Python 3.14.10, standard library only, at most 2 processes at `nice -n 10`.
