# T1076: does T558 reproduce on a replay of its own scripts?

**Verdict: supported.** All seven output files of T558 are byte-identical on replay, and every number in findings row F631
matches.

Full replay, no subset. `scripts/t558_it2a_split.py` ran unchanged, with no patch and no path fix. The only new script is
`scripts/t1076_time.py`, which times one small step and prints no result. No bug stopped the run.

T558 ran on voynich-sprite (Linux). This replay ran on macOS 27.2.1 arm64 with Python 3.14.10 and numpy 2.5.5.

## Files

`cmp` of `results/t1076/replay/` against `results/t558/`. The count is of numeric tokens in the file.

| File | Numbers | sha256 (first 12) | Against `results/t558/` | Against `results/t540/` |
|---|---:|---|---|---|
| `controls.md` | 113 | 46ede7caff74 | identical | |
| `t558.json` | 221 | 0f445a977f5a | identical | |
| `t558.md` | 573 | 53e704ba3c31 | identical | |
| `run.log` | 988 | e04e971b7803 | identical | |
| `zl_t540/controls.md` | 68 | 0c96d77041a0 | identical | identical |
| `zl_t540/t540.json` | 217 | 14250ca5c0b4 | identical | identical |
| `zl_t540/t540.md` | 415 | e03df80fcdda | identical | identical |

`results/t558/plan.md` is a hand-written input and is not regenerated.

## Findings row F631

| Quantity | F631 | Replay | Where in `replay/` |
|---|---:|---:|---|
| Top boundary, IT2a B | 3\|5 | 3\|5 | `t558.md:75` |
| Share at 3\|5, IT2a B | 17.7% | 17.7% | `t558.md:57` |
| Share at 3\|5, ZL B | 15.5% | 15.5% | `zl_t540/t540.md:44` |
| p against random cuts, IT2a B | .0001 | .0001 | `t558.md:53` |
| p against random cuts, ZL B | .0001 | .0001 | `t558.md:78` |
| IT2a A share at 3\|5 | 12.2% | 12.2% | `t558.md:34` |
| IT2a A p(max) | .84 | .8395 | `t558.md:34` |
| Random joins at 3\|5, IT2a B | 22.1% | 22.1% | `t558.md:111` |
| Random joins at 3\|5, ZL B | 18.5% | 18.5% | `zl_t540/t540.md:71` |
| IT2a B split regular one-off words | 388 | 388 | `t558.md:74` |
| ZL B split regular one-off words | 475 | 475 | `t558.md:74` |
| Shared between the two | 288 | 288 | `t558.md:90` |
| Null max share median, IT2a B | 9.3% | 9.3% | `t558.md:53` |
| Null max share 99th pct, IT2a B | 12.4% | 12.4% | `t558.md:53` |
| Slot classifier, IT2a minus ZL | within 1 point | -0.5, +0.2, -0.2, +0.6 | `t558.md`, premise table |
| T540's ZL result reproduced | yes | `t540.json` identical | `t558.md:7` |
| Planted fixed boundary found, IT2a A | yes | 3\|6 at 49.0%, p .0005 | `controls.md`, 4A |
| Planted fixed boundary found, IT2a B | yes | 3\|8 at 38.7%, p .0005 | `controls.md`, 4B |

F631's "A stays at chance (12.2%, p .84)" is the p of A's largest share. The p of 3\|5 itself in IT2a A is .0001
(`t558.md:38`). This is a point of wording, not a replay difference.

## Commands

From the worktree root. `D=~/Source/voynich-log/dl`, `S` is the session scratch folder.

```sh
ARGS="$HOME/Source/voynich-research $D/bible $S/work $D $S/time $D"
TMPDIR=$S/tmp nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1076_time.py $ARGS                  # exit 0

ARGS="$HOME/Source/voynich-research $D/bible $S/work $D results/t1076/replay $D"
TMPDIR=$S/tmp nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B \
  scripts/t558_it2a_split.py $ARGS > results/t1076/replay/run.log 2>&1                                                 # exit 0, 10 s

for f in controls.md t558.json t558.md run.log zl_t540/controls.md zl_t540/t540.json zl_t540/t540.md; do
  cmp results/t558/$f results/t1076/replay/$f; done                                                                    # exit 0 each
for f in controls.md t540.json t540.md; do cmp results/t540/$f results/t1076/replay/zl_t540/$f; done                   # exit 0 each
```

## Input data

| File under `dl/ivtff/` | sha256 |
|---|---|
| `IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
