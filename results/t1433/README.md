# T1433: recount of T059's line-edge word forms

**Verdict: supported.** All 46 deciding values match under the reviewed code's conventions and the loader as it ran when T059 was logged. The call follows: both languages have rare edge types, and B lines start with saiin, sain, sol, sar and sor.

| Cell | T059 and F072 | Recount (logged-era loader) | Committed loader | Blind pass |
|---|---:|---:|---:|---:|
| A initial rare | 5/20 | 5/20 | 5/20 | 6/20 |
| A final rare | 3/20 | 3/20 | 3/20 | 3/20 |
| B initial rare | 9/20 | 9/20 | 9/20 | 9/20 |
| B final rare | 8/20 | 8/20 | 8/20 | 8/20 |

| Reading | Deciding values matched, of 46 |
|---|---:|
| Reviewed conventions, braces deleted (judged) | 46 |
| Reviewed conventions, braces kept (committed loader) | 42 |
| Blind, braces kept | 35 |
| Blind, braces deleted | 39 |

The 46 are the report's 32 Voynich values, F072's four counts and F072's ten named words.
Under the committed loader the four differences are top-six counts or their order (`checks.csv`). No rare share or example list moves.

No value is draw-based, so every tolerance is exact. No check fails.

Timm and the 8-word-cut languages are taken as printed. The S146 cross-reference in F072 was not checked.

## What ran

Python 3.14, standard library, one process at `nice -n 10`, on `dl/ivtff/ZL3b-n.txt`.
That file is byte-identical to the copy the reviewed loader reads.

```sh
python3.14 -I -B scripts/t1433_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/run1/recount.json   # exit 0
python3.14 -I -B scripts/t1433_checks.py <scratch>/run1/recount.json results/t059.md <scratch>/run1              # exit 0
```

Both were run a second time into `run2`. `cmp` on `recount.json`, `checks.csv` and `unstated.csv` exited 0.

`blind.json` was committed and pushed before the reviewed code was opened. It was made by the script as it stood at that commit. The `blind_keep` and `blind_drop` blocks of `recount.json` repeat its values.

After the counts, the reviewed script's `report` function was run for the two Voynich texts.
With braces deleted it printed the four Voynich rows of `results/t059.md` unchanged.
The recount's line lists equal that loader's under both brace readings (4,024 and 4,023 lines with a Currier language).

## Unstated steps

Neither the report nor the task row states these. Effects are in `unstated.csv`.

| Step | Reviewed convention |
|---|---|
| Braced letters | deleted when logged, kept now |
| Words with `?` or `@nnn;` | removed before the edges are taken |
| Shortest line | 3 words |
| `<~>` | deleted without breaking words |
| Apostrophes and capitals | the word is removed |
| Rosettes page (fRos) | left out by the page-name pattern |
| Ties at 20th place | first appearance; A initial could be 5/20 or 6/20 |
| Examples column | first 8 rare types; B initial has 9, so dchedy is not listed |

## Text slips

- `results/t059.md:1` heads a column "Edge-only examples". The listed types are rare mid-line, not absent: only ychor never occurs there. For example dam occurs 18 times mid-line in A and dchor 11 times.
- `findings.csv:73` (F072) says "edge-only word forms" for the same types.
