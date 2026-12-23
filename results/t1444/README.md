# T1444: independent recount of T671 (coordinate-list test)

**Verdict: supported.** T671's Voynich row follows from its rule under the conventions of its own
code. All 17 deciding rows match to the last printed digit, and the call (not a coordinate list)
follows. The conventions were fitted from the code: the first pass, written without it, did not
reproduce the numbers.

## Deciding rows

The full list with tolerances is in [checks.csv](checks.csv). `drawn` is observed over the mean of
2,000 page shuffles. `exact` uses the analytic expectation, as `coords.py` does.

| Quantity | T671 | Exact | Drawn | Blind pass | Braces kept |
|---|---:|---:|---:|---:|---:|
| Lag 1 (not deciding) | 1.16 | 1.156 | 1.158 | 1.101 | 1.161 |
| Lag 2 | 1.41 | 1.407 | 1.407 | 1.118 | 1.409 |
| Lag 3 | 1.27 | 1.268 | 1.266 | 1.151 | 1.265 |
| Lag 4 | 1.38 | 1.381 | 1.382 | 1.174 | 1.383 |
| Lag 5 | 1.21 | 1.212 | 1.211 | 1.442 | 1.221 |
| Lag 6 | 1.27 | 1.273 | 1.274 | 1.223 | 1.270 |
| Lag 7 | 1.18 | 1.183 | 1.184 | 1.058 | 1.200 |
| Lag 8 | 1.08 | 1.083 | 1.079 | 1.095 | 1.087 |
| Lag 9 | 1.12 | 1.119 | 1.120 | 1.031 | 1.107 |
| Lag 10 | 1.25 | 1.253 | 1.252 | 1.137 | 1.267 |
| Types seen 5+ times | 391 | 391 | | 389 | 389 |
| Token share, % | 66.8 | 66.775 | | 66.14 | 66.13 |
| Line overlap | 1.22 | 1.223 | | 1.410 | 1.2253 |

- The highest ratio over lags 2 to 10 is at lag 2 (1.41).
- No lag is a peak. Types and share are nearer Macer than the gazetteer. So is the line overlap.
- The sample size (12,000) holds by construction.

## Loader

`fold.py` deletes `{...}` letters and has not changed since it was committed (ad89c981), so the
committed loader and the logged one are the same here. Keeping the letters, as T796 does elsewhere,
misses 8 rows (lags 5 and 7 to 10, types, share, overlap). The three calls still hold.

## Where the report and the code disagree

1. The report prints the line overlap in the row headed 12,000 tokens. The code computes it, and T1,
   on every paragraph page (34,820 tokens). Only T2 uses 12,000.
2. On the first 12,000 tokens the Voynich overlap is 1.42, nearer the gazetteer's 1.57 than Macer's
   1.18. That is not like for like, since the two printed controls use their full streams. F749's
   statement on line drift rests on the full-stream reading.
3. The task row tests lags 2 to 10 for a peak. The code tests 2 to 9. Lag 10 is 1.25, so nothing
   changes.

## Unstated steps

Each row reverts one adopted convention and leaves the rest. Values are exact. "Fails" counts
deciding rows out of 17.

| Step | Adopted (from the code) | Alternative | Fails | Example |
|---|---|---|---:|---|
| Loci | paragraph loci | all loci | 10 | overlap 1.35 |
| Pages | `f<n>r/v` only, so no `fRos` | all pages | 1 | lag 7 1.19 |
| `,` | breaks words | joins | 13 | types 395 |
| `<~>` | removed, words join | breaks words | 1 | types 390 |
| `{...}` | deleted | letters kept | 8 | types 389 |
| Word with a non a-z character | dropped | kept | 9 | types 390 |
| T1 pages under 12 tokens | left out | kept | 0 | no page is that short |
| T1 stream | all tokens | first 12,000 | 10 | lag 2 1.12 |
| T2 stream | first 12,000 in file order | all tokens | 4 | types 900 |
| T3 stream | all tokens | first 12,000 | 2 | overlap 1.42 |
| Same-word pairs | inside one page | across page ends | 10 | lag 2 1.40 |
| Line overlap | mean Jaccard | shared over smaller set | 1 | overlap 1.19 |

Also taken from the code, without a toggle:

- `[a:b]` takes the first reading, and other `<...>` tags are removed.
- Lines are loci with at least one readable word, numbered after the empty ones are dropped.
- Line pairs stay on one page.
- The page-shuffle expectation is analytic. No draws.

## How independent

- [plan.md](plan.md) was pushed before any count (61b3a729).
- The blind pass was pushed before `coords.py` or `fold.py` was read (c757ee57, [blind/](blind/)).
- Before it I read `coords_result.md`, the T671 row, F749, issue #1047, the T655 comments on #264 and
  the first lines of the ZL file.
- Pages, `<~>`, the 12-token floor and the three separate streams were not among the blind variants.
  They are fitted, not independent confirmation.
- `coords.py` was run once, after the judged run was pushed (6411c1c1). Its output
  ([coords_rerun.md](coords_rerun.md)) equals `coords_result.md`, line ends aside.

## Run

Python 3.10.0, standard library, one process, below-normal priority, about 2 min. Two runs are
byte-identical. Data: `ZL3b-n.txt`, SHA-256 bf5b6d4a…, the same in the ledger and research checkouts.

```sh
python3 -I -B scripts/t1444_recount.py <ivtff dir> results/t1444
python3 -I -B scripts/t1444_compare.py . results/t1444
```
