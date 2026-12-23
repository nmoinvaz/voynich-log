# T1215 · Does T742 reproduce on a replay of its own scripts?

Verdict: **supported**. T742's script, unchanged, gives all seven output files byte for byte, and
every number in F837 reproduces. No decisive number differs. The full replay ran; no subset.

The only differences are the two expected ones: the time stamp on line 1 of `freeze.txt`, and the
host name in the graph's footnote (AMD EPYC for T742, Apple M5 Pro here).

![Replayed T742 graph](replay/t742.svg)

## Commands and exit codes

`sh scripts/t1215_run.sh` from the worktree; it runs in `~/Source/voynich-research` (816e49d). Full
command lines are in `plan.md`. Times are whole seconds.

| Step | Script and argument | Exit | Seconds |
|---|---|---:|---:|
| fixture | t742_pairs.py fixture | 0 | 1 |
| pre | t742_pairs.py pre | 0 | 18 |
| freeze | t742_pairs.py freeze | 0 | 0 |
| score | t742_pairs.py score | 0 | 17 |
| report | t742_pairs.py report | 0 | 0 |
| graph | t1215_graph.py | 0 | 0 |
| compare | `python3.14 -I -B scripts/t1215_compare.py` | 0 | not timed |

## Compared files and numbers

The JSON files hold every number in `results/t742`; identical bytes cover all 704 of them. The logs
and `t742.md` repeat them as text.

| File | T742 sha256 (first 12) | Replay sha256 (first 12) | Numbers in JSON | Same |
|---|---|---|---:|---|
| controls.json | 1c13c129751b | 1c13c129751b | 13 | yes |
| pre.json | fa474a3723eb | fa474a3723eb | 535 | yes |
| score.json | ef555a31a595 | ef555a31a595 | 156 | yes |
| t742.md | 2aaf1e6f5732 | 2aaf1e6f5732 | - | yes |
| pre.log | 812de4593c73 | 812de4593c73 | - | yes |
| score.log | cdf7685453c8 | cdf7685453c8 | - | yes |
| report.log | 2aaf1e6f5732 | 2aaf1e6f5732 | - | yes |
| t742.svg, host masked | 90ef832767fa | 90ef832767fa | - | yes |
| freeze.txt, 4 hash lines | d24e5c678eed | d24e5c678eed | - | yes |

| F837 number | F837 | Replay | Same |
|---|---:|---:|---|
| FG2a seven-pair total | 636 | 636 | yes |
| FG2a expected | 367.4 | 367.4 | yes |
| FG2a O/E | 1.73 | 1.73 | yes |
| FG2a interval | 1.64-1.82 | 1.64-1.82 | yes |
| FG2a p | .0001 | .0001 | yes |
| FG2a map-check share | .990 | .990 | yes |
| FG2a gate detections of 20 | 20 | 20 | yes |
| CD2a seven-pair total | 427 | 427 | yes |
| CD2a expected | 243.8 | 243.8 | yes |
| CD2a O/E | 1.75 | 1.75 | yes |
| CD2a interval | 1.63-1.86 | 1.63-1.86 | yes |
| CD2a p | .0001 | .0001 | yes |
| CD2a map-check share | .973 | .973 | yes |
| CD2a gate detections of 20 | 20 | 20 | yes |
| FG2a agreeing lines | 2,338 | 2,338 | yes |
| FG2a aligned lines | 2,362 | 2,362 | yes |
| ZL3b O/E (reference) | 1.70 | 1.70 | yes |
| IT2a O/E (reference) | 1.73 | 1.73 | yes |
| GC2a O/E (reference) | 1.72 | 1.72 | yes |
| CD2a gaps on a ZL-gap line | 258 | 258 | yes |
| CD2a gaps | 260 | 260 | yes |
| share of them | .992 | .992 | yes |
| ZL3b total (control 1) | 647 | 647 | yes |
| IT2a total (control 2) | 648 | 648 | yes |
| lowest O/E of any pair in any reading | above 1.3 | 1.362 | yes |
| ZL3b rows equal T343's | equal | equal | yes |
| T721 post-stem total and expectation | reproduced | 49, 31.36 | yes |

mismatches: 0 

## Notes

* Added: `scripts/t1215_run.sh`, `scripts/t1215_compare.py`, and `scripts/t1215_graph.py`
  (`t742_graph.py` with the output folder changed by `sed`). No old script is changed.
* `replay/plan.md` is a copy of T742's plan, which `score` hashes.
* No replayed file is over 100 kB, so all are committed and there is no `texts.sha256`.
* Python 3.14.10, numpy 2.5.5. Solver built at 73d38a1c; T742 calls no solver.
* T742 recorded no hashes for its transcription files. The current ones are listed in `plan.md`.
