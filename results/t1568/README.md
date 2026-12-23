# T1568: recount of T095, T096 and T098

**Verdict: supported.** All 38 deciding rows match, and all three calls stay refuted.
No check fails (81 rows in checks.csv).

Under the reviewed code's conventions, with its 5 shuffle seeds, every value in the report's
Voynich, Timm, Bible and chant rows reproduces to the printed digit (column code_seeds; counts
in column recount). This covers units, edge excess, within MI, R, both break shares and both
pair counts. Stream rho, near-variant excess and bunching were not counted.

| Deciding value | T095 | Recount (200 shuffles) |
|---|---:|---:|
| Chant excess: word, syllable, neume | .587 .714 .716 | .587 .713 .716 |
| Chant R | .50 .52 .49 | .50 .51 .49 |
| Staff-break share % | 89 79 80 | 89 79 80 |
| Barline share % | 71 61 65 | 70 61 65 |
| Voynich A, B excess | .118 .226 | .117 .226 |
| Voynich A, B R | .08 .14 | .08 .14 |
| Voynich A, B line share % | -9 6 | -6 8 |

The logged Voynich values need the loader that deleted brace letters. The committed loader
gives shares of -6% and 7% on the code's seeds, as findings.csv:96 already says.

## Tolerances

The plan put the chant sample spread in both standard errors, though the sample was then rebuilt
exactly. The chant tolerances are therefore wide: about .04-.05 for excess and R, and 16-27
points for shares. The verdict does not depend on them, since the code's seeds give the printed
values.

## Blind pass

blind.json was committed and pushed before any T095 code was opened. It used its own choices
for the unstated steps (seed 1; spread over seeds 1-20).

| Blind value | Word | Syllable | Neume |
|---|---:|---:|---:|
| Units (T095: 27,778 64,531 72,340) | 30,012 | 72,879 | 81,700 |
| Excess | .587 | .729 | .731 |
| R | .50 | .53 | .50 |
| Staff-break share % | 83 | 98 | 100 |
| Barline share % | 67 | 58 | 63 |

Excess and R are above their bars in all 20 blind samples, for all codings. The sung-word staff
share ranged from 77 to 93%, so all three calls were already refuted in the blind pass. The unit
counts and the syllable and neume staff shares did not match. unstated.csv says which
conventions differ. Their separate effects were not all isolated.

## What ran

Python 3.14 standard library, one process, nice 10. Every command exited 0.

    t1568_recount.py <dl> results/t1568/blind.json        twice, identical
    t1568_conv.py <dl> <research checkout> . <out>        twice, conv.json and checks.csv identical
    t1568_explore.py <dl> <research checkout> . results/t1568

The plan was committed before any count. Before the blind counts were pushed, only the module
docstrings of the four barred scripts were printed.

## Exploratory

Done after the results were seen (explore.json).

- The code drops Volpiano pitch 8. The sample holds no 8, so nothing changes.
- 319 page breaks (77) in the sample are in neither the staff-break nor the no-break set.
- 90 of the 1,659 sampled chants have fewer than 8 sung words, and at least one has none.

## Text slips

- tasks.csv:96 says "30k-word random chant sample (>= 8 words each)", and findings.csv:93 says
  "30k-word sample". The sample holds 27,778 sung words, and 90 chants have fewer than 8. The
  code counts runs of 3 or more hyphens as words for both limits (scripts/mx.py, sample).
- findings.csv:93 says chant couples "3-6x more than the Voynich". The printed values give
  2.6x (word against B) to 6.1x (neume against A).
- scripts/mx.py:3 lists the pitches as "9 a-s without i". Volpiano also has 8.
