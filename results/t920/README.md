# T920 · Independent recount of T895

[Issue 523](https://github.com/nmoinvaz/voynich-log/issues/523). Plan: `plan.md`, committed as `7bff4af4` before any check.

## Verdict

**Supported.** From `plan.md` and `README.md` of T895 and T865's reader plan, with two of my own first
conventions replaced (see below), the recount reproduces every row of `results/t895/results.csv` and
`reader.csv`. 86 checks, 0 fail, at 10,000 draws. Pair counts, dropped pairs and observed values match
exactly. Excess, null mean, null sd, upper and p match within Monte Carlo error. The calls match.

| Arm | ZL3b excess | IT2a excess | Pairs ZL / IT2a (dropped) | p ZL / IT2a | Call |
|---|---:|---:|---|---|---|
| length | +.0891 | +.0883 | 28663 / 28404 (1510 / 1451) | .0001 / .0001 | supported |
| first | +2.80% | +3.20% | same | .0238 / .0096 | undecided |
| last | +2.45% | +2.23% | same | .0019 / .0049 | refuted |
| gallows | +18.76% | +18.82% | same | .0001 / .0001 | supported |

T895: length +.0890 / +.0882, gallows +.1874 / +.1880, first +.0275 / +.0319, last +.0243 / +.0223.
The sha256 of both transcriptions matches `results/t847/sources.csv`. `reader.csv` (196 pages, 4023 lines,
34196 and 33878 tokens, 30173 and 29855 in-line pairs, 4376 and 4369 strata, 918 and 922 of one) matches.

## Unstated steps

The plan's first convention failed for two steps. Both were found by the first run (36 of 86 checks
failing at 30 draws), and the alternative was then taken as the first convention. They are chosen by T895's
numbers, so those numbers cannot also confirm them. The reader, strata and every other count did not
need any change.

`unstated.csv` reruns once per alternative at 1,000 draws and counts failing checks (of 86).

| # | Step | Convention used (reproduces) | Alternative | Fails |
|---|---|---|---|---:|
| U1 | Near pairs in a draw | judged on each draw | slots dropped as in the manuscript | 30 |
| U2 | Non `[a-z]+` token | dropped, neighbors adjacent | line cut there | 22 |
| U3 | One-word line position | first | last | 2 |
| U4 | Strata hold | every kept token | tokens of lines with two or more words | 2 |
| U5 | Length correlation | moments over all kept tokens | pair-end moments | 6 |
| | | | token moments over pair ends | 6 |
| U6 | Gallows kind | set, pair shares if sets meet | first gallows glyph only | 8 |
| U7 | Band counts | all kept tokens | tokens in lines with two or more words | 4 |
| U8 | p | (1 + k)/(1 + D) | k/D | 0 |
| U9 | Edit distance on | glyph tokens (ch, sh, one letter) | letters | 42 |
| U10 | Locus suffix | all P loci | drop suffix loci | 0 |

Changed after the first run:

* U9. The plan had letters. Letters give 1372 dropped pairs in ZL3b (T895: 1510). Glyph tokens give 1510.
  206 pairs differ between the two. Example: ZL3b-n.txt:6404, `chol` and `cphol` are one letter apart
  but two glyph edits apart.
* U5. The plan had pair-end moments. They give observed length .10575 (T895: .10350). Mean and variance
  over all kept tokens, with covariance about that mean, give .10350 and .10878 exactly.

Judgments:

* U8 and U10 do not change a number. U3 and U4 fail 2 checks each, the first at ZL3b's count of strata of one (917 or 919 against 918).
* U1, U2, U5, U6, U7 and U9 matter.
* U7 fails 4 checks, the first at ZL3b's strata count (4382 against 4376).

## Beside, not decisive

The gate (plants and 200 copies) draws from T895's seeds and was not rerun. The lag, Bible, Timm, Naibbe and
beside tables were not recounted.

## Limits

* Draws: 10,000 for the main run, as T895. The sweep used 1,000.
* Excess, null mean and upper are compared within a tolerance of `.0005 + 3 sd sqrt(1/D + 1/10000)`.
  p is compared within a binomial bound. T895's draws are not reproducible without its seeds.
* U5 and U9 were fitted to T895's numbers. A different reading of "correlation of glyph lengths" that
  also gives .10350 and .10878 would pass as well.
* No decoding was attempted.

## Replay

```sh
python3 -I -B scripts/t920_recount.py ~/Source/voynich-log/dl results/t920 --draws=10000
PY=python3 bash scripts/t920_unstated.sh ~/Source/voynich-log/dl results/t920/unstated.csv 1000
```

One main run takes about 18 minutes. Two runs gave byte-identical `score.csv`, `checks.csv` and `reader.csv`.
The sweep was run once.
