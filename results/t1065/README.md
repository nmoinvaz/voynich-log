# T1065 · Recount of T840's label word-division audit

[Issue 668](https://github.com/nmoinvaz/voynich-log/issues/668) · [Plan](plan.md) · [Checks](checks.csv) · [Unstated steps](unstated.csv) · [Keys](loci.csv)

**Supported.** An independent recount reproduces every T840 number exactly under the stated rule: 1,072 ZL3b and 945 IT2a eligible label words, 645 matched-letter keys, D = −16, and the split +156 / −8 / −5 / −16. The only parse steps I had to choose were ones the text leaves open, and every reading that changes a headline count fails it, so the match is not loose.

## Counts

| Class | Keys | ZL words | IT words | ZL gains | IT gains | Net |
|---|---:|---:|---:|---:|---:|---:|
| Missing on one side | 146 | 156 | 0 | 156 | 0 | +156 |
| Duplicate | 0 | 0 | 0 | 0 | 0 | 0 |
| Empty or unreadable | 38 | 14 | 22 | 7 | 15 | −8 |
| Different readable letters | 199 | 252 | 257 | 5 | 10 | −5 |
| Identical readable letters | 645 | 650 | 666 | 8 | 24 | −16 |
| Total | 1,028 | 1,072 | 945 | 176 | 49 | +127 |

| Identical keys | Keys | Raw difference | Length filter | D | All classes net |
|---|---:|---:|---:|---:|---:|
| Main | 645 | −11 | −5 | −16 | +127 |
| Without keys that have a comma | 621 | −22 | 0 | −22 | +105 |
| Both extra locators admitted | 645 | −11 | −5 | −16 | +128 |

Rule: supported if D ≥ 64, so T840's refutation stands. `checks.csv` has 31 rows and 0 failures (28 targets, self-copy zero, swap negates, and a per-key comparison).
Two loci fall outside T409's pattern, as T840 states: ZL3b fRos.110 `/L0` (`ZL3b-n.txt:5388`) and IT2a f89v2.26 `!Lf` (`IT2a-n.txt:3842`). See [excluded.csv](excluded.csv).

## How independent

- The recount, `scripts/t1065_recount.py`, was written from the T840 README, plan and #443 only. It imports nothing from the reviewed task.
- `plan.md` (89ccc8fb) and the blind counts (46e2753f, folder `blind/`) were pushed before I opened `scripts/t409_label_closers.py` or `results/t840/loci.csv`. I did not open `results/t1035` or `scripts/t1035_*` or `scripts/t840_*`.
- The primary reading was frozen in the plan before any run. It matched every target on the first pass, so no convention was fitted to the published totals.
- After the counts were committed I read T409's reader and compared my 1,028 keys with T840's `loci.csv`: class, raw and kept words per side agree for every key.

## Unstated steps

Each row shows the headline numbers when only that step is changed. The primary reading gives ZL 1,072, IT 945, identical keys 645, D −16, nets +156 / −8 / −5 / −16.

| # | Step | Primary reading (T409 agrees) | Alternative | ZL | IT | Identical keys | D | Nets (missing / unreadable / different / identical) | Reproduces |
|---|---|---|---|---:|---:|---:|---:|---|---|
| 1 | L locus marker | one of `@ + * = & ~`, then `L` | any marker | 1,073 | 945 | 645 | −16 | +157 / −8 / −5 / −16 | no |
| 2 | `[a:b]` | first reading | second reading | 1,071 | 945 | 644 | −16 | +154 / −7 / −5 / −16 | no |
| 3 | `<->` | becomes a dot | removed | 1,068 | 939 | 645 | −15 | +156 / −8 / −4 / −15 | no |
| 4 | `{...}` | braces removed, letters kept | contents removed | 1,076 | 945 | 640 | −16 | +157 / −5 / −5 / −16 | no |
| 5 | `@NNN;` | stays in the piece, so the piece is unreadable | removed | 1,077 | 945 | 645 | −16 | +158 / −5 / −5 / −16 | no |
| 6 | Glyph for the 2+ filter | cth ckh cph cfh ch sh, else one letter | ch and sh only | 1,072 | 945 | 645 | −16 | same | yes |
| 6 | | | every letter | 1,074 | 947 | 645 | −16 | +156 / −8 / −5 / −16 | no |
| 7 | Pages | all pages with L loci (fRos included) | only `f<n>r/v` pages | 927 | 945 | 645 | −16 | +11 / −8 / −5 / −16 | no |
| 8 | Whitespace in a label | stripped | kept | same | same | same | same | same | yes, moot |
| 9 | Data files | `dl/ivtff` | research `voynich_20261028/data` | same | same | same | same | same | yes, same md5 |
| 10 | Page and number | page before the last dot, digits after | none | | | | | | n/a |
| 11 | Empty versus unreadable | one class, as the rule says | none | | | | | | n/a |

- Step 8 is moot because every label line with internal whitespace has it inside a `<!...>` comment (13 lines, for example `f102r2.13`).
- Step 1's `any` reading is the descriptive all-locator sensitivity. It moves ZL by one word and net by +1, as T840 reports (+128).
- Steps 2 to 5 and 7 each shift counts that T840 publishes, so the text pins them. D itself holds under every reading except step 3 (−15).
- Steps 1 to 7 are measured in `unstated.csv`. T409's reader makes the same choices as my primary reading on steps 1 to 6; its marker is optional, but no label locus lacks one.

## Checks

| Check | Result |
|---|---|
| 28 published quantities, exact | 28 of 28 |
| ZL3b against itself, every class | zero net, zero gains, zero raw |
| Swap ZL and IT2a | every net, word count and D negate |
| Per-key class, raw and kept words against T840 `loci.csv` | 1,028 of 1,028 keys, 0 diffs |
| Second run | byte-identical (`cmp` over `checks.csv`, `classes*.csv`, `loci.csv`, `excluded.csv`, `unstated.csv`, both stdout files) |

No case fails, so `checks.csv` lists no `file:line`. Nothing here disagrees with the T840 text.

## Reproduction

```sh
DL="$HOME/Source/voynich-log/dl/ivtff"
python3 -I -B scripts/t1065_recount.py "$DL" results/t1065 > results/t1065/stdout.txt
python3 -I -B scripts/t1065_compare.py "$DL" results/t1065 results/t840/loci.csv > results/t1065/compare_stdout.txt
```

About 10 s each. The scripts lower their own priority on Windows and use the standard library only. The `blind/` folder holds the first pass, identical to the final `classes.csv`, `loci.csv` and `excluded.csv`.
