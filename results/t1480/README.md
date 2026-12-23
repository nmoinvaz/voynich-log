# T1480: independent recount of T405

**Verdict: supported.** All 40 deciding values match, and so do the three gate outcomes. Plain Latin fails its control (last-line p .002), the planted register passes, and A and B are control-failed.

This holds under conventions taken from the reviewed code. My blind pass matched only 13 of the 40.

## Deciding values

Paragraph counts and observed JS match exactly. Nulls and p are T405's value, then mine on my own draw streams.

| Text | Paragraphs | Last JS | Last null | Last p | First JS | First null | First p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Latin poured | 649 | .3170 | .2730 / .2730 | .002 / .002 | .2747 | .2729 / .2723 | .285 / .242 |
| Latin planted | 649 | .4042 | .2779 / .2780 | .002 / .002 | .2878 | .2770 / .2772 | .002 / .002 |
| Voynich ZL A | 232 | .3798 | .3145 / .3143 | .002 / .002 | .4175 | .3217 / .3216 | .002 / .002 |
| Voynich ZL B | 417 | .2676 | .2215 / .2211 | .002 / .002 | .3073 | .2227 / .2230 | .002 / .002 |

- IT2a A and B, not deciding: 14 of 14 match.
- With T405's single `Random(405)` stream, my code gives the report's table cell for cell.
- Every check, with file and line, is in `checks.csv`. None fails.
- Negative controls: the blind pass fails 27 of 40 deciding values, and targets moved off their values pass 0 of 54.

## Unstated steps

The report and task row leave these open. I used the reviewed code's convention. Effects are against that reading; `toggles/toggles.txt` has every changed value.

| # | Step | Reviewed convention | Effect of the alternative |
|---|---|---|---|
| 1 | Paragraph bounds | `<%>` or an `@` marker starts, `<$>` ends, no reset at a page change | My blind rule: 647 for 649, ZL B 415 for 417 |
| 2 | `{..}` | letters kept | deleted: ZL A last JS .3725 for .3798 |
| 3 | `<->` | splits words | joined: ZL A last JS .4065 |
| 4 | `<~>` | joins words | split: Latin last JS .3238 for .3170 |
| 5 | Words and lines | `[a:b]` first, non a-z dropped, empty lines dropped | keeping empty lines: no change |
| 6 | Word length | in glyphs (`ch`, `sh`, `cth` count 1) | in characters: ZL A last JS .3859 |
| 7 | Length bins | capped at 10 | no cap: ZL B last JS .2668 for .2676 |
| 8 | Bin weight | share of all inner words, one-sided bins in the total | shared bins only: ZL A last JS .3803 |
| 9 | Latin cleaning | w to uu, j to i, k to c, marks stripped | a-z only: no change |
| 10 | Latin pouring | into every ZL line, then cut into paragraphs | eligible paragraphs only: Latin last JS .3204 |
| 11 | Planted pool | first 300 types in alphabetical order, last 10,000 words | 300 random types: planted last JS .3986 for .4042 |
| 12 | Planting | `Random(405)`, .30 per inner word of the last line | seeds 0 to 19: .3935 to .4089 |
| 13 | Last-line null | any line but the first, against all other lines | any line: null moves by up to .008 (run with 14) |
| 14 | First-line null | any line | without the last line: Latin first p .006 for .242 |
| 15 | Draws | one stream, p = (1 + hits) / 501 | own streams: all values within tolerance |

The reviewed loader has kept `{..}` letters since before T405 was logged. There is no separate logged-era reading.

## Differs from the text

- F429 gives ZL B's last-line null as .222. The unrounded value on T405's stream is .22146, which rounds to .221. It is inside tolerance and changes no call.
- The planted pool is the alphabetically first 300 types (`a` to `breve`). T405's docstring says "drawn from the last 10,000 words", which does not say this.
- Neither the report nor the task row states the first-line null. It matters for the Latin reference: step 14.

## How independent

- The plan (888a68ef) and the blind pass (b92199d4) were pushed before I opened `t405_last_lines.py` or its imports.
- The blind pass matched ZL A's and IT A's paragraph counts and no observed JS. Its conventions were wrong in several places at once.
- The final match therefore rests on the code's conventions. It shows the values follow from them, not that they are the only reading.
- `t1480_recount.py` imports nothing from the reviewed scripts. Its null draws are its own. The planted text uses seed 405, as the plan set.
- Seen before the blind pass: T405's report, task row and F429; the rows of T408/F432, T163/F165 and F206; T408's one-line method; #627's closing comment.
- Seen in T1444 and T1454: `coords.py` and `fold.py`.

## Runs

Python 3.10.0, standard library, from the worktree root. `DL` is `../../voynich-log/dl`. All exit 0.

```sh
py -3.10 -B scripts/t1480_recount.py DL results/t1480/own
py -3.10 -B scripts/t1480_recount.py DL results/t1480/replay --set stream=replay
py -3.10 -B scripts/t1480_toggles.py DL results/t1480/toggles > results/t1480/toggles/toggles.txt
py -3.10 -B scripts/t1480_compare.py . results/t1480
```

- The blind pass is `scripts/t1480_recount.py` at b92199d4, written to `blind/`.
- Own-stream outputs are byte-identical over `PYTHONHASHSEED` 0 to 4, and replay over 0 and 1. Toggles and compare are byte-identical over two runs.
- The reviewed `js` sums over a set, so its last bits can depend on the hash seed. I did not run it.
- Recount and toggle runs were one process at below-normal priority. `t1480_compare.py` takes seconds, runs at normal priority, and ran twice beside the background chain.
