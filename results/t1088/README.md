# T1088: replay of T599

**supported**. The committed T599 script, rerun unchanged, writes all four output files byte-identical to
`results/t599/`, and every number compared in `t599.md` and row F674 matches. The verdict is again `refuted`.

Full replay, no subset. One process, `nice -n 10`, 4 s. No pool, no solver, no wrapper, no sed-patched copy.
Plan: `plan.md`, committed (5e88821c) before the run.

## Files

| File | Logged sha256 | Replayed sha256 | Match |
|---|---|---|---|
| `t599.json` | `45ca1131988cb1a1` | `45ca1131988cb1a1` | yes |
| `controls.json` | `47f3a222f69264e6` | `47f3a222f69264e6` | yes |
| `label_joins.tsv` | `7ce3f75bd2c66dc5` | `7ce3f75bd2c66dc5` | yes |
| `t599.svg` | `209329ec2d607cac` | `209329ec2d607cac` | yes |

Hashes are shortened here. Full ones are in `replay/texts.sha256`.

## Decisive numbers

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Labels: tokens / one-offs / split | 964 / 623 / 334 | 964 / 623 / 334 | yes |
| Labels: J | 53.6% | 53.6% | yes |
| Labels: null median (95%) | 57.6% (53.1-61.9) | 57.6% (53.1-61.9) | yes |
| Labels: p | .963 | .963 | yes |
| First words: tokens / one-offs / split | 116 / 109 / 8 | 116 / 109 / 8 | yes |
| First words: J / null median / p | 7.3% / 49.5% / 1.000 | 7.3% / 49.5% / 1.000 | yes |
| Planted: replaced / J / p | 311 / 76.7% / .001 | 311 / 76.7% / .001 | yes |
| Calibration hits of 200, labels / first words | 16 / 10 | 16 / 10 | yes |
| Verdict | refuted | refuted | yes |

## All other numbers

`compare.tsv` holds 65 comparisons with 0 differences: the four files, the running-text and pool sizes, part
lengths, the 27 rows of commonest parts, the three sensitivity checks, the exploratory per-token and gallows
shares, the F674 wording and the verdict. "12 of 128 herbal pages were dropped" is not written by the script.
It was recounted with the script's own loader and matches. A number counts as matching when the replayed value,
formatted as in the text, appears verbatim in the text.

## Commands

From the worktree. Both exited 0.

```sh
nice -n 10 gtimeout 900 uv run -q --no-project --with numpy python -I -B scripts/t599_name_syllables.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1088w \
  ~/Source/voynich-log/dl results/t1088/replay

nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1088_check.py \
  . ~/Source/voynich-research ~/Source/voynich-log/dl
```

## Limits

This reruns the same code on the same data (ZL3b sha256 in `plan.md`). It shows the logged numbers reproduce,
not that the measure is right. It is not an independent reimplementation.
