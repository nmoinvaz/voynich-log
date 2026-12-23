# T1057: replay of T438

**Supported.** The unchanged script writes a file byte-identical to `results/t438/t438.md`
(SHA-256 `738b9d15bfe677c6ab4c4cd133661175a8fb541c04b5b36f3e3120882d974932` for both). Every decisive number
reproduces. The whole of T438 was replayed; no subset, no patched copy.

## Tables in results/t438/t438.md

| Table | Rows | Match |
|---|---:|---|
| Vowel-length controls (R, intervals, lengths, runs) | 25 | all, byte for byte |
| Voynich (ZL and IT2a, A and B, e and i) | 8 | all, byte for byte |
| Exploratory (a), partial doubling | 18 | all, byte for byte |
| Exploratory (b), redrawn lengths | 5 | all, byte for byte |
| Exploratory (c), runs of 3+ | 9 | all, byte for byte |
| Lowest control R and verdict line | 2 lines | yes |

## Numbers in F493

| Quantity | Logged | Replayed | Match |
|---|---|---|---|
| Control R range | .56-.82 | .557-.818 | yes |
| Lowest, highest control | .557 (Hungarian u), .818 | .557 (Hungarian u), .818 | yes |
| Voynich R range | .09-.18 | .087-.175 | yes |
| e A, ZL/IT | .141/.130 | .141/.130 | yes |
| e B, ZL/IT | .170/.175 | .170/.175 | yes |
| i A, ZL/IT | .139/.144 | .139/.144 | yes |
| i B, ZL/IT | .087/.090 | .087/.090 | yes |
| redraw f .5 | .165-.220 (.17-.22) | .165-.220 | yes |
| redraw f .75 | .037-.053 | .037-.053 | yes |
| Hungarian e, q .25: R, doubled | .15, 12% | .153, 11.8% | yes |
| Voynich e runs of 2+ | 28-34% | 29.35-33.68% | **no, lower end** |
| Voynich i runs of 2+ | 58-78% | 57.32-78.24% (ZL only: 57.93-77.85%) | ZL only |
| Voynich runs of 3+ | 2-3.5% | 2.08-3.52% | yes |
| Length texts, runs of 3+ | at most .06% | at most .064% (every vowel cell) | yes |

The last four rows quote numbers that `t438.md` prints only rounded or in part. They come from
`scripts/t1057_text_check.py` (output in `text_check.md`), written after the replay and using T438's loaders.

## Disagreements with the text

Both are wording slips in F493 and do not touch the rule or the verdict.

- `findings.csv:494` says Voynich e runs are doubled in 28-34%. The four cells (ZL and IT2a, A and B) give
  29.35-33.68%, so the range should read 29-34%.
- The same line says i runs are 58-78%. That holds for ZL. IT2a B is 57.32%, so both transcriptions give 57-78%.

## Commands

From the worktree root. Inputs: research checkout 816e49d8, `~/Source/voynich-log/dl`. Python 3.14.7, one
process at nice 10.

| Command | Exit |
|---|---:|
| replay (below), 436 s | 0 |
| `cmp results/t438/t438.md results/t1057/replay/t438.md` | 0 |
| text check (below) | 0 |

```sh
nice -n 10 gtimeout 3600 uv run -q --no-project python -I -B scripts/t438_vowel_length.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1057_work \
  ~/Source/voynich-log/dl results/t1057/replay/t438.md
nice -n 10 gtimeout 600 uv run -q --no-project python -I -B scripts/t1057_text_check.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1057_work \
  ~/Source/voynich-log/dl results/t1057/text_check.md
```

## Limits

The replay shows the script gives the same output on the current data. It is not an independent recount.
The shared loader's handling of `<~>` (F974) was left as T438 ran it.
