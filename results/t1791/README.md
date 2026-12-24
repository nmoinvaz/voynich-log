# T1791: does F1871's German fit to Currier B come from glyph-neighbor order (#1397)

**Verdict: supported.** Surrogates of Currier B that keep each word's first glyph, last glyph, line position and folio parity, and nothing else of the order, score H .78 to .92 against its .901. The German fit needs no message to explain it. Nothing here reads the manuscript.

Plan: [plan.md](plan.md), pushed before any value. Full tables: [repro.md](repro.md), [gate.md](gate.md), [score.md](score.md).

![H of each text and its surrogates](t1791_score.svg)

## Deciding values: German, Currier B

Refuted needs d above spread_k for all 5. Supported needs H(V) at or below the highest H(J_k).

| text | H | d = H(V) - H(J_k) | spread_k | d above spread_k |
|---|---:|---:|---:|---|
| V | .9013 | | | |
| J1 | .7822 | +.1191 | .1562 | no |
| J2 | .8254 | +.0759 | .1204 | no |
| J3 | .8861 | +.0152 | .1134 | no |
| J4 | .8264 | +.0749 | .1134 | no |
| J5 | .9172 | -.0159 | .1461 | no |

## How firm

* "Refuted" is not close: V is past the spread over none of the 5.
* "Supported" rests on one surrogate, J5, .016 above V. V is above the other 4, and .054 above the mean of the 5.
* So the firm statement is that V does not stand out from these surrogates.

## Controls

Reproduction: V's German H is .901295612837, as in T1786 (difference 0, bar 1e-9).

| control | seed | H | highest surrogate H | smallest d less spread_k | outcome | bar | pass |
|---|---:|---:|---:|---:|---|---|---|
| planted | 7 | 2.032 | .662 | +1.067 | refuted | refuted | yes |
| planted | 8 | 1.885 | .598 | +1.144 | refuted | refuted | yes |
| planted | 9 | 1.983 | .698 | +1.082 | refuted | refuted | yes |
| null J0 | 7 | .579 | .671 | -.272 | supported | not refuted | yes |
| null J0 | 8 | .524 | .646 | -.258 | supported | not refuted | yes |
| null J0 | 9 | .575 | .692 | -.239 | supported | not refuted | yes |

## Beside, not deciding

| language | H(V) | highest H(J_k) | mean H(J_k) | smallest d less spread_k | outcome |
|---|---:|---:|---:|---:|---|
| Latin | .788 | .734 | .706 | -.105 | undecided |
| Italian | 1.565 | 1.575 | 1.456 | -.265 | supported |

Tokens keyed: 89.5% in V and in every J_k, as the plan expected.

| surrogate | tokens whose raw word changed | merged family changed |
|---|---:|---:|
| J1 | 80.9% | 74.7% |
| J2 | 80.6% | 74.6% |
| J3 | 80.7% | 74.7% |
| J4 | 81.0% | 74.8% |
| J5 | 80.9% | 74.8% |

## Against T1786's comparisons (added after the scores)

From [context.md](context.md). No new solve. It does not bear on the verdict.

| language | H(V) | mean H(J_k) | mean of 5 line shuffles | share of V's excess over shuffles kept | J passing all 5 shuffles | J passing Naibbe |
|---|---:|---:|---:|---:|---:|---:|
| German | .901 | .847 | .601 | 82% | 5 of 5 | 2 of 5 |
| Latin | .788 | .706 | .503 | 71% | 5 of 5 | 1 of 5 |
| Italian | 1.565 | 1.456 | 1.098 | 77% | 4 of 5 | 0 of 5 |

"Passing" is T1786's test: higher by more than the larger spread. Naibbe was the comparison F1871's cell cleared by only .028. Two surrogates with no message clear it too. Timm is left out, since T1786 compared it with a shorter cut of V.

## Limits

* The surrogates keep line position as well as the glyphs at each word's edges. This run does not separate the two.
* They move words across lines and pages of one parity, so line and page vocabulary goes. That could only lower their H, which works against "supported".
* One language decides, on 5 surrogates.

## Commands

Python 3.14.10 standard library, `solver/` at 73d38a1c (T1777's build), at most 2 solver processes at nice 10. `git diff 010f2074` on `t1784_lib.py`, `t1786_lib.py` and `surrogate_junction.py` is empty.

| command | exit codes | outputs byte-identical |
|---|---|---|
| `sh scripts/t1791_run.sh repro 0` | 0 | run once |
| `sh scripts/t1791_twice.sh gate` (hash seeds 0, 1) | 0, 0 | yes |
| `sh scripts/t1791_twice.sh score` (hash seeds 0, 1) | 0, 0 | yes |
| `python3.14 -B -s scripts/t1791_context.py` | 0 | not compared |
| `python3.14 -B -s scripts/t1791_graph.py` | 0 | not compared |
