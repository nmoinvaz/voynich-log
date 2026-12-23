# T1066 · Did the drawing-gap controls fail as reported?

**Supported.** Every primary control reproduces. T738 remains undecided.
Even the most sensitive cell found the planted change in only 12 of 20
copies. The rule required 16. No observed drawing-gap contrast or
secondary arm was computed.

| Reading | Section | Edge after or before gap | Targets | Line D | Raised hits | Unraised hits |
|---|---|---|---:|---:|---:|---:|
| ZL3b | A | First after | 197 | +.18145 | 5 | 1 |
| ZL3b | A | Last before | 407 | +.01119 | 0 | 0 |
| ZL3b | B | First after | 160 | +.14769 | 2 | 0 |
| ZL3b | B | Last before | 176 | −.24497 | 7 | 0 |
| IT2a | A | First after | 210 | +.18456 | 2 | 0 |
| IT2a | A | Last before | 429 | −.04118 | 2 | 1 |
| IT2a | B | First after | 162 | +.15818 | 5 | 2 |
| IT2a | B | Last before | 171 | −.35196 | 12 | 0 |

[Checks](checks.csv) · [Scales and controls](controls.csv) · [Synthetic copies](copies.csv)

Line D measures the first or last word against its line-mates on
continuing lines, in units of the section's population word-length SD.
It determines the sign and size of the plant. Only sorted segment lengths
enter the gap simulations. Half the line D is added to every simulated
contrast. Since all contrasts shift by the same amount, each bootstrap
mean and percentile shifts by that amount too.

## Unstated steps

I counted five plan defects. These conventions reproduce the delegated
loaders and gate procedure.

| Step | Convention |
|---|---|
| Loci | Use numeric P loci on numbered folio faces with A or B headers. The line-scale reader admits slash and exclamation locators. The segment reader omits both. |
| Text and length | Take first alternatives and brace contents, split commas and periods. The scale reader splits both drawing markers. The segment reader splits `<->` and strips `<~>`. Count cth, ckh, cph, cfh, ch and sh as single glyphs. |
| Segments | Ignore empty chunks. Attach an unreadable outer chunk to its neighbor. A break needs a readable word somewhere on each side. Require the target slot itself to be readable. A segment between two gaps can contribute both targets. |
| Scale sample | Use interior frequencies within each reading and section. With both boundary words readable, infer a split if the lower opener is unseen or the concatenation is more frequent than the opener. Exclude the upper line and trim the lower opener. Require a continuing line, readable end, readable next opener and four readable words. For the first contrast require a readable first remaining slot. |
| Sampling | Shuffle sorted lengths in file order and use slot zero for either edge. Index pages by first appearance. Draw pages with replacement using a separate Random(738) stream. Reuse draws across trials and weight by target count. |

The intervals in the copy table are the 2.5th and 97.5th percentiles of
2,000 whole-page resamples. Detection requires exclusion of zero in the
direction of that cell's line trait. Noisy hits use the same rule before
the shift.

## Independence and replay

I wrote T667, T693 and T793. I checked conventions in T738 and the
earlier line helpers. The reader, split filter and resampler here use
only the standard library. No reviewed scripts were imported.

[Plan](plan.md) and [synthetic checks](toy.csv) were frozen at
`a0c9812e` before any counts. Dropping the middle segment of the
two-gap toy failed as intended. Replay matched every CSV byte for byte.

Set `DATA` to the directory containing `ivtff/` and run from the worktree root.

```sh
nice -n 10 python3 -I -B scripts/t1066_recount.py --toy
nice -n 10 python3 -I -B scripts/t1066_recount.py
nice -n 10 python3 -I -B scripts/t1066_recount.py --verify
```

The negative check must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1066_recount.py --mutate
```
