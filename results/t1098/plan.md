# T1098 plan: does T701 reproduce on a replay of its own scripts?

Written and committed before any replay run. Rule: issue #701 (fixed). Origin/main at fc64f1b4.

## Scope

T701's committed scripts, unchanged: `scripts/t701_run.sh` and `scripts/t701_sections.py` (with the `t668_hands.py` and `t459_hands.py` they import). Seeds are in the script: `SEED = 701`, `Random(701)` restarted per group; `PYTHONHASHSEED=0` is set by `t701_run.sh`. Phases: fixture, gate, score, report (gate and score run ZL3b and IT2a as two parallel processes at nice 10, so at most 2).

No solver call, so step 4a does not apply. `git log -1 --format=%h -- solver` is 71c3a35b; it is not used. `VOYNICH_APPROX` is not touched.

## Commands

```
R=~/Source/voynich-research
D=~/Source/voynich-log/dl
OUT=results/t1098/replay
sh scripts/t701_run.sh $R $D $PWD/$OUT fixture gate score report
```

The script's own interpreter line is kept (`uv run --python ~/.local/bin/python3.14 --with numpy python -P -s -B`), not `-I`: `-I` implies `-E`, which would drop `PYTHONHASHSEED=0` that T701 set. Each phase's exit code is in `results/t1098/replay/done.txt`.

## Inputs outside the script

| Input | Source | Why |
|---|---|---|
| `results/t1098/t668/score_ZL3b.json` | copy of `results/t668/score_ZL3b.json` | the score phase reads `OUT/../t668/score_ZL3b.json` for its hand check; with OUT under results/t1098 that path is results/t1098/t668 |
| `results/t1098/replay/notes.md` | copy of `results/t701/notes.md` | the report phase appends `OUT/notes.md` |

Both are byte copies (cmp checked). No wrapper or patched script is needed. `scripts/t1098_*` is therefore not created.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
`~/Source/voynich-log/dl/ivtff/IT2a-n.txt` sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
Bibles: `~/Source/voynich-log/dl/bible` (passed as an argument; not read by the gate, score or report). voynich-research at 816e49d.

## Run time

Measured on one small step (probe in the session scratchpad, same interpreter line): fixture 0.002 s; the gate for ZL3b group 2|H (254 lines, the smallest gated group) 1.2 s for 20 plants and 20 unplanted shuffles. The largest groups are about 5 times as long, 18 groups per reading. Expected full replay: under 5 minutes. No subset is declared; the full replay is far below 1 hour of one process.

## Comparison (fixed before running)

- `cmp` byte for byte: `gate_ZL3b.json`, `gate_IT2a.json`, `score_ZL3b.json`, `score_IT2a.json`, `t701.md`, `report.log`, `gate-a.log`, `gate-b.log`, `score-a.log`, `score-b.log`, against `results/t701/`. `notes.md` is a copy and is not compared.
- Every number in `t701.md` (gate table, observed table, O/E per pair) and in F780 (`findings.csv` line 781) compared by value.
- Verdict: supported if every decisive number reproduces exactly (decisive: gate detections, O, E, p per group, per-hand verdicts); refuted if one differs, with file:line of both; undecided if a phase cannot run.
- Files over 100 kB are not committed; the JSON and markdown here are under it.
