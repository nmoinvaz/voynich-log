# T1185: replay of T787

## Verdict: supported

T787's committed scripts, rerun unchanged, reproduce every decisive number. 11 files from the gate, score and report steps are byte-identical. `t787.svg` differs only in the line that names the host. The call is again **sheet**: pooled S 792 against a base 1 bar of 811.9 and a base 2 bar of 1,299.

One number outside the decisive set does not reproduce. `results/t787/plan.md:7` says B at base 1 reached **17 of 20** with a 20% plant. The committed `gate` (`scripts/t787_sheet.py:87`) gives **20 of 20** (`results/t1185/replay/logs/beside.log:8`). That figure came from plant tuning before the rule was fixed, and no command for it was committed, so the cause is unknown. It does not touch the gates or the call, which use a 25% plant.

The replay shows that the numbers repeat. It does not test T787's caveats: the thin base 1 margin, and that sheet and quire position are not told apart.

## Files against results/t787

| File | Result |
|---|---|
| `REPORT.md` | identical |
| `counts.json` | identical |
| `gate_1_A.json` | identical |
| `gate_1_B.json` | identical |
| `gate_1_pooled.json` | identical |
| `gate_2_A.json` | identical |
| `gate_2_B.json` | identical |
| `gate_2_pooled.json` | identical |
| `logs/gate.log` | identical |
| `logs/score.log` | identical |
| `score.json` | identical |
| `t787.svg` | differs only in the machine line (line 50) |

## F879 against the replay

| F879 quantity | F879 | Replay | Result |
|---|---|---|---|
| pooled S | 792 | 792 | same |
| pooled base 1 bar | 811.9 | 811.9 | same |
| pooled base 1 mean | 858.9 | 858.9 | same |
| pooled S against base 1 mean | -7.8% | -7.8% | same |
| sheets | 26 sheets | 26 sheets | same |
| pooled base 2 bar | 1,299 | 1,299 | same |
| pooled base 2 mean | 1,443 | 1,443 | same |
| A S | A 477 | A 477 | same |
| A base 1 bar | 494.6 | 494.6 | same |
| B S | B 315 | B 315 | same |
| B base 1 bar | 295.8 | 295.8 | same |
| cross-leaf S | 530 | 530 | same |
| cross-leaf base 1 bar | 543.2 | 543.2 | same |
| same-leaf S | 262 | 262 | same |
| same-leaf base 1 bar | 249.8 | 249.8 | same |
| gates passing at 20 | every gate 20 of 20 | every gate 20 of 20 | same |
| sheets alone under base 1 | 9 of 26 | 9 of 26 | same |

## Beside, not decisive: numbers in T787's plan.md

| Quantity | plan.md | Replay | Result |
|---|---|---|---|
| Sheets before the innermost drop | 34 | 34 | same |
| Page size min, median, max (lines) | 6, 13, 53 | 6, 13, 53 | same |
| B, base 1, 15% plant | fails | 12/20, fails | same |
| B, base 1, 20% plant | 17 of 20 | 20/20 | **differs** |
| B, base 1, 25% plant | passes | 20/20 | same |

## Not replayed

F879 also cites six selftest mutants and a counts-only neighbor-sheet follow-up (1-2 of 20, pulls of about 50%, 75% and 8%). Neither has a committed script.

## Commands

| Command | Exit |
|---|---|
| `bash scripts/t1185_run.sh` | 0 |
| `python3.14 -I -B scripts/t787_sheet.py ~/Source/voynich-log/dl/ivtff results/t1185/replay selftest` | 0 |
| `python3.14 -I -B scripts/t787_sheet.py ~/Source/voynich-log/dl/ivtff results/t1185/replay gate` | 0 |
| `python3.14 -I -B scripts/t787_sheet.py ~/Source/voynich-log/dl/ivtff results/t1185/replay score` | 0 |
| `python3.14 -I -B scripts/t787_report.py results/t1185/replay` | 0 |
| `python3.14 -I -B scripts/t1185_beside.py ~/Source/voynich-log/dl/ivtff` | 0 |
| `python3.14 -I -B scripts/t1185_compare.py` | 0 |

No old script was changed or patched. Scripts added: `t1185_run.sh`, `t1185_time.py`, `t1185_beside.py`, `t1185_compare.py`. `t1185_beside.py` was corrected after the plan commit and before its first run: its way of keeping the innermost sheets would not have worked. Hashes of the replayed files are in `replay/texts.sha256`.
