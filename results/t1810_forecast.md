# T1810 forecast: held-out decoding with the Gibbs decipherer

A build task with no verdict. Only the T580 tune cipher and two decoys were solved. No benchmark target and no manuscript
text was read. Runs, seeds and decoys were fixed in [t1810/plan.md](t1810/plan.md) before any run.

Solver: `gibbs_t1801/` unchanged, round 2's schedule and moves. Every restart's letters recovered, split match and joint
per unit is a row of [t1810/runs.jsonl](t1810/runs.jsonl). Commands and exit codes: [t1810/README.md](t1810/README.md).

Command: `scripts/t1810_run.sh report <work>`, exit 0, after the `controls`, `rates` and `rest` phases, each exit 0.

**In short.** The gate passes on both tune ciphers at R = 47. The noisy copy is much harder than the clean one. Its
successful restarts score below the shuffled decoy's best restart in joint per unit, so that statistic cannot certify a
reading of a noisy text.

![Letters recovered against joint per unit, beside each decoy's best restart](t1810/restarts.svg)

## Success rate per restart

Success is at least .5 of letters recovered. Intervals are 95% Clopper-Pearson.

| Arm | Cipher | Restarts | Successes | Share | Interval | Read at .85 or more |
|---|---|---:|---:|---:|---|---:|
| clean | tune, 23,000 words | 48 | 20 | .417 | .276 to .568 | 18 |
| noisy | noisy copy | 48 | 3 | .063 | .013 to .172 | 0 |
| small | tune, first 10,832 words | 24 | 11 | .458 | .256 to .672 | 11 |
| domain | tune, domain letter model | 24 | 3 | .125 | .027 to .324 | 2 |

Successes, restarts and the highest-joint state's letters recovered, per solver seed:

| Arm | Seed 0 | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|---|
| clean, of 12 | 3, .907 | 9, .907 | 3, .907 | 5, .906 |
| noisy, of 12 | 1, .733 | 1, .730 | 1, .672 | 0, .302 |
| small, of 8 | 2, .890 | 3, .886 | 6, .888 | |
| domain, of 8 | 1, .816 | 1, .881 | 1, .886 | |

* A successful clean restart recovers .836 to .908 of letters, split match .915 to .956.
* A successful noisy restart recovers .672 to .733, split match .778 to .810.
* T1801 saw 1 success in 12 on the clean cipher at the same schedule. At a rate of .417, 1 or fewer of 12 has
  probability .015. P1 replays T1801's kept state byte for byte, so the solver and the problem are the same.
* The domain letter model (1.05 million letters) succeeds less often than the Bible model (2.71 million) here. The
  intervals overlap.

## Gate dry run

p_low is .063, from the noisy copy. R = 47. Each gate ran 47 restarts at seeds
`sha256("1810-gate_{clean,noisy}-0-{restart}")`, restarts 0 to 46. The held-out task reuses them.

| Cipher | Successes | Highest-joint restart | Letters recovered | Split match | Gate |
|---|---:|---:|---:|---:|---|
| clean | 23 of 47 | 37 | .906 | .955 | passed |
| noisy | 1 of 47 | 27 | .651 | .753 | passed |

The noisy gate passed on its only success. R is probably too small for the noisy copy:

| Reading of the noisy rate | Rate | R for 95% | Chance 47 restarts hold a success |
|---|---:|---:|---:|
| The plan's rule: the noisy arm alone | .063 | 47 | .95 |
| Noisy arm and gate pooled (post hoc, 4 of 95) | .042 | 70 | .87 |
| Gate alone (post hoc, 1 of 47) | .021 | 140 | .64 |
| Lower end of the noisy interval | .013 | 228 | .46 |

Cost: a restart took 2 to 5 minutes on a shared, loaded machine (median 227 s on the noisy copy). 47 restarts at 4
processes is about 45 minutes per cipher.

## Strongest competitor

Highest joint per unit of each arm. A higher value is a better fit.

| Arm | Plaintext | Joint per unit | Joint per word | Letter model per unit |
|---|---|---:|---:|---:|
| clean | yes | -4.648 | -6.914 | -2.225 |
| shuffle: units shuffled within lines | no | -5.820 | -8.330 | -2.656 |
| small | yes | -4.808 | -7.203 | -2.210 |
| timm: generator text | no | -5.578 | -8.356 | -2.528 |
| noisy | yes | -5.809 | -8.656 | -2.344 |

| Comparison | Margin in joint per unit |
|---|---:|
| clean over shuffle, best against best | 1.172 |
| small over timm, best against best | .770 |
| Margin needed: lowest successful clean or noisy restart minus shuffle's best | **-.191** |

**The margin needed is below zero: joint per unit does not separate a reading from a decoy.** The plan names this as the
finding.

* On the clean cipher it does separate. Its lowest success is -4.874, .946 above the shuffle's best.
* On the noisy copy it does not. Its successes run from -6.073 to -5.809, and the shuffle's best is -5.820.
* The shuffle is made from the clean cipher, so it matches the noisy copy's units but not its words. No shuffled copy of
  the noisy cipher was run.

So a manuscript reading cannot be accepted on its joint per unit against these decoys. A held-out task needs a decoy
made from the same noisy text, or another statistic.

Post hoc, deciding nothing: the letter model's log probability per unit does separate here. Over the Bible-model arms,
every success is at least -2.388 and every other restart, decoys included, is at most -2.500. A later task would have to
fix such a bar before its run.

## Weakest effect

At R = 47, 1 - .05^(1/47) = **.062**. A target whose success rate per restart is below .062 is missed more than 1 time in
20. The noisy arm's own estimate, .063, sits at that edge, and its pooled estimate, .042, is below it.

A failed run at R = 47 therefore does not show that a noisy cipher of this kind is unreadable.

## Limits

* One tune cipher. The rates say nothing about another cipher's tables or plaintext.
* The noisy copy joins words. A joined word of three or more true units cannot be split right.
* Joint per unit depends on a text's glyph set and word lengths, not only on whether it has a plaintext.
