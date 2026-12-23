# T1054: replay of T478

## Verdict: supported

T478's logged numbers (F794) reproduce. `t478.md`, `t478.json`, all 8 `runs_*.json` and all 80 generated text
hashes are byte-identical. The replayed verdict is `refuted`, as logged.

Some full-precision floats differ in the last digit (at most 1.6e-15 relative). None changes a printed number.
One of them is a value the plan listed as decisive: Latin planted z in section A is 49.65876265382617 in
`results/t478/L.json:31` and 49.65876265382616 in `results/t1054/replay/L.json:31`. Both are logged as 49.7, and
L decides nothing in T478. I read this as a reproduction. A full-precision reading of the plan would flag that
one value.

The likely cause is the platform: T478 ran on an x86 sprite, this replay on arm64. I did not test that.

The ledger already held a partial check: F794 and issue #94 record a rerun on the coordinator Mac.

## Decisive numbers

| Number | T478 (F794) | Replay | Equal |
|---|---:|---:|---|
| Verdict | refuted | refuted | yes |
| Unfitted rows met, the pair | 2 | 2 | yes |
| Unfitted rows met, p .25 | 2 | 2 | yes |
| Unfitted rows met, p .5 | 3 | 3 | yes |
| Unfitted rows met, p 1 | 2 | 2 | yes |
| Fitted cells kept / slipped / lost, p .25 | 23 / 0 / 1 | 23 / 0 / 1 | yes |
| Fitted cells kept / slipped / lost, p .5 | 20 / 1 / 3 | 20 / 1 / 3 | yes |
| Fitted cells kept / slipped / lost, p 1 | 12 / 1 / 11 | 12 / 1 / 11 | yes |
| Lowest reader recovery (p 1, A) | 98.82% | 98.82% | yes |
| p 0 texts equal to T595 | 10 of 10 | 10 of 10 | yes |
| T606 values differing | 0 of 29 | 0 of 29 | yes |
| Latin as is z, A / B | 45.7 / 65.9 | 45.7 / 65.9 | yes |
| Latin planted z, A / B | 49.7 / 81.4 | 49.7 / 81.4 | yes |
| Habit would change the spelling, p 1, A / B | 49% / 47% | 49.0% / 47.4% | yes |

F794 also says "44 generated files identical". That counts the earlier rerun, so it is not compared here. The
80 hashes above cover the generated texts.

## Every file

`compare.tsv` lists every compared value: file, key, T478, replay, equal.

| File | Bytes | Values compared | Differ | Largest relative difference |
|---|---|---:|---:|---:|
| `L.json` | differs | 230 | 4 | 2.9e-16 |
| `books_p000.json` | differs | 235 | 4 | 1.4e-15 |
| `books_p025.json` | differs | 235 | 4 | 1.6e-15 |
| `books_p050.json` | differs | 235 | 2 | 2.4e-16 |
| `books_p100.json` | differs | 235 | 2 | 4.1e-16 |
| `control_t606_voynich.md` | identical | 73 | 0 | - |
| `logs/gen_A_controls_0.log` | identical | 20 | 0 | - |
| `logs/gen_A_write_0.25.log` | identical | 20 | 0 | - |
| `logs/gen_A_write_0.5.log` | identical | 20 | 0 | - |
| `logs/gen_A_write_1.log` | identical | 20 | 0 | - |
| `logs/gen_B_controls_0.log` | identical | 20 | 0 | - |
| `logs/gen_B_write_0.25.log` | identical | 20 | 0 | - |
| `logs/gen_B_write_0.5.log` | identical | 20 | 0 | - |
| `logs/gen_B_write_1.log` | identical | 20 | 0 | - |
| `logs/score_L.log` | differs | 78 | 2 | 2.9e-16 |
| `logs/score_report.log` | identical | 655 | 0 | - |
| `logs/score_rows_p000.log` | identical | 10 | 0 | - |
| `logs/score_rows_p025.log` | identical | 10 | 0 | - |
| `logs/score_rows_p050.log` | identical | 10 | 0 | - |
| `logs/score_rows_p100.log` | identical | 10 | 0 | - |
| `logs/score_voy.log` | identical | 2 | 0 | - |
| `runs_A_p000_controls.json` | identical | 60 | 0 | - |
| `runs_A_p025_write.json` | identical | 167 | 0 | - |
| `runs_A_p050_write.json` | identical | 175 | 0 | - |
| `runs_A_p100_write.json` | identical | 195 | 0 | - |
| `runs_B_p000_controls.json` | identical | 120 | 0 | - |
| `runs_B_p025_write.json` | identical | 234 | 0 | - |
| `runs_B_p050_write.json` | identical | 239 | 0 | - |
| `runs_B_p100_write.json` | identical | 255 | 0 | - |
| `t478.json` | identical | 177 | 0 | - |
| `t478.md` | identical | 655 | 0 | - |
| `t478.svg` | differs | 344 | 3 | - |
| `voynich_t606.json` | differs | 48 | 2 | 1.6e-16 |

Text hashes: 80 of 80 match.
Values in compare.tsv: 4927.

The differences:

- `L.json`, `books_*.json`, `voynich_t606.json`, `logs/score_L.log`: last-digit floats.
- `t478.svg`: only the host footnote (`AMD EPYC` in T478, this Mac in the replay).

## Commands and exit codes

Run from `~/Source/voynich-research`, with `R` the worktree:

    bash $R/scripts/t1054_run_all.sh        # exit 0
    python3.14 -I -B $R/scripts/t1054_compare.py   # exit 0

| Stage | Command | Exit | Finished |
|---|---|---:|---|
| gen | `t1054_run_gen.sh` | 0 | 17:45:43 |
| voy | `t1054_run_score.sh voy` | 0 | 17:46:25 |
| rows p000 | `t1054_run_score.sh rows p000` | 0 | 17:48:56 |
| rows p025 | `t1054_run_score.sh rows p025` | 0 | 17:48:57 |
| rows p050 | `t1054_run_score.sh rows p050` | 0 | 17:51:32 |
| rows p100 | `t1054_run_score.sh rows p100` | 0 | 17:51:33 |
| L | `t1054_run_score.sh L` | 0 | 17:52:03 |
| report | `t1054_run_score.sh report` | 0 | 17:52:03 |

Full scope, no subset, at most 2 processes at nice 10. The changed copies are listed in `plan.md`. No old script
was edited, and `results/t478/` was not written.
