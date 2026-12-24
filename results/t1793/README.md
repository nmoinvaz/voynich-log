# T1793: word-edge glyphs or line position (#1399)

**Verdict: control-failed.** Both position texts read D = -.030, short of the -.05 bar. No surrogate of the manuscript was solved, so the question about Currier B stays open.

Rule and method: [plan.md](plan.md), committed in 1d61aa89 before any value.

## Deciding values

D is the mean H of a text's 5 edge-only surrogates minus the mean H of its 5 position-only surrogates.

| control | D | bar | pass |
|---|---:|---|---|
| junction text 1 | +.1587 | above +.05 | yes |
| junction text 2 | +.1271 | above +.05 | yes |
| position text 1 | -.0296 | below -.05 | **no** |
| position text 2 | -.0296 | below -.05 | **no** |

The two position values differ in the sixth decimal (-.029642 and -.029553). The two texts share 0.5% of their words at the same place.

| value | number | bar | pass |
|---|---:|---|---|
| reproduction, V's German H against T1786 | difference 0 | within 1e-9 | yes |
| gate, hash seeds 0 and 1 | byte-identical | byte-identical | yes |

![H of each control text's surrogates](t1793_gate.svg)

| control | H of the text | edge-only mean | sd | position-only mean | sd |
|---|---:|---:|---:|---:|---:|
| junction text 1 | .7664 | .7679 | .036 | .6092 | .035 |
| junction text 2 | .7439 | .7179 | .040 | .5909 | .021 |
| position text 1 | .6636 | .6484 | .064 | .6781 | .044 |
| position text 2 | .7510 | .6878 | .042 | .7173 | .028 |

## Not computed

* German V against its surrogates, the deciding value.
* Latin and Italian D, the shares of V's excess kept, and H(V) minus the highest H(JE_k). All need surrogates of the manuscript.
* Planted German under both swaps. It belongs to the score step, which was not run.

`scripts/t1793_score.py` holds these steps and has never run past its import.

## What the plan got wrong

The power section took the issue's forecast: a standard deviation of .024 between surrogates of one kind, and the .05 margin about 3 standard errors.

| quantity | forecast | gate |
|---|---:|---:|
| sd of H between surrogates, position texts | .024 (both controls pooled) | .028 to .064 |
| sd of H between surrogates, junction texts | .024 (both controls pooled) | .021 to .040 |
| standard error of D, position texts | .015 | .023 and .035 |
| D of a position text | -.094 (1 text, 3 surrogates) | -.030 and -.030 (2 texts, 5 surrogates) |

The position control does not sit clearly past its bar. This changes no verdict: the rule and the bar stand as written.

A likely reason, not tested: an edge-only surrogate keeps the edge glyphs at each place, so it also keeps the part of the line-position order that runs through those glyphs. The plan lists this as a limit. It would make D smaller on a position text than on a junction text.

## Commands

Python 3.14.10 standard library, `solver/` at 73d38a1c (T1777's build, sha256 checked by the scripts), at most 2 solver processes at nice 10. `git diff 53206d6f` on `t1784_lib.py`, `t1786_lib.py` and `surrogate_junction.py` is empty.

`sh scripts/t1793_pre.sh` ran the first two rows.

| command | exit codes | outputs byte-identical |
|---|---|---|
| `sh scripts/t1793_run.sh repro 0` | 0 | run once |
| `sh scripts/t1793_twice.sh gate` (hash seeds 0, 1) | 0, 0 | yes |
| `python3.14 -B -s scripts/t1793_graph.py` | 0 | not compared |
| `scripts/t1793_score.py` | not run | |
