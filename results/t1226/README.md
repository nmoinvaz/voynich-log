supported

# T1226: replay of T769 (issue #829)

T769's scripts, rerun with their own seeds on the current data, give every JSON and table file byte for byte. Every number in `results/t769` and in finding F861 reproduces. Full replay, no subset. Run time 11 s, one process. Plan: `plan.md` (commit 20a6eb19, before the run).

## Compared numbers

Logged values are from F861 and `results/t769/README.md`. Replayed values are from `replay/`.

| Number | Logged | Replayed | Match |
|---|---|---|:---:|
| ZL3b B O/E near / far | 1.119 / 1.080 | 1.119 / 1.080 | yes |
| ZL3b B d [95%] | +.038 [-.053, +.126] | +.038 [-.053, +.126] | yes |
| ZL3b B length matched d [95%] | -.011 [-.072, +.057] | -.011 [-.072, +.057] | yes |
| ZL3b B words-differ d [95%] | +.040 [-.063, +.131] | +.040 [-.063, +.131] | yes |
| ZL3b B strong plant found, mean d | 20 of 20, +.31 | 20 of 20, +.314 | yes |
| ZL3b A d, gate | +.008, 19 of 20 | +.008, 19 of 20 | yes |
| IT2a B d [95%], gate | -.018 [-.105, +.063], 20 of 20 | -.018 [-.105, +.063], 20 of 20 | yes |
| IT2a A d [95%], gate | -.149 [-.285, -.002], 18 of 20 | -.149 [-.285, -.002], 18 of 20 | yes |
| IT2a A length matched d [95%] | -.085 [-.162, -.006] | -.085 [-.162, -.006] | yes |
| Weak plant found, ZL3b B / IT2a B | 6 / 4 of 20 | 6 / 4 of 20 | yes |
| Partner length near / far, ZL3b B | 4.66 / 5.79 | 4.66 / 5.79 | yes |
| Units ZL3b B (near / mid / far) | 7989 (2147 / 1246 / 4596) | 7989 (2147 / 1246 / 4596) | yes |
| Units equal T768's | 4 of 4 cells | 4 of 4 cells | yes |
| Mutants failing the fixture | 7 of 7 | 7 of 7 | yes |

All other cells of the split, gate, echo, beside and by-gap tables are in `tables.md`, which is byte-identical.

## Files

Byte-identical (15): `count.json`, `count.log`, `fixture.log`, `gate_ZL3b.json`, `gate_ZL3b.log`, `gate_IT2a.json`, `gate_IT2a.log`, `repro.json`, `repro.log`, `score_ZL3b.json`, `score_ZL3b.log`, `score_IT2a.json`, `score_IT2a.log`, `report.log`, `tables.md`.

Not byte-identical (12):

| File | Difference |
|---|---|
| `t769.svg` | Host footnote only (old: Apple M5 Pro, 48 GB, macOS 27.2.1; new: Apple M5, 32 GB, macOS 27.0.1) |
| `done.gate_ZL3b.txt`, `done.gate_IT2a.txt` | Clock time only |
| `done.score_ZL3b.txt`, `done.score_IT2a.txt` | Clock time; the old files also hold an earlier `exit 1` line |
| 7 `fixture_--mutate=*.log` | Script path; traceback line numbers one higher; five of them no longer print a numpy divide warning. Error messages and exit code 1 are the same |

`README.md` and `plan.md` of T769 are hand-written and were not regenerated. The replay also keeps `done.*` files for the other phases and `graph.log` (the graph script's printed table).

## Notes on the old record

Neither changes a number.

* The old `score` runs first exited 1 (05:34:43). `t769_gap.py` then changed by one line between the plan commit f8a6215f and the results commit: `matched_d(*tl)` became `matched_d(*(x.sum(-1) for x in tl))`. This was after the gate commit. The T769 README does not mention it.
* The old mutant logs come from a draft of the script one line shorter than the committed one, without the `np.errstate` guard in `stat()`.

No text slip found: the figures in the README and F861 match the files at the stated precision.

## Commands

`nice -n 10 gtimeout 1800 bash scripts/t1226_replay.sh`, exit 0.

| Step | Exit |
|---|---:|
| `fixture` | 0 |
| `fixture --mutate=` cut, cuts, plantflat, sign, space, nolen, words | 1 each (expected) |
| `repro`, `count` | 0 |
| `gate ZL3b`, `gate IT2a` | 0 |
| `score ZL3b`, `score IT2a` | 0 |
| `report`, `t1226_t769_graph.py` | 0 |

The exit codes above are from `replay/done.*.txt`. `commands.log` shows 0 for the mutants because the old shell wrapper returns 0 whatever the script returns.

Path changes: `scripts/t1226_t769_run.sh` (scripts and output dirs) and `scripts/t1226_t769_graph.py` (output dir). Home paths in the replayed mutant logs are rewritten to `~`.
