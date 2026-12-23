# T1193: replay of T831

**supported.** All 16 replayed files are byte-identical to `results/t831`, and every decisive number reproduces.
Two text slips in the old write-up do not change any call (below). Full scope, no subset.

## Commands
`scripts/t1193_run.sh` from the repo root, nice -n 10, one process, BLAS threads 1, numpy 2.5.5, Python 3.14.7.
`scripts/t831_squares.py` ran unchanged. `scripts/t1193_t831_graph.py` is `scripts/t831_graph.py` with one line
changed (output folder). Inputs: `~/Source/voynich-research` at 816e49d8, `~/Source/voynich-log/dl/bible/Latin.xml`.

| Step | Exit | Seconds |
|---|---:|---:|
| reader | 0 | 1 |
| gates | 0 | 180 |
| controls0 | 0 | 91 |
| controls1 | 0 | 93 |
| controls2 | 0 | 130 |
| merge | 0 | 1 |
| score | 0 | 198 |
| graph | 0 | 0 |

## Files
| File | Result |
|---|---|
| beside.csv | identical |
| controls_part0of3.csv | identical |
| controls_part1of3.csv | identical |
| controls_part2of3.csv | identical |
| controls.csv | identical |
| gates.csv | identical |
| logs/controls0.log | identical |
| logs/controls1.log | identical |
| logs/controls2.log | identical |
| logs/gates.log | identical |
| logs/merge.log | identical |
| logs/reader.log | identical |
| logs/score.log | identical |
| scores.csv | identical |
| squares.svg | identical |
| verdicts.csv | identical |

`plan.sha256` still matches `plan.md`. `logs/graph.log` and `logs/exit.txt` are new; T831 kept no such files.

## Numbers in F919 and the T831 README
| Number | Logged | Replayed | Match |
|---|---|---|---|
| Tokens, ZL / IT | 37,336 / 36,907 | 37,336 / 36,907 | yes |
| S, ZL / IT (scores.csv) | .00745 / .00764 | .00745 / .00764 | yes |
| S in F919 at 4 decimals, ZL / IT | .0075 / .0076 | .0074 (278/37336) / .0076 (282/36907) | ZL slip |
| S0, ZL / IT | .02546 / .02600 | .02546 / .02600 | yes |
| Q, ZL / IT | .293 / .294 | .293 / .294 | yes |
| Null draws at or above S, ZL / IT | 1000 / 1000 | 1000 / 1000 | yes |
| Self-test | 8 of 8 | pass | yes |
| Plant called, ZL / IT | 1000 / 1000 | 1000 / 1000 | yes |
| Scramble calls, ZL / IT | 0 / 0 | 0 / 0 | yes |
| Reversal, simulation and manuscript | exact | exact | yes |
| +25% added plant (info), ZL / IT | 520 / 507 | 520 / 507 | yes |
| Null sd | .0008 | .00080 / .00086 | yes |
| Bar distance above S0 in null sd | about 30 | 8.0 / 7.6 | no |
| Timm texts called | 0 of 20 | 0 of 20 | yes |
| Timm S | .0226 to .0479 | .02256 to .04793 | yes |
| Timm Q | .58 to .88 | .581 to .878 | yes |
| Latin S / S0 / Q | .00816 / .03067 / .266 | .00816 / .03067 / .266 | yes |
| Latin called; Latin plus plant | 0; 1000 | 0; 1000 | yes |
| Order-2 Q, ZL / IT | .440 / .412 | .440 / .412 | yes |
| Order-2 S0, ZL / IT | .01692 / .01856 | .01692 / .01856 | yes |
| Language A / B S, ZL | .00768 / .00583 | .00768 / .00583 | yes |
| Language A / B S, IT | .00898 / .00588 | .00898 / .00588 | yes |
| Language A / B Q, ZL | .326 / .233 | .326 / .233 | yes |
| Language A / B Q, IT | .364 / .230 | .364 / .230 | yes |
| Types S / S0 / Q, ZL | .02304 / .04305 / .535 | .02304 / .04305 / .535 | yes |
| Types S / S0 / Q, IT | .02300 / .04281 / .537 | .02300 / .04281 / .537 | yes |
| Naibbe S / S0 / Q | .00198 / .01451 / .137 | .00198 / .01451 / .137 | yes |
| Verdict | undecided | undecided | yes |

## Text slips
1. `findings.csv:920` (F919) gives ZL S as .0075. `results/t831/scores.csv:2` has .00745, and the count is
   278 of 37,336 = .0074459, which is .0074 at 4 decimals. It was rounded twice.
2. `results/t831/README.md:27` says the 25% bar is about 30 sd above S0. From `results/t831/gates.csv`
   (S0 .025455, sd .000800 for ZL) it is .25 x S0 / sd = 8.0 sd (IT2a 7.6). The bar, 1.25 S0, is about
   30 sd above the observed S, which may be what was meant.

F919's "A .33, B .23" is the ZL pair; IT2a gives .36 and .23.
F919's order of commits (plan, then gates and controls, then scores) is in branch `runs/i434-t831`
(ea41f9a4, df35aa83, 1f982a97). The Q .286 that F919 quotes from T866 was not replayed here.
