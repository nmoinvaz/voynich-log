supported

# T1156: replay of T588

Issue #759. T588's `pages` and `controls` stages, rerun unchanged, give every logged file byte for byte and every number
in `results/t588/t588.md` and F660. The stop verdict (control-failed) reproduces. The replay was full: `grid` and
`verdict` never ran in T588, because its controls failed, and were not run here. Plan: `plan.md`.

## Files

| Replayed file in `replay/` | Against `results/t588/` |
|---|---|
| `pages.json` | identical |
| `voynich.json` | identical |
| `controls.json` | identical |
| `controls.md` | identical |
| `controls.log` | identical to `run.log` |

The page lists in `replay/pages.log` equal the four lists in `results/t588/plan.md`.

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| T581 B seed 910, lines and layout | byte-identical | byte-identical | yes |
| Reader, against 98.5% | 99.2935% | 99.2935% | yes |
| Shared, edges changed, over limit | 0, 0, 0 | 0, 0, 0 | yes |
| Whole-section values equal T581's | yes | yes | yes |
| Traits differing, A | 1 (drift) | 1 (drift) | yes |
| Traits differing, B | 3 (word MI, near, types) | 3 (word MI, near, types) | yes |
| Other direction, A / B | 1 / 2 | 1 / 2 | yes |
| Pages, A half 1 / half 2 | 78 / 36 (114) | 78 / 36 (114) | yes |
| Pages, B half 1 / half 2 | 38 / 44 | 38 / 44 | yes |
| Words, A whole / 1 / 2 | 11,194 / 7,776 / 3,418 | 11,194 / 7,776 / 3,418 | yes |
| Words, B whole / 1 / 2 | 22,996 / 8,689 / 14,307 | 22,996 / 8,689 / 14,307 | yes |
| B half 1 words in quire 13 | 6,786 (78%) | 6,786 (78.10%) | yes |
| B half 2 words in quire 20 | 10,820 (76%) | 10,820 (75.63%) | yes |
| B word-pair MI, whole / 1 / 2 | +.082 / +.122 / +.063 | +.082 / +.122 / +.063 | yes |
| B near-repeat, whole / 1 / 2 | 29.4 / 20.9 / 35.7% | 29.4 / 20.9 / 35.7% | yes |
| B types per 10k, whole / 1 / 2 | 2,307 / 2,218 / 2,916 | 2,307 / 2,218 / 2,916 | yes |
| B bands around half 1 | .031 / .052 / 554 | .031 / .052 / 554 | yes |
| A edge excess, whole / 1 / 2 | +.138 / +.139 / +.146 | +.138 / +.139 / +.146 | yes |
| B edge excess, whole / 1 / 2 | +.250 / +.277 / +.240 | +.250 / +.277 / +.240 | yes |
| Split share A, whole / 1 / 2 | 33.2 / 26.7 / 25.9% | 33.2 / 26.7 / 25.9% | yes |
| Split share B, whole / 1 / 2 | 41.2 / 32.9 / 31.9% | 41.2 / 32.9 / 31.9% | yes |
| A drift rho and p, half 1; half 2 (not decisive) | +.29, .005; +.14, .109 | +.29, .005; +.14, .109 | yes |

The other trait values in the report's tables are covered by the byte comparison of `voynich.json` and `controls.md`.

## Commands

From the worktree root. `D=~/Source/voynich-log/dl`, `W` is an empty scratch folder.

```sh
ARGS="~/Source/voynich-research $D/bible $W $D results/t1156/replay $D"
for stage in pages controls; do
  PYTHONHASHSEED=0 gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -P -s -B \
    scripts/t1156_one_worker.py scripts/t588_section_habits.py $ARGS $stage > results/t1156/replay/$stage.log 2>&1
done
python3 -I -B scripts/t1156_compare.py > results/t1156/replay/compare.txt
```

| Command | Exit |
|---|---:|
| `pages` | 0 |
| `controls` | 0 (prints `control-failed`, as logged) |
| `t1156_compare.py` | 0 |

Python 3.14.7, numpy 2.5.5. ZL3b-n.txt SHA-256 `bf5b6d4a...afc`, research checkout at 816e49d8. The run took about a
minute with one worker.

`scripts/t1156_one_worker.py` holds the script's two-worker pool to one. No old script was changed or patched, and no
solver was used.

## Disagreements with the text

None.
