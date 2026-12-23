# T1144: replay of T454 (issue #747)

**Verdict: supported.** Every decisive number in T454's result files and in F557 reproduces exactly. `t454.json`,
`t454_search.md` and the five `*.lines.jsonl` texts (by sha256) are byte-identical. `t454.md` is byte-identical to T454's
over its first 30 lines; T454's copy adds a hand-written "Notes" section (lines 31-42) that the script does not produce.
The old `t454.log` equals the replay's stderr followed by its stdout, byte for byte.

Origin/main 608e7e13, branch runs/i747-t1144. No solver is called. Scripts unchanged; the only added script is
`scripts/t1144_time.py` (timing, run once before the plan was committed, not part of the replay). See `plan.md` for the
inputs' sha256 (ZL3b, Timm, Latin and Italian Bible, Pliny). Python 3.14.10, numpy 2.5.5, `PYTHONHASHSEED` unset.
Run 19:55:03 to 20:02:34 on macmini, 2 processes at nice -n 10 (`t454_tironian.py` 7 min 30 s, `t454_search.py` 12 s).

## Commands

| Exit | Command (run from the worktree root; `R=$HOME/Source/voynich-research D=$HOME/Source/voynich-log/dl O=results/t1144/replay`) |
|---:|---|
| 0 | `nice -n 10 uv run -q --no-project --with numpy python3.14 -I -B scripts/t454_tironian.py $R $D/bible $O $D $O > $O/t454.stdout 2> $O/t454.log` |
| 0 | `nice -n 10 uv run -q --no-project --with numpy python3.14 -I -B scripts/t454_search.py $R $D/bible $O $D $O > $O/t454_search.stdout 2> $O/t454_search.err` |

## File comparisons

| T454 file | Replay file | Result |
|---|---|---|
| `results/t454/t454.json` | `replay/t454.json` | `cmp` identical (8 entries, 168 leaf values, including all 30 matched pairs per entry) |
| `results/t454/t454_search.md` | `replay/t454_search.md` and `.stdout` | `cmp` identical |
| `results/t454/t454.md` lines 1-30 | `replay/t454.md` | identical; lines 31-42 (Notes) are hand-written, not script output |
| `results/t454/t454.log` | `replay/t454.log` + `replay/t454.stdout` | `cmp` identical |
| `results/t454/control_code_A.lines.jsonl` | `replay/control_code_A.lines.jsonl` | `cmp` identical, 121,335 bytes |
| `results/t454/control_code_B.lines.jsonl` | `replay/control_code_B.lines.jsonl` | `cmp` identical, 251,924 bytes |
| `results/t454/control_italian_A.lines.jsonl` | `replay/control_italian_A.lines.jsonl` | `cmp` identical, 272,665 bytes |
| `results/t454/control_italian_B.lines.jsonl` | `replay/control_italian_B.lines.jsonl` | `cmp` identical, 552,228 bytes |
| `results/t454/timm.lines.jsonl` | `replay/timm.lines.jsonl` | `cmp` identical, 256,886 bytes |

The replayed `*.lines.jsonl` are over 100 kB and are not committed. `replay/texts.sha256` lists their sha256, equal to
`shasum -a 256` of the committed copies in `results/t454/`.

## Compared numbers

Old values from `results/t454/t454.md` (line in the first column), replay values from `results/t1144/replay/t454.md` at
the same line. All equal.

| Line | Quantity | T454 | Replay |
|---:|---|---:|---:|
| 3 | Latin Bible, Pliny, Voynich A, B, Timm words | 534,301, 406,352, 11,194, 22,996, 10,832 | same |
| 9 | Control (a) A: words, recovered, in both lists, S | 11,194, 40%, 73%, 0.524 | same |
| 10 | Control (a) A 200k: words, recovered, both, S | 199,994, 60%, 80%, 0.639 | same |
| 11 | Control (a) B: words, recovered, in both lists, S | 22,996, 50%, 77%, 0.555 | same |
| 12 | Control (a) B 200k: words, recovered, both, S | 199,995, 67%, 80%, 0.702 | same |
| 18 | Italian A: S, random below, shuffled mean, q99, shuffled below, beats | 0.458, 100.0%, 0.320, 0.367, 100.0%, yes | same |
| 19 | Italian B: S, random below, shuffled mean, q99, shuffled below, beats | 0.512, 100.0%, 0.311, 0.354, 100.0%, yes | same |
| 21 | Controls pass | False | False |
| 27 | Timm vs Bible: S, random below, shuffled mean, q99, shuffled below, beats | 0.344, 100.0%, 0.301, 0.350, 98.3%, no | same |
| 28 | Timm vs Pliny: S, random below, shuffled mean, q99, shuffled below, beats | 0.365, 100.0%, 0.311, 0.352, 100.0%, yes | same |
| 30 | Verdict | control-failed (Voynich not scored) | same |

`t454_search.md` (200-start search, control (a)):

| Line | Size, starts | Recovered | S | Starts at the best | Replay |
|---:|---|---:|---:|---:|---|
| 5 | A, 10 | 40% | 0.524 | 1 | same |
| 6 | A, 200 | 50% | 0.543 | 1 | same |
| 7 | B, 10 | 50% | 0.555 | 1 | same |
| 8 | B, 200 | 67% | 0.590 | 1 | same |

F557 numbers (`findings.csv` line 558):

| F557 text | Replay |
|---|---|
| Control (a) A 40%, B 50% | 40%, 50% (line 9, 11) |
| Matcher recovers 40% at A size, bar 50% | 40% against bar 0.5 (`ok &= recovered >= .5` fails) |
| (b) Italian vs Latin above all shuffles | shuffled below 100.0% at A and B |
| Timm 98.3% vs Bible, 100% vs Pliny | 98.3%, 100.0% |
| 200 starts: 50%/67% | 50%, 67% (search lines 6, 8) |
| Search-limited at 10 starts | one start reaches the best at 10 and 200 starts (`starts_at_best` 1) |
| (a) failed at A size; (b) passed; specificity failed (Timm passes) | same flags: controls pass False; Italian beats yes, yes; Timm vs Pliny beats yes |

Full-precision values (S, shuffled mean and q99, shares, `starts_at_best`) match in `t454.json` by `==`; they are the
same bytes.

## Notes

- Because the replay reproduces T454 exactly, no graph is added: the old and new points coincide.
- The hash seed is unset and nothing in the scripts depends on it (the outputs are byte-identical).
- The replay does not decide whether T454's control-failed verdict is right; it only shows the numbers reproduce.
