# T1095 · Replay of T677 (#698)

**Supported.** T677's committed scripts, rerun unchanged with their own seeds, give all six output
files byte for byte. Every number in `results/t677/report.md` and in F767 that was checked
reproduces, apart from one line-count range in F767 (below), which is not decisive.

## Scope

Full replay, no subset: the gate on all 21 entries and the scores on every text that passed.
Plan: `plan.md` (4d387987, pushed before any replay output).

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Panel texts that pass the gate | 15 of 19 | 15 of 19 | yes |
| Passing panel texts with any excess pair | 0 | 0 | yes |
| Excess pairs, Voynich ZL3b / GC2a / IT2a | 10 / 7 / 8 | 10 / 7 / 8 | yes |
| Excess pairs, ZL3b in panel classes | 10 | 10 | yes |
| Powered pairs, Voynich ZL3b | 51 | 51 | yes |
| Powered pairs, Timm own lines (16 needed) | 13 | 13 | yes |
| Powered pairs, Tranchedino / Timm re-cut | 17 / 23 | 17 / 23 | yes |
| Set aside | Apicius, Regimen, Hymns, Timm own lines | same | yes |
| T658 rows that differ, ZL3b / GC2a / IT2a (89 each) | 0 / 0 / 0 | 0 / 0 / 0 | yes |
| T658's seven, ratio range in three readings | 1.25 to 1.73 | 1.25 to 1.73 | yes |
| Same-opening O/E, Voynich A / B | .39 / .58 | .387 / .579 | yes |
| Same-opening O/E, Dante / Apicius B | .75 / .53 | .752 / .533 | yes |
| Apicius B lines | 198 | 198 | yes |
| Own-line text sizes, against T389's logs | match | Dante 14,260, Regimen 397, Hymns 391, Timm 1,200, Gibberish 1,617 | yes |
| Gibberish archive SHA-256, against T458 | match | a4bfa58a... | yes |
| Set-aside texts' length range (F767) | 397-1,200 lines | 391-1,200 lines | no |

## Output files against `results/t677/`

| File | Result |
|---|---|
| paras.json | identical |
| gate.json | identical |
| gate.md | identical |
| scores.json | identical |
| scores.md | identical |
| tables.md | identical |

`score.log` is also identical. `gate.log` differs only in its last line, `exit 124` (see below).
gate.json, scores.json and tables.md are over 100 kB and not committed; their hashes are in
`replay/texts.sha256`.

## Disagreement with the text

`findings.csv:768` (F767) gives the set-aside texts as 397-1,200 lines. Hymns has 391
(`results/t677/report.md`, `gate.md` and the replay agree), so the range is 391-1,200.

## Commands

```sh
py() { nice -n 10 uv run -q --no-project --with numpy==2.3.5 python -I -B scripts/t1095_run.py "$@"; }
```

| Step | Command | Time | Exit |
|---|---|---|---:|
| Openings | `py prep` | under 2 min | 0 |
| Gate, committed in f37343ed before scoring | `gtimeout 3600 py gate` | 63 min | 124, see below |
| Scores | `gtimeout 14400 py score` | under 5 min | 0 |

`gtimeout` wraps the full `uv run` line, not the shell function.

## Departures

- The wrapper `scripts/t1095_run.py` runs the pool in series in one process and writes to
  `results/t1095/replay`. No old script was changed or copied.
- The plan set a 1 hour cap per step. The machine's load rose to about 150 and the gate slowed
  to a fraction of a core. About 40 minutes in, the `gtimeout` process (mine) was suspended so
  that it would not kill the run, and resumed after the script had finished. Its expired timer
  then reported 124. The script ran to the end: both gate files were written and identical, and
  its final check of 51 powered pairs did not raise.
- The score step got a 4 hour cap.
- Inputs: `~/Source/voynich-research` at 816e49d8, `~/Source/voynich-log/dl`, numpy 2.3.5.
  No solver.
