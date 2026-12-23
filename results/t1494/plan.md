# T1494 · Direction of the vertical echo

Base c0b93699920c74ea372961040425d3b98f8d0934. I did not write
T371. Before this plan use only #1097, results/t371/, tasks.csv:372
and findings.csv:382. Push the plan before counting. Commit toy
checks before scoring and a blind pass before reading original code
or dependencies. This is a page layout comparison only.

## Targets

Freeze both reports below. Their logs repeat the tables and give the
same pooled and control z values. Treat those as repeats of one test.
Take all T331 generator B seed 7 cells as printed. Check their gates
but make no claim to have regenerated that text.

### ZL3b

| Text | Pairs | Same first glyph | O/E | Excess | z | Lower word bend | z | Upper word bend | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A+B | 19984 | 3574 | 1.10 | +319 | 6.9 | +0.027 | 2.2 | -0.008 | -0.7 |
| Voynich A | 5142 | 832 | 1.07 | +55 | 2.6 | +0.050 | 1.9 | -0.012 | -0.5 |
| Voynich B | 14842 | 2742 | 1.11 | +265 | 6.4 | +0.014 | 1.0 | +0.002 | 0.2 |
| Latin Bible in the Voynich's lines, plain | 19984 | 1495 | 1.03 | +47 | 1.4 | +0.024 | 1.4 | -0.008 | -0.5 |
| Latin Bible in the Voynich's lines, perseveration | 19984 | 1859 | 1.25 | +368 | 10.7 | +0.474 | 18.1 | -0.011 | -0.6 |
| Latin Bible in the Voynich's lines, both directions | 19984 | 1849 | 1.24 | +363 | 10.9 | +0.295 | 11.6 | +0.208 | 8.9 |
| T331 generator B, seed 7, plain | 16277 | 2410 | 1.02 | +39 | 1.2 | -0.002 | -0.1 | -0.017 | -1.4 |
| T331 generator B, seed 7, perseveration | 16277 | 2680 | 1.08 | +200 | 5.7 | +0.141 | 8.6 | -0.016 | -1.1 |
| T331 generator B, seed 7, both directions | 16277 | 2668 | 1.09 | +213 | 6.1 | +0.072 | 4.7 | +0.063 | 4.0 |

Exclusive classes, with observed count, O/E, excess and z

| Text | Exact word | One edit | First glyph only |
|---|---|---|---|
| Voynich A+B | 236 (1.44, +72, z 6.2) | 806 (1.21, +137, z 6.0) | 2863 (1.06, +160, z 3.8) |
| Voynich A | 50 (1.23, +9, z 1.8) | 184 (1.06, +11, z 0.9) | 684 (1.05, +32, z 1.7) |
| Voynich B | 186 (1.51, +63, z 5.8) | 622 (1.25, +125, z 6.1) | 2179 (1.06, +129, z 3.4) |
| Latin Bible in the Voynich's lines, plain | 159 (1.19, +25, z 2.3) | 95 (0.95, -5, z -0.6) | 1263 (1.02, +26, z 0.8) |
| Latin Bible in the Voynich's lines, perseveration | 158 (1.22, +28, z 2.8) | 96 (0.93, -7, z -0.7) | 1628 (1.27, +343, z 10.8) |
| Latin Bible in the Voynich's lines, both directions | 156 (1.20, +26, z 2.6) | 104 (1.00, -0, z -0.0) | 1614 (1.26, +334, z 10.6) |
| T331 generator B, seed 7, plain | 60 (0.97, -2, z -0.3) | 227 (0.94, -14, z -1.1) | 2207 (1.02, +39, z 1.2) |
| T331 generator B, seed 7, perseveration | 61 (1.00, -0, z -0.0) | 232 (0.96, -10, z -0.8) | 2470 (1.09, +195, z 5.7) |
| T331 generator B, seed 7, both directions | 58 (0.97, -2, z -0.3) | 234 (0.96, -9, z -0.7) | 2461 (1.09, +208, z 6.2) |

### IT2a

| Text | Pairs | Same first glyph | O/E | Excess | z | Lower word bend | z | Upper word bend | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A+B | 19328 | 3561 | 1.10 | +337 | 7.4 | +0.002 | 0.1 | -0.026 | -2.1 |
| Voynich A | 4665 | 784 | 1.08 | +56 | 2.8 | +0.066 | 2.6 | -0.029 | -1.2 |
| Voynich B | 14663 | 2777 | 1.11 | +281 | 7.0 | -0.018 | -1.3 | -0.013 | -1.0 |
| Latin Bible in the Voynich's lines, plain | 19328 | 1443 | 1.03 | +44 | 1.3 | -0.024 | -1.5 | -0.015 | -1.0 |
| Latin Bible in the Voynich's lines, perseveration | 19328 | 1815 | 1.26 | +373 | 11.4 | +0.446 | 18.0 | -0.016 | -0.8 |
| Latin Bible in the Voynich's lines, both directions | 19328 | 1786 | 1.24 | +342 | 10.0 | +0.190 | 8.4 | +0.195 | 8.6 |
| T331 generator B, seed 7, plain | 16277 | 2410 | 1.02 | +38 | 1.1 | -0.001 | -0.1 | -0.018 | -1.4 |
| T331 generator B, seed 7, perseveration | 16277 | 2687 | 1.09 | +216 | 6.2 | +0.150 | 9.1 | -0.023 | -1.7 |
| T331 generator B, seed 7, both directions | 16277 | 2701 | 1.09 | +230 | 6.4 | +0.072 | 4.6 | +0.063 | 4.2 |

Exclusive classes, with observed count, O/E, excess and z

| Text | Exact word | One edit | First glyph only |
|---|---|---|---|
| Voynich A+B | 227 (1.37, +62, z 5.1) | 786 (1.22, +141, z 6.1) | 2873 (1.07, +192, z 4.6) |
| Voynich A | 50 (1.19, +8, z 1.5) | 167 (1.06, +9, z 0.8) | 645 (1.06, +37, z 1.9) |
| Voynich B | 177 (1.44, +54, z 5.3) | 619 (1.27, +132, z 6.4) | 2228 (1.07, +154, z 4.2) |
| Latin Bible in the Voynich's lines, plain | 158 (1.15, +20, z 1.9) | 95 (1.02, +2, z 0.2) | 1218 (1.02, +23, z 0.7) |
| Latin Bible in the Voynich's lines, perseveration | 159 (1.19, +25, z 2.5) | 100 (1.04, +4, z 0.4) | 1583 (1.27, +341, z 11.2) |
| Latin Bible in the Voynich's lines, both directions | 158 (1.19, +25, z 2.4) | 102 (1.04, +4, z 0.4) | 1554 (1.25, +310, z 9.8) |
| T331 generator B, seed 7, plain | 60 (0.97, -2, z -0.3) | 227 (0.94, -14, z -1.1) | 2207 (1.02, +39, z 1.2) |
| T331 generator B, seed 7, perseveration | 64 (1.03, +2, z 0.2) | 226 (0.94, -14, z -1.1) | 2475 (1.09, +210, z 6.2) |
| T331 generator B, seed 7, both directions | 61 (1.00, +0, z 0.0) | 234 (0.96, -9, z -0.7) | 2489 (1.10, +222, z 6.5) |

### Rates and repeated F381 claims

| Claim | Target |
|---|---|
| ZL calibration | 319 / 16729, .0191 |
| IT calibration in its report | .0209 |
| ZL pooled O/E, excess, z | 1.10, +319, 6.9 |
| ZL lower and upper | +.027 (2.2), −.008 (−.7) |
| IT lower and upper | +.002 (.1), −.026 (−2.1) |
| Perseveration lower range over ZL controls | 8.6 to 18 |
| ZL B exact | 186, 1.51, +63 |
| ZL B one edit | 622, 1.25, +125 |
| ZL B first only | 2179, 1.06, +129 |
| Null draws per report | 1000 |

Use .0191 for the requested Latin injections. Check IT's own rate
and its reported controls separately. After review use the actual
calibration precision to reproduce each report and show the literal
.0191 comparison too if different. The old .0177 in F381 is a
superseded value. The 20-draw smoke run is historical context.

## Blind reconstruction

* Read DATA/ivtff/ZL3b-n.txt and DATA/ivtff/IT2a-n.txt. Use
  numbered paragraph loci, header language A or B, first bracket
  choices, retained brace contents, lower-case words with dot or
  comma boundaries and compound glyphs cth, ckh, cph, cfh, ch,
  sh. Cut runs at page or paragraph breaks and skip drawing-gap
  lines without bridging. Use adjacent lines and pair equal
  word indices after the first word through the shorter line.
* For shared first glyphs compare the mean centered natural log
  probability of the first glyph given the rest in observed and
  shuffled pairs. Provisionally use add-one smoothing, fit per
  corpus, center by observed first glyph, and take null minus
  observed on each side. Compute exact, one insertion, deletion
  or substitution, then first-only as disjoint classes over all
  pairs. One edit need not preserve the first glyph.
* The reports name T357 without specifying the permutation.
  Provisionally shuffle noninitial words within each line for
  1000 draws, seed 1494. Recompute match counts and bend means
  per draw. Use observed over null mean, observed minus null
  mean and standardized excess, reversing sign for bends.
* Fill line capacities from the supplied Latin Bible in order,
  lowercasing alphabetic words. In the plain case leave unchanged.
  Otherwise copy the upper initial to the lower with the stated
  probability per pair, splitting direction equally for two-way.
  Use seed 1494. Check controls before interpreting the manuscript.
  Review all missing choices after the blind commit.

## Deciding rows and tolerances

The pooled manuscript rows in both readings, calibrated rates,
Latin main rows, printed-generator gates, the pooled F381 repeats,
control decisions and calls decide. Separate A and B rows and all
exclusive classes are checked descriptively. Generator cells are
carried and excluded from the numerical verdict. The ZL call is
primary. Check IT as a separate corroboration.

Require exact pair counts, deterministic matches, class counts,
settings and rule thresholds. For each draw-based measure add
4 hypot(SE_target, SE_own) to half the last unit. Half units are
.5 for integers, .05 for z, .005 for O/E, .0005 for bends and
.00005 for rates. Repeated coarser printings use their own unit.
Use each actual draw count after review, setting SE_target to
SE_own times sqrt(n_own/n_target) where unreported. Use the
delete-one-draw jackknife of the reported function of null
moments for O/E, excess, calibration, bends and z. For a simple
null mean this is the sample SD divided by sqrt(n). Conditional
on the fixed placement and injected text, check realized counts
exactly and report exact rounded agreement too. For a directly
sampled share use sqrt(p(1-p)/n). If either rate is zero, one or
1/(n+1), use (hits_target + hits_own + 1)/(n_target + n_own + 2)
in both share SEs. Apply the z tolerance to any threshold crossed
by sampling noise, flagging the raw outcomes separately. Where
order matters, run hash seeds 0–4, show the range and judge by
distance to the range. If the historical loader alone fits, judge
under it and report the committed one alongside.

All gates are one-sided. Each plain control needs both z below 2.
Perseveration needs lower at least 3 and upper below 2. Two-way
needs both at least 2. Otherwise mark control-failed. With passing
controls, support glancing up if lower is at least 3 and upper
below 2, refute if both are at least 2 or upper is at least 3,
abstain if both are below 2, otherwise remain undecided. Expect
undecided for ZL and abstention for IT.

Recount supported if every deciding value agrees under reviewed
conventions and gates and calls follow. Refuted on a deciding
failure with a concrete case. Undecided if a required check cannot
run. Record unstated steps and effects. Require standard library,
at most two processes, niceness 10, verification exit zero, mutation
exit one and byte-identical reruns.
