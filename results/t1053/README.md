# T1053 · Independent recount of the T750 power check

**Supported.** Both readings reproduce the failed gate. T750 stays
**undecided**. The check had to detect the planted increase in at least
16 of 20 copies in each reading. Neither cleared that bar. This leaves
open whether line length explains the extra doubtful spaces on long
paragraph-final lines. No observed ratio or plant-size sweep was computed.

| Reading | Pages | Long final gaps | Marks | Movable gaps | Raised calls | Unraised calls |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 206 | 752 | 90 | 700 | 14/20 | 0/20 |
| GC2a | 206 | 1,216 | 133 | 1,153 | 14/20 | 0/20 |

[Checks](checks.csv) · [Controls](controls.csv) · [Synthetic copies](copies.csv)

The plant raises the per-gap rate by a factor of 1.3. Recomputing the
expectation from the new stratum total absorbs part of that change. The
mean ratios on synthetic copies match the original table at its precision.

| Reading | Raised | Unraised |
|---|---:|---:|
| ZL3b | 1.245 | 1.017 |
| GC2a | 1.233 | 1.041 |

A call requires the lower endpoint of a 95% whole-page bootstrap
interval to exceed one. Each interval uses 2,000 resamples. The control
function receives only counts of all gaps, marks and long-final gaps
by stratum. It never receives the observed long-final mark count.

## Unstated steps

I counted five conventions that the T750 plan delegates to earlier code.

| Step | Convention used |
|---|---|
| Frame | T442 accepts numeric folio faces with an optional panel digit and numeric P loci. Match GC to ZL by page and number. Use each reading's own sequence for paragraph flags before exclusions. |
| Paragraphs | Page changes, @, a start marker or a previous end marker open a paragraph. A one-line paragraph has its own role and stays outside the final group. |
| Word slots | Use first bracket choices, preserve brace contents and drop comments and hand tags. Count even unreadable pieces for the median. Both drawing markers force a break. The first repeated separator wins unless a drawing intervenes. |
| Valid gaps | Render GC with T442's pooled mapping. Only lowercase a–z strings are readable. An unreadable piece invalidates its entire comma chain and adjoining gaps. Keep internal commas of valid chains. |
| Draw order | Sort page strings and band numbers. Put long-final slots first, sample marked indices, then draw once for each unmarked target even at zero probability. Run raised then unraised copies on one stream per reading. Restart the bootstrap stream for each copy. |

## Independence and verification

I wrote T727 and T735. For this recount I inspected the conventions in
T750, T746 and their loader chain. I built a new parser, exchange and
page resampler using only the standard library. No original module is
imported. Shared data include both normalized transcriptions and the
[pooled GC table](../t442/t442b_tables.json). The two local ZL copies
compared byte for byte.

Commit `c0146e45` froze the [plan](plan.md) and [toy checks](toy.csv)
before counts. Dropping a sampled mark fails conservation. The first
run wrote eight passing checks but exited nonzero because the final
validator also tested the column header. I corrected the validator to
require eight passing data rows. The replay matched the untouched first
run files byte for byte. No method, seed or threshold changed.

From the worktree root, set `DATA` to the directory containing `ivtff/`.

```sh
nice -n 10 python3 -I -B scripts/t1053_recount.py --toy
nice -n 10 python3 -I -B scripts/t1053_recount.py
nice -n 10 python3 -I -B scripts/t1053_recount.py --verify
```

The mutation must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1053_recount.py --mutate
```
