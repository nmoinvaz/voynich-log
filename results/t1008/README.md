# T1008: replay of T620

**supported.** T620's logged numbers reproduce. The replayed table file is byte-identical to
`results/t620/t620.md` (SHA-256 `110c248c...f179df`), with full scope and no subset.
This says nothing new about the manuscript: F690 stays undecided.

## Compared numbers

The byte comparison covers every number in `t620.md`, including all 30 rows of the two gap tables.
The rows below list the numbers quoted in the F690 row and in `results/t620/README.md`.

| Number or statement | Logged | Replayed (ZL3b-n; IT2a-n) | Match |
|---|---|---|---|
| Whole table file | `t620.md` | identical, python3 and uv | yes |
| Peak gap | f75v/f76r | f75v/f76r; f75v/f76r | yes |
| t O/E before the peak | .735 | .735; .732 | yes (ZL3b-n) |
| t O/E after the peak | 1.117 | 1.117; 1.118 | yes (ZL3b-n) |
| Order p | .053 | .0533; .0494 | yes (ZL3b-n) |
| Location p, quire | .47 | .4667; .4667 | yes |
| Location p, section | .13 | .1333; .1333 | yes |
| Location p, either | .27 | .2667; .2667 | yes |
| Eligible transitions (quire, section, either) | "3-4" | 3, 2, 4; 3, 2, 4 | see note 2 |
| Pages | 46 | 46; 46 | yes |
| Leaves | 22 | 22; 22 | yes |
| Slots | 3,662 | 3662; 3659 | yes (ZL3b-n) |
| Gaps | 15 | 15; 15 | yes |
| Half ratios | .73/1.14 | 0.73/1.14; 0.73/1.14 | yes |
| Planted hits of 20 | 20 | 20; 20 | yes |
| False positives of 20 | 0 | 0; 0 | yes |
| Eligible positions crossing a boundary | 4 of 15 | 4 of 15; 4 of 15 | yes |
| Illustration label at f75v, f76r, f76v | B, T, B | B, T, B; B, T, B (headers) | yes |
| Quire across the peak | M continues | M, M; M, M | yes |
| No-plant mutant | stops at first source, no detections | ZL3b-n 0 hits, 0 false, stops before scoring | yes |
| Decision | alignment undecided | alignment undecided | yes |

## Disagreements with the text

No decisive number differs. Two points of wording in the F690 row (`findings.csv`):

1. It quotes ZL3b-n values without naming the transcription. IT2a-n has order p .0494, which is
   under .05, while the row says the test "only nears significance". The fixed cutoff was .01, so
   the verdict does not change.
2. "3-4 eligible quire or section transitions" fits quire (3) and either (4). Section alone has 2.

## Commands

From the worktree root, at `nice -n 10`, each capped with `gtimeout 600`.

```sh
ARGS="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
python3 -I -B scripts/t620_drift.py $ARGS > results/t1008/replay/t620.md          # exit 0
uv run -q --no-project --with numpy python -I -B scripts/t620_drift.py $ARGS > results/t1008/replay/t620_uv.md   # exit 0
python3 -I -B scripts/t620_drift.py $ARGS --mutate=no-plant > results/t1008/replay/mutant.txt   # exit 1, expected
cmp results/t620/t620.md results/t1008/replay/t620.md                             # exit 0
cmp results/t620/t620.md results/t1008/replay/t620_uv.md                          # exit 0
```

(`$ARGS` is split into four arguments; in zsh use an array.)

python3 was 3.14.5 and uv's Python 3.14.7. The script chain uses the standard library only.
No old script was changed, and no wrapper or patched copy was needed. Inputs and their hashes are
in [plan.md](plan.md).
