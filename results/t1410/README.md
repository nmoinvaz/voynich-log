# T1410: recount of T084 (Zipf slope) and T085 (Heaps exponent)

## Verdict: refuted on one rounded value; every call stands

Under the loader as logged (letters inside `{...}` deleted), 9 of 10 values and all 4 calls match. One value fails:

* `findings.csv:84` (F083) gives the A exponent as 0.73. The value is 0.724842, which is 0.72 to two places. The report's 0.725 (`results/t084_085.md:3`) is right. 0.73 comes from rounding it a second time. The issue's hypothesis repeats .73.

The language-like and generator-like calls do not change.

| Value | Reported | Recount, logged loader | Recount, committed loader |
|---|---:|---:|---:|
| A tokens | 11,232 | 11,232 | 11,194 |
| B tokens | 23,039 | 23,039 | 22,996 |
| A Zipf slope | -1.037 | -1.037169 | -1.034235 |
| B Zipf slope | -1.216 | -1.216224 | -1.218628 |
| A Heaps exponent | 0.725 | 0.724842 | 0.733272 |
| B Heaps exponent | 0.677 | 0.677238 | 0.678893 |

The committed loader fails 7 of the 10 value rows and keeps all 4 calls. 0.73 is what it gives for A.

The language ranges and Timm values were taken as printed. Nothing is draw-based, so no standard-error tolerance applies.

## What ran

Python 3.14, `-I -B`, `nice -n 10`, one process. ZL3b sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`, the same file in `dl/ivtff` and in the research repository.

| Command | Exit |
|---|---:|
| `scripts/t1410_recount.py` (blind, twice, identical) | 0 |
| `scripts/t1410_check.py <outdir>` (twice, `cmp` identical) | 0 |
| `scripts/t1410_crosscheck.py ~/Source/voynich-research ~/Source/voynich-log/dl <scratch>` | 0 |

The plan and the blind pass were pushed before the reviewed code was opened. The blind pass kept all loci and matched all 4 calls. Of the value rows, only A's two-place exponent matched, under its braces-deleted variant.

`crosscheck.txt` is exploratory. It runs the reviewed loader and fit functions under both brace readings, and they agree with the recount to all six places.

`checks.csv` has each value with its source line. `unstated.csv` lists the unstated steps, and `effects.csv` switches them one at a time. No single switch changes a call.

## Text slips and limits

* `findings.csv:84`: A exponent 0.73 should be 0.72 (logged loader).
* `tasks.csv:86`: the hypothesis says Voynich vocabulary grows "faster than Timm's generator". It grows slower: A 0.725 and B 0.677 against Timm 0.803.
* `tasks.csv:86`: "1k-20k tokens". A has 11,232 tokens, so its fit stops at 11,000 (`results/t084_085.md:3`). Timm's stops at 10,500.
* `tasks.csv:85`: "not with Timm". A's slope is 0.047 from Timm's, inside the 0.05 margin. The call is not generator-like only because Timm is also inside the language range.
* The generator-like call for the Zipf slope could never be true. The whole margin, -1.040 to -0.940, lies inside the language range.
* `results/t084_085.md:1`: the report does not say that the slope uses the first 10,000 tokens while the Tokens column gives the full stream.
