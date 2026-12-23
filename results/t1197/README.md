# T1197 · Recount of T637

**Supported.** All 340 exact values and controls match, and all four draw-based values are within tolerance.
This holds under the reviewed code's parse conventions, which were fitted after a first pass.

| Check | Result |
|---|---|
| Word agreement and loss table | match |
| 12 GC shares, expectations, z, ZL shares, pass marks | match, 12 / 12 pass |
| Same with the original first word readable | match, 12 / 12 pass |
| Paragraph-first rows (6) | match |
| Within-paragraph pair counts, expectations, 20 directed pairs | match |
| GC tokens / unreadable | 36,663 / 685, match |

| Value | T637 | T1197 | Difference | Tolerance (3 SE) |
|---|---:|---:|---:|---:|
| MI z, A | 7.015 | 7.226 | 0.211 | 0.418 |
| MI z, B | 12.695 | 12.492 | 0.203 | 0.574 |
| Null MI, A | 0.31338 | 0.31317 | 0.00021 | 0.00075 |
| Null MI, B | 0.26452 | 0.26454 | 0.00002 | 0.00055 |

T1197 values pool 100,000 draws. SE is the SD over 50 batches of 2,000 draws, as fixed in [plan.md](plan.md).

## Two notes on F715

These do not change the verdict.

- The largest GC to ZL difference is 6.73% (t, later lines, A). F715 words this as "within 6.7%".
- That figure depends on how the ZL reader treats apostrophes. It drops any word holding one.
  All 12 comparisons still pass under each flip below.

| ZL reading | Largest GC to ZL difference | Comparisons passed |
|---|---:|---:|
| reviewed: words with an apostrophe dropped | 6.73% | 12 / 12 |
| apostrophe removed, word kept | 11.35% | 12 / 12 |
| every word without `?` kept | 13.00% | 12 / 12 |

## Unstated steps

T637's plan names T632's loader and T442's table. It does not state these. "Changed" counts the exact values that
move when the reviewed convention is flipped alone, out of 340. Each moved value is in [toggles.csv](toggles.csv).

| Step | Reviewed convention, used here | Flip (`--set`) | Changed | First pass |
|---|---|---|---:|---|
| Pages | `f<n>r/v` only, so `fRos` (Currier B) is skipped | `pages=all` | 99 | all pages |
| Drawing gap `<->` | splits words | `gaps=join` | 44 | same |
| ZL readable word | all a-z | `zl_word=noq` | 41 | same |
| Apostrophe | kept, so the word is unreadable | `apos=drop` | 40 | dropped |
| Paragraph start | page change, `<%>` or an `@` marker | `start=pct` | 25 | same |
| `<~>` | joins words in the line loader, splits them in T442's token reader | `tilde=split` | 8 | split |
| Start on a dropped line | lost | `carry=1` | 0 | carried |
| Whitespace in a word | line loader does not split on it | `space=split` | 0 | split |

Also taken from the reviewed code, without a flip:

- Glyphs are `cth ckh cph cfh ch sh`, else one letter.
- Section is `$L` A or B. Pages without it show as `?` in the loss table.
- The null MI SD is the population SD.
- The "All" column of the pair table counts within-paragraph pairs, equal openings included.
- The ten directed pairs are `F.all.top10` of `results/t586/t586_{A,B}.json`, in file order.

## How independent

- The first pass was pushed (f567c500) before T637's script or anything it imports was opened.
  It failed 121 of 344 checks, listed with `file:line` in [blind/checks.csv](blind/checks.csv).
- The differences come from the pages, apostrophe and `<~>` rows above. The conventions are fitted, so the exact
  match is not independent confirmation of them.
- T637's published numbers were read before the first pass, as the rule's inputs include `t637.md`.
- I held a note from T1034 that T442's reader skips `fRos`. The first pass did not use it.
- T442's pooled table is used as data. It was not relearned.
- Not rebuilt: T632's IT2a rows and enumeration check, T635's short-page fixture, and T637's `--mutate` controls.

## Run

Python 3.10.0, stdlib, one process at below-normal priority on surface-laptop-4. About 7.5 minutes a run.
Both runs exited 0 and gave byte-identical `values.csv` and `checks.csv`.

```sh
python3 -I -B scripts/t1197_recount.py DL . results/t1197
python3 -I -B scripts/t1197_compare.py . results/t1197 results/t1197/checks.csv
```

`DL` is the folder that holds `ivtff/`. For a flip, add `--set key=value --batches 2 --draws 100` and write to another
folder. Its MI z values are then not meaningful.
