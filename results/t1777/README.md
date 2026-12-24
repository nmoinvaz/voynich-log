# T1777 word-level decode attempt on merged families (#1383)

**Verdict: control-failed.** The solver read 0.0% of a planted Latin, Italian or German text in every seed, against a bar of 40%. The manuscript was not scored. This says nothing about the Voynich text for or against any language.

No key was fitted to any Voynich line, so there are no family-to-word assignments to report.

![Planted recovery against the bar](t1777_gate.svg)

## Deciding values

Share of known-word tokens recovered, words arm, best-objective restart of 8. Pass needs all 3 seeds.

| language | seed 1 | seed 2 | seed 3 | bar | pass |
|---|---:|---:|---:|---:|---|
| Latin | 0.000 | 0.000 | 0.000 | ≥ .40 | no |
| Italian | 0.000 | 0.000 | 0.000 | ≥ .40 | no |
| German | 0.000 | 0.000 | 0.000 | ≥ .40 | no |

The supported and refuted tests were not computed.

## Stems arm (not deciding)

The same gate with each language's words merged by the family rule. It fails too, so it has no Voynich S or held-out result either.

| language | seed 1 | seed 2 | seed 3 | bar | pass |
|---|---:|---:|---:|---:|---|
| Latin | 0.000 | 0.000 | 0.000 | ≥ .40 | no |
| Italian | 0.000 | 0.016 | 0.016 | ≥ .40 | no |
| German | 0.000 | 0.022 | 0.000 | ≥ .40 | no |

Reading the k-th family as the k-th word, with no solve, recovers .10 to .34 (`control.md`). The solver does worse than that.

## Why it failed

The planted key is not the best key under the solver's objective. In the lambda sweep the solver beat it at every setting from 2 to 64, so more search cannot fix this.

| lambda | language | objective, solved | objective, planted key | recovery | to OTHER |
|---:|---|---:|---:|---:|---:|
| 2 | Latin | -9,764 | -25,073 | .000 | 71% |
| 2 | Italian | -15,028 | -22,538 | .003 | 62% |
| 2 | German | -18,209 | -26,831 | .000 | 59% |

One cause is measured (`diag.md`, added after the gate, no solve). The frequency target q is each unit's share of all training tokens. Only the 300 commonest families are keyed, and the tokens left out are mostly OTHER words.

| language (words arm) | OTHER in q | OTHER among keyed tokens under the planted key |
|---|---:|---:|
| Latin | 46.0% | 18.3% |
| Italian | 33.7% | 11.2% |
| German | 30.7% | 13.0% |

The frequency term therefore pushes families onto OTHER that do not belong there. OTHER following OTHER is also a likely bigram, which rewards the same move. Recovery stayed near zero at high lambda, where less goes to OTHER. Whether a matched q alone would pass the gate was not tested.

## The rule's score would not have separated

The power forecast solves a planted text beside Timm, Naibbe and 5 line shuffles (`control.md`; its `V` rows are the planted text, not the Voynich).

| planted language | held-out margin over Timm | over Naibbe | above its 5 shuffles |
|---|---:|---:|---|
| Latin | -0.287 | -0.310 | yes |
| Italian | -0.220 | -0.257 | yes |
| German | -0.271 | -0.320 | yes |

A true planted text scores below both no-plaintext texts in all three languages, and in all three stems runs. "Supported" was out of reach even for a real plaintext.

## Commands

Run from the repo root. `twice.sh` runs a step with `PYTHONHASHSEED` 0 and 1 and compares the `.json` and `.md`.

| command | exit | notes |
|---|---:|---|
| `cargo build --release` in `solver/` | 0 | solver source unchanged, last commit 73d38a1c |
| `sh scripts/t1777_run.sh tune 0` | 0 | run once, `tune.md` |
| `sh scripts/t1777_run.sh sweep 0` | 0 | run once, `sweep.md` |
| `sh scripts/t1777_twice.sh control` | 0 | byte-identical, `control.cmp` 0 |
| `sh scripts/t1777_twice.sh diag` | 0 | byte-identical, `diag.cmp` 0 |
| `python3.14 -B -s scripts/t1777_graph.py` | 0 | `t1777_gate.svg` |
| `scripts/t1777_score.py` | not run | the gate stops the scored part |

The plan was pushed in 202fe537 before any value. The gate result was pushed in 5f9087a2.

## What the plan got wrong

* q was taken over all training tokens while the frequency term counts keyed tokens only. The issue fixes the 300-family cut and the OTHER class; q's definition was the plan's choice.
* The tuning grid could not work. All 18 settings recovered at most .003, so the chosen setting (lambda 2, 20 million moves, temperatures 3 to 0.3) is in effect arbitrary.
* The lambda sweep was added after the tuning values were seen. It used planted development text only and moved no bar.
* The score S rewards a key that collapses onto OTHER, as the forecast shows.

## Other departures

* A one-process diagnostic ran beside the two-process tuning run, so 3 solver processes ran briefly against a limit of 2.
* Tuning and the sweep were not repeated for a byte comparison.
