# T785 per-finding tables

Readings: logged = value in the repo file. Reproduced = the unedited script through its own reader (`unpatched`). As written = the same script with `@ddd;` words kept (`rare`). "Verdict call" applies each finding's own rule to the as-written value. Raw outputs are in `unpatched/`, `rare/`, `unpatched-discard/`, `rare-discard/`.

## Reproduction

| Finding | Producer | Reproduces? |
|---|---|---|
| F084 | T086 | yes, byte-identical |
| F124 | T127 | no with the current reader; yes with the logged-era brace reader (A 4.9/12.3, B 8.1/14.4) |
| F123 | T126 | yes with the logged-era reader; T126 tables identical under both |
| F159 | T157 | yes; T156's printed dict differs at 1e-16 |
| F203 | T201 | yes; T203's label p values differ (.4153 vs .4013, .9315 vs .9240), hash order, not in scope |
| F296 | T294 | yes, byte-identical |
| F371 | T363 | yes, byte-identical |
| F373 | T365 | yes, byte-identical |
| F380 | T373 | yes, byte-identical |
| F415 | T386 | yes, all six scripts, ZL and IT2a, byte-identical |
| F442 | T413f | yes, byte-identical |

## Reader check

Shifted units counted from `t785_heads.py`, against T763's counts.

| Layout | Unit | This run | T763 |
|---|---|---:|---:|
| A | page-first words moved | 11/114 | 11/114 |
| B | page-first words moved | 4/82 | 4/82 |
| A, section H | paragraph-first words moved | 12/179 | 12/179 |

## Findings

| Finding | Value | Logged | Reproduced | As written | Verdict call |
|---|---|---|---|---|---|
| F084 exploratory | gallows share, paragraph starts, A | 82% of 234 | 82% | 83% of 234 | no verdict; B 87%, other starts 8% / 10%, mid-line 14% / 6% unchanged |
| F124 refuted | A, logged-era reader | 4.9% vs 12.3% (0.39x) | 4.9% vs 12.3% | 4.9% vs 12.2% (0.40x) | refuted, unchanged |
| | B, logged-era reader | 8.1% vs 14.4% (0.56x) | 8.1% vs 14.4% | 8.0% vs 14.4% (0.56x) | refuted, unchanged |
| | A, current reader | | 4.7% vs 12.2% (0.39x) | 4.7% vs 12.0% (0.39x) | refuted, unchanged |
| | B, current reader | | 8.3% vs 14.5% (0.58x) | 8.2% vs 14.4% (0.57x) | refuted, unchanged |
| F159 refuted | A splittable vs length-matched | 50.7% vs 63.0% (203) | same | 46.7% vs 61.8% (210) | refuted, beats 0% of draws, unchanged |
| | B | 51.2% vs 77.2% (443) | same | 50.6% vs 77.1% (445) | refuted, unchanged |
| F203 undecided | A one-off share, second words vs mid-line 2+ (length-matched) | 17.1% vs 15.4%, gap 1.7 | same | 19.1% vs 15.8%, gap 3.3 | **A call changes**: gap is over the 3-point bar, so not display spillover. Label undecided stays |
| | B | 17.6% vs 10.6%, gap 7.0 | same | 17.8% vs 10.6%, gap 7.2 | not spillover, unchanged |
| | B other first-line words | 14.6% | same | 14.7% | |
| F296 exploratory | next page, exact / one-edit | 5/225, 25/225 | same | 5/225, 23/225 | no verdict; about twice chance holds (10.2% vs 6.1%) |
| | quire ends | 0/17, 0/17 | same | 0/17, 0/17 | unchanged |
| | random pages | 45/4457, 286/4457 | same | 41/4457, 274/4457 | |
| F371 refuted | top page-first word, A / B | 3% pchor / 4% tchedy | same | 3% pchor / 4% tchedy | refuted, identical output |
| F373 refuted | paragraph-first top, last top | all <= 5%; AH daiin 12% | same | identical table | refuted, identical output |
| F380 refuted | Voynich A+B page / other heads | .046 / .052 (z -0.2) | same | .046 / .052 (z -0.2) | refuted, unchanged |
| | Pliny control | .230 / .021 (z 4.1) | same | .230 / .029 (z 4.0) | gate passes |
| | Dioscorides control | .250 / .081 (z 3.5) | same | .250 / .063 (z 3.8) | gate passes |
| | Macer control | .167 / .067 (z 1.3) | same | .167 / .000 (z 2.8) | |
| | Latin Bible control | .115 / .155 | same | .115 / .148 | gate passes |
| F415 refuted | test 1, core z, ZL / IT2a | 2.4 / 2.2 | same | 2.5 / 2.2 | refuted, unchanged |
| | test 1, D (support needs) | -.141 (+1.31) | same | -.156 (+1.33) | refuted, unchanged |
| | test 1 controls, Pliny core z | 7.3 | same | 7.2 | pass |
| | test 1 controls, planted formula z, ZL | 59.5 / 65.1 / 55.3 | same | 58.7 / 61.4 / 73.1 | pass |
| | test 1 controls, Bible z, ZL core / whole | 2.6 / 0.4 | same | 2.5 / 0.5 | pass (< 3) |
| | test 9, K, ZL (CI; midpoint) | -.006 (-.018 to +.005; +.059) | same | -.006 (-.018 to +.005; +.058) | refuted, unchanged |
| | test 7, mean g, ZL | .01 | same | .01 | refuted, unchanged |
| | test 4, ZL | refuted, whole z -1.3, core 0.0 | same | **control-failed**: Latin Bible whole z 3.8 (gate < 3); Voynich rows not printed | **call changes** on the control gate; post hoc with the gate lifted, Voynich whole z -1.3, core 0.0, refuted |
| | test 4, IT2a | refuted | same | identical | unchanged |
| | exploratory abab, planted at 1% | 40-44, 28-31 | same | ZL 35 and 29; Voynich 5 vs 2.3 (z 1.8) | unchanged |
| | exploratory ab_ends overlap, whole / core | .53 / .57 | same | .53 / .57 | unchanged |
| F442 control-failed | B, ZL, K (p) | -3 (.48) | same | -1 (.49) | control-failed, unchanged |
| | B, IT2a, K (p) | +33 (.68) | same | +33 (.68) | |
| | planted fade p, B | .0002 | same | .0002 | |
| | planted fade p, A | .079 | same | .27 | A still not scorable |
| | unplanted Latin control p, B | .77 | same | .031 | below .05, so the B Latin control now fails on its own |
| | recto / verso B page heads, ZL | .064 / .052 | same | .064 / .052 | unchanged |
| F123 control-failed | A | 0.1% vs 0.5% (0.27x) | same | same | control-failed, unchanged |
| | B | 0.5% vs 0.8% (0.66x) | same | same | |
| | hymns control | 2.1% vs 1.4%, 1.48x, p .159 | same | same | |
