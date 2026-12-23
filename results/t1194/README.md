# T1194: does T835 reproduce on a replay of its own scripts?

**Supported.** 199 JSON values and 53 numbers printed in F928 and T835's README were
compared, with 0 mismatches. The four JSON files and the graph are byte-identical to T835's.

The replay was full, not a subset. It confirms T835's numbers, including its failed gate. It says
nothing new about the manuscript: T835 counted no real same-line pairs, and neither did this run.

## Commands

Run from the worktree root on the macmini, with the plan committed first (a98203ca). Python 3.14.10,
numpy 2.5.5.

| Command | Exit |
|---|---:|
| `scripts/t1194_run.sh fixture gate` | fixture 0, gate 0 |
| `scripts/t1194_run.sh placebo score chance graph` | placebo 0, score 1, chance 0, graph 0 |
| `python3.14 -I -B scripts/t1194_compare.py` | 0 |

`score` exits 1 by design. It stops with "the gate has not passed" before it reads the text, as T835's
README says. No `score.json` exists in either folder.

## Changes around the old scripts

| File | What it does |
|---|---|
| scripts/t1194_run.py | sets `WORKERS = 1` (was 3), so two processes run |
| scripts/t1194_run.sh | takes the place of `t835_run.sh`: writes to `replay/`, logs exit codes |
| scripts/t1194_graph.py | `t835_graph.py` with its output path changed |
| scripts/t1194_compare.py | writes this file |

No replayed file is over 100 kB. No solver is called and no drift value is computed.

## Files

| File | Bytes | sha256, first 12 | cmp with results/t835 |
|---|---:|---|---|
| fixture.json | 1,384 | f3c7dec16404 | identical |
| gate.json | 2,502 | 1b5094a0d082 | identical |
| placebo.json | 630 | 9b416c4e9e2a | identical |
| chance.json | 559 | 1190c3ea13eb | identical |
| t835.svg | 8,408 | 77cc13eba70b | identical |

## Numbers printed in F928 and T835's README

| Source | Number | Printed | Replay | Match |
|---|---|---:|---:|---|
| F928 / README | ZL clump plant supported | 18 of 20 | 18 of 20 | yes |
| F928 / README | ZL unplanted supported | 1 of 200 | 1 of 200 | yes |
| F928 / README | ZL once-only words | 2,913 | 2,913 | yes |
| F928 / README | ZL B words | 23,128 | 23,128 | yes |
| F928 / README | ZL once-only that can move | 2,280 | 2,280 | yes |
| F928 / README | ZL once-only that do not split | 1,465 | 1,465 | yes |
| F928 / README | ZL chance supported per 1,000 | 2.0 | 2.0 | yes |
| F928 / README | ZL chance mean X | 1,610 | 1,610 | yes |
| F928 / README | ZL placebo R | +4.2% | +4.2% | yes |
| F928 / README | ZL placebo p | .018 | .018 | yes |
| F928 / README | ZL clump arm mean R | +10.0% | +10.0% | yes |
| F928 / README | ZL unplanted mean R | +0.1% | +0.1% | yes |
| F928 / README | ZL length arm mean R | +0.4% | +0.4% | yes |
| F928 / README | ZL unplanted with p ≤ .005 | 2 | 2 | yes |
| F928 / README | ZL length variance between lines, shuffled | .16 | .16 | yes |
| F928 / README | ZL chance supported per copy | 0.20% | 0.20% | yes |
| F928 / README | ZL expected in 200 copies | 0.40 | 0.40 | yes |
| F928 / README | ZL chance of 1 or more in 200 | 33% | 33% | yes |
| F928 / README | ZL placebo X | 2,765 | 2,765 | yes |
| F928 / README | ZL placebo shuffle mean | 2,654.7 | 2,654.7 | yes |
| F928 / README | ZL length arm supported | 0 of 20 | 0 of 20 | yes |
| README | ZL length variance between lines, planted | .69 | .69 | yes |
| F928 | ZL chance sd of X | 28 | 28 | yes |
| F928 / README | IT2a clump plant supported | 20 of 20 | 20 of 20 | yes |
| F928 / README | IT2a unplanted supported | 0 of 200 | 0 of 200 | yes |
| F928 / README | IT2a once-only words | 2,855 | 2,855 | yes |
| F928 / README | IT2a B words | 22,797 | 22,797 | yes |
| F928 / README | IT2a once-only that can move | 2,294 | 2,294 | yes |
| F928 / README | IT2a once-only that do not split | 1,585 | 1,585 | yes |
| F928 / README | IT2a chance supported per 1,000 | 2.5 | 2.5 | yes |
| F928 / README | IT2a chance mean X | 1,584 | 1,584 | yes |
| F928 / README | IT2a placebo R | +3.0% | +3.0% | yes |
| F928 / README | IT2a placebo p | .050 | .050 | yes |
| F928 / README | IT2a clump arm mean R | +10.2% | +10.2% | yes |
| F928 / README | IT2a unplanted mean R | -0.1% | -0.1% | yes |
| F928 / README | IT2a length arm mean R | +0.7% | +0.7% | yes |
| F928 / README | IT2a unplanted with p ≤ .005 | 0 | 0 | yes |
| F928 / README | IT2a length variance between lines, shuffled | .17 | .17 | yes |
| F928 / README | IT2a chance supported per copy | 0.25% | 0.25% | yes |
| F928 / README | IT2a expected in 200 copies | 0.50 | 0.50 | yes |
| F928 / README | IT2a chance of 1 or more in 200 | 39% | 39% | yes |
| F928 / README | IT2a placebo X | 2,628 | 2,628 | yes |
| F928 / README | IT2a placebo shuffle mean | 2,551.4 | 2,551.4 | yes |
| F928 / README | IT2a length arm supported | 0 of 20 | 0 of 20 | yes |
| README | IT2a length variance between lines, planted | .69 | .69 | yes |
| F928 | IT2a chance sd of X | 28 | 28 | yes |
| F928 | planted share | 6% | 6% | yes |
| F928 / README | chance the plain arm fails | 59% | 59% | yes |
| README | chance shuffles | 200,000 | 200,000 | yes |
| README | hand page X, Xu, one-edit | 4, 3, 2 | 4, 3, 2 | yes |
| README | made-up verdicts | supported, refuted, refuted, undecided | supported, refuted, refuted, undecided | yes |
| F928 | gate passes | False | False | yes |
| README | placebo quiet | True | True | yes |

## fixture.json

| Key | T835 | Replay | Match |
|---|---:|---:|---|
| hand / X | 4 | 4 | yes |
| hand / E | 5.2 | 5.2 | yes |
| hand / SD | 0.7483314773547882 | 0.7483314773547882 | yes |
| hand / R | -0.23076923076923084 | -0.23076923076923084 | yes |
| hand / p | 1.0 | 1.0 | yes |
| hand / Xu | 3 | 3 | yes |
| hand / Eu | 4.2 | 4.2 | yes |
| hand / Ru | -0.2857142857142857 | -0.2857142857142857 | yes |
| hand / pu | 1.0 | 1.0 | yes |
| hand / X1 | 2 | 2 | yes |
| hand / E1 | 0.8 | 0.8 | yes |
| hand / R1 | 1.5 | 1.5 | yes |
| hand / p1 | 0.23809523809523808 | 0.23809523809523808 | yes |
| clumps / X | 614 | 614 | yes |
| clumps / E | 177.4854854854855 | 177.4854854854855 | yes |
| clumps / SD | 11.408404412132763 | 11.408404412132763 | yes |
| clumps / R | 2.459437814424617 | 2.459437814424617 | yes |
| clumps / p | 0.001 | 0.001 | yes |
| clumps / Xu | 614 | 614 | yes |
| clumps / Eu | 177.4854854854855 | 177.4854854854855 | yes |
| clumps / Ru | 2.459437814424617 | 2.459437814424617 | yes |
| clumps / pu | 0.001 | 0.001 | yes |
| clumps / X1 | 1 | 1 | yes |
| clumps / E1 | 0.1841841841841842 | 0.1841841841841842 | yes |
| clumps / R1 | 4.429347826086956 | 4.429347826086956 | yes |
| clumps / p1 | 0.167 | 0.167 | yes |
| clumps / verdict | "supported" | "supported" | yes |
| nothing / X | 267 | 267 | yes |
| nothing / E | 287.39639639639637 | 287.39639639639637 | yes |
| nothing / SD | 14.667384197129808 | 14.667384197129808 | yes |
| nothing / R | -0.07096956208269323 | -0.07096956208269323 | yes |
| nothing / p | 0.919 | 0.919 | yes |
| nothing / Xu | 267 | 267 | yes |
| nothing / Eu | 287.39639639639637 | 287.39639639639637 | yes |
| nothing / Ru | -0.07096956208269323 | -0.07096956208269323 | yes |
| nothing / pu | 0.919 | 0.919 | yes |
| nothing / X1 | 0 | 0 | yes |
| nothing / E1 | 0.0 | 0.0 | yes |
| nothing / R1 | 0.0 | 0.0 | yes |
| nothing / p1 | 1.0 | 1.0 | yes |
| nothing / verdict | "refuted" | "refuted" | yes |
| adjacent / X | 0 | 0 | yes |
| adjacent / E | 74.63263263263264 | 74.63263263263264 | yes |
| adjacent / SD | 7.894840383494592 | 7.894840383494592 | yes |
| adjacent / R | -1.0 | -1.0 | yes |
| adjacent / p | 1.0 | 1.0 | yes |
| adjacent / Xu | 0 | 0 | yes |
| adjacent / Eu | 74.63263263263264 | 74.63263263263264 | yes |
| adjacent / Ru | -1.0 | -1.0 | yes |
| adjacent / pu | 1.0 | 1.0 | yes |
| adjacent / X1 | 0 | 0 | yes |
| adjacent / E1 | 0.0 | 0.0 | yes |
| adjacent / R1 | 0.0 | 0.0 | yes |
| adjacent / p1 | 1.0 | 1.0 | yes |
| adjacent / verdict | "refuted" | "refuted" | yes |
| split clumps / X | 629 | 629 | yes |
| split clumps / E | 351.94894894894895 | 351.94894894894895 | yes |
| split clumps / SD | 15.007185345973602 | 15.007185345973602 | yes |
| split clumps / R | 0.7871910169881995 | 0.7871910169881995 | yes |
| split clumps / p | 0.001 | 0.001 | yes |
| split clumps / Xu | 0 | 0 | yes |
| split clumps / Eu | 31.3013013013013 | 31.3013013013013 | yes |
| split clumps / Ru | -1.0 | -1.0 | yes |
| split clumps / pu | 1.0 | 1.0 | yes |
| split clumps / X1 | 4 | 4 | yes |
| split clumps / E1 | 1.2332332332332332 | 1.2332332332332332 | yes |
| split clumps / R1 | 2.2435064935064934 | 2.2435064935064934 | yes |
| split clumps / p1 | 0.04 | 0.04 | yes |
| split clumps / verdict | "undecided" | "undecided" | yes |

## gate.json

| Key | T835 | Replay | Match |
|---|---:|---:|---|
| draws | 999 | 999 | yes |
| share | 0.06 | 0.06 | yes |
| pass | false | false | yes |
| ZL / words | 23128 | 23128 | yes |
| ZL / once | 2913 | 2913 | yes |
| ZL / once that can move | 2280 | 2280 | yes |
| ZL / once unsplit | 1465 | 1465 | yes |
| ZL / arms / clumps / runs | 20 | 20 | yes |
| ZL / arms / clumps / supported | 18 | 18 | yes |
| ZL / arms / clumps / p at most .005 | 19 | 19 | yes |
| ZL / arms / clumps / R at least .05 | 19 | 19 | yes |
| ZL / arms / clumps / Ru over 0 | 18 | 18 | yes |
| ZL / arms / clumps / E | 1609.7435435435434 | 1609.7435435435434 | yes |
| ZL / arms / clumps / SD | 27.707374665383554 | 27.707374665383554 | yes |
| ZL / arms / clumps / R | 0.10030742045410132 | 0.10030742045410132 | yes |
| ZL / arms / clumps / Ru | 0.07263042021054729 | 0.07263042021054729 | yes |
| ZL / arms / clumps / R range / 0 | 0.03885140804887044 | 0.03885140804887044 | yes |
| ZL / arms / clumps / R range / 1 | 0.14300422986301964 | 0.14300422986301964 | yes |
| ZL / arms / clumps / pass | true | true | yes |
| ZL / arms / nothing / runs | 200 | 200 | yes |
| ZL / arms / nothing / supported | 1 | 1 | yes |
| ZL / arms / nothing / p at most .005 | 2 | 2 | yes |
| ZL / arms / nothing / R at least .05 | 1 | 1 | yes |
| ZL / arms / nothing / Ru over 0 | 109 | 109 | yes |
| ZL / arms / nothing / E | 1609.6169019019019 | 1609.6169019019019 | yes |
| ZL / arms / nothing / SD | 27.583360268583537 | 27.583360268583537 | yes |
| ZL / arms / nothing / R | 0.0010926057245004644 | 0.0010926057245004644 | yes |
| ZL / arms / nothing / Ru | 0.0021285252213723233 | 0.0021285252213723233 | yes |
| ZL / arms / nothing / R range / 0 | -0.049829450829807054 | -0.049829450829807054 | yes |
| ZL / arms / nothing / R range / 1 | 0.06575170607035918 | 0.06575170607035918 | yes |
| ZL / arms / nothing / pass | false | false | yes |
| ZL / arms / length / runs | 20 | 20 | yes |
| ZL / arms / length / supported | 0 | 0 | yes |
| ZL / arms / length / p at most .005 | 0 | 0 | yes |
| ZL / arms / length / R at least .05 | 0 | 0 | yes |
| ZL / arms / length / Ru over 0 | 12 | 12 | yes |
| ZL / arms / length / E | 2318.2947947947946 | 2318.2947947947946 | yes |
| ZL / arms / length / SD | 34.91940817906857 | 34.91940817906857 | yes |
| ZL / arms / length / R | 0.003704593097089448 | 0.003704593097089448 | yes |
| ZL / arms / length / Ru | 0.007967253930900465 | 0.007967253930900465 | yes |
| ZL / arms / length / lean | 0.6923494014303114 | 0.6923494014303114 | yes |
| ZL / arms / length / lean shuffled | 0.16139662445403505 | 0.16139662445403505 | yes |
| ZL / arms / length / R range / 0 | -0.021052360724846064 | -0.021052360724846064 | yes |
| ZL / arms / length / R range / 1 | 0.03353582128532939 | 0.03353582128532939 | yes |
| ZL / arms / length / pass | true | true | yes |
| IT / words | 22797 | 22797 | yes |
| IT / once | 2855 | 2855 | yes |
| IT / once that can move | 2294 | 2294 | yes |
| IT / once unsplit | 1585 | 1585 | yes |
| IT / arms / clumps / runs | 20 | 20 | yes |
| IT / arms / clumps / supported | 20 | 20 | yes |
| IT / arms / clumps / p at most .005 | 20 | 20 | yes |
| IT / arms / clumps / R at least .05 | 20 | 20 | yes |
| IT / arms / clumps / Ru over 0 | 20 | 20 | yes |
| IT / arms / clumps / E | 1583.717017017017 | 1583.717017017017 | yes |
| IT / arms / clumps / SD | 27.689169757303112 | 27.689169757303112 | yes |
| IT / arms / clumps / R | 0.10202658151251356 | 0.10202658151251356 | yes |
| IT / arms / clumps / Ru | 0.07973235831524021 | 0.07973235831524021 | yes |
| IT / arms / clumps / R range / 0 | 0.06592937722936187 | 0.06592937722936187 | yes |
| IT / arms / clumps / R range / 1 | 0.13084189529462908 | 0.13084189529462908 | yes |
| IT / arms / clumps / pass | true | true | yes |
| IT / arms / nothing / runs | 200 | 200 | yes |
| IT / arms / nothing / supported | 0 | 0 | yes |
| IT / arms / nothing / p at most .005 | 0 | 0 | yes |
| IT / arms / nothing / R at least .05 | 0 | 0 | yes |
| IT / arms / nothing / Ru over 0 | 109 | 109 | yes |
| IT / arms / nothing / E | 1583.669984984985 | 1583.669984984985 | yes |
| IT / arms / nothing / SD | 27.69632271436514 | 27.69632271436514 | yes |
| IT / arms / nothing / R | -0.0009664086329337629 | -0.0009664086329337629 | yes |
| IT / arms / nothing / Ru | -0.00012938399604625782 | -0.00012938399604625782 | yes |
| IT / arms / nothing / R range / 0 | -0.050168455885279406 | -0.050168455885279406 | yes |
| IT / arms / nothing / R range / 1 | 0.035640440654188144 | 0.035640440654188144 | yes |
| IT / arms / nothing / pass | true | true | yes |
| IT / arms / length / runs | 20 | 20 | yes |
| IT / arms / length / supported | 0 | 0 | yes |
| IT / arms / length / p at most .005 | 0 | 0 | yes |
| IT / arms / length / R at least .05 | 0 | 0 | yes |
| IT / arms / length / Ru over 0 | 12 | 12 | yes |
| IT / arms / length / E | 2230.0194194194196 | 2230.0194194194196 | yes |
| IT / arms / length / SD | 34.61512725657731 | 34.61512725657731 | yes |
| IT / arms / length / R | 0.006839553142503452 | 0.006839553142503452 | yes |
| IT / arms / length / Ru | 0.006532466016677752 | 0.006532466016677752 | yes |
| IT / arms / length / lean | 0.6875341201267069 | 0.6875341201267069 | yes |
| IT / arms / length / lean shuffled | 0.16616968298988646 | 0.16616968298988646 | yes |
| IT / arms / length / R range / 0 | -0.020223731263585343 | -0.020223731263585343 | yes |
| IT / arms / length / R range / 1 | 0.04062265066769011 | 0.04062265066769011 | yes |
| IT / arms / length / pass | true | true | yes |

## placebo.json

| Key | T835 | Replay | Match |
|---|---:|---:|---|
| quiet | true | true | yes |
| ZL / X | 2765 | 2765 | yes |
| ZL / E | 2654.6556556556557 | 2654.6556556556557 | yes |
| ZL / SD | 48.89304731371492 | 48.89304731371492 | yes |
| ZL / R | 0.041566349333955754 | 0.041566349333955754 | yes |
| ZL / p | 0.018 | 0.018 | yes |
| ZL / Xu | 809 | 809 | yes |
| ZL / Eu | 740.7567567567568 | 740.7567567567568 | yes |
| ZL / Ru | 0.09212638645650895 | 0.09212638645650895 | yes |
| ZL / pu | 0.01 | 0.01 | yes |
| ZL / X1 | 4 | 4 | yes |
| ZL / E1 | 1.6916916916916918 | 1.6916916916916918 | yes |
| ZL / R1 | 1.364497041420118 | 1.364497041420118 | yes |
| ZL / p1 | 0.078 | 0.078 | yes |
| ZL / pairs | 146291 | 146291 | yes |
| IT / X | 2628 | 2628 | yes |
| IT / E | 2551.4404404404404 | 2551.4404404404404 | yes |
| IT / SD | 45.56154146060548 | 45.56154146060548 | yes |
| IT / R | 0.03000640671288557 | 0.03000640671288557 | yes |
| IT / p | 0.05 | 0.05 | yes |
| IT / Xu | 886 | 886 | yes |
| IT / Eu | 838.0820820820821 | 838.0820820820821 | yes |
| IT / Ru | 0.05717568594101596 | 0.05717568594101596 | yes |
| IT / pu | 0.046 | 0.046 | yes |
| IT / X1 | 2 | 2 | yes |
| IT / E1 | 1.8118118118118118 | 1.8118118118118118 | yes |
| IT / R1 | 0.10386740331491717 | 0.10386740331491717 | yes |
| IT / p1 | 0.545 | 0.545 | yes |
| IT / pairs | 141875 | 141875 | yes |

## chance.json

| Key | T835 | Replay | Match |
|---|---:|---:|---|
| shuffles | 200000 | 200000 | yes |
| ZL / E | 1609.547975 | 1609.547975 | yes |
| ZL / SD | 27.7173537409215 | 27.7173537409215 | yes |
| ZL / R at the .005 point | 0.045635188351561995 | 0.045635188351561995 | yes |
| ZL / chance supported per copy | 0.00199 | 0.00199 | yes |
| ZL / expected in 200 copies | 0.398 | 0.398 | yes |
| ZL / chance of 1 or more in 200 | 0.32860425781894764 | 0.32860425781894764 | yes |
| IT / E | 1583.60587 | 1583.60587 | yes |
| IT / SD | 27.68462193245738 | 27.68462193245738 | yes |
| IT / R at the .005 point | 0.04571473961510386 | 0.04571473961510386 | yes |
| IT / chance supported per copy | 0.002505 | 0.002505 | yes |
| IT / expected in 200 copies | 0.501 | 0.501 | yes |
| IT / chance of 1 or more in 200 | 0.39445630337139626 | 0.39445630337139626 | yes |
| chance the plain arm fails in either reading | 0.5934405403789806 | 0.5934405403789806 | yes |
