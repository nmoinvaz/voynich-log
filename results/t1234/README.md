# T1234 · Independent recount of T624

**supported.** F697's counts and shares match exactly in both transcriptions, and every sampled
value is within 3 Monte Carlo standard errors. ZL matches only after taking one parse convention
from the reviewed loader (`<~>` joins words).

## Counts and draws

4,999 draws, seed 624. Published values are those of `results/t624/t624.md`.

| Quantity | ZL published | ZL mine | IT published | IT mine |
|---|---:|---:|---:|---:|
| Cores | 331 | 331 | 334 | 334 |
| Pairs | 1,695 | 1,695 | 1,746 | 1,746 |
| Ties | 312 | 312 | 328 | 328 |
| Reversals | 443 | 443 | 455 | 455 |
| Share | .2614 | .2614 | .2606 | .2606 |
| Null mean (tolerance) | .3838 | .3841 (±.00045) | .3788 | .3785 (±.00043) |
| Upper p (tolerance) | 1.0000 | 1.0000 (±0) | 1.0000 | 1.0000 (±0) |
| Lower p (tolerance) | .0002 | .0002 (±.0006) | .0002 | .0002 (±.0006) |

Not judged:

| Quantity | ZL | IT |
|---|---:|---:|
| Exact null mean | .38402 | .37869 |
| Null mean over 10 other seeds | .3837 to .3843 | .3784 to .3790 |
| Fewest reversals in any draw, seed 624 | 581 | 591 |
| Fewest reversals in any draw, 10 other seeds | 571 | 582 |

No draw in any seed comes near the text's count, so the deficit does not depend on the seed. The
exact null means are stored as fractions in `counts.json`.

## How independent

- The published counts were in the issue, so the recount was never blind to them.
- The blind pass (commit 3769b659) was pushed before reading any T624 or T386 script. It matched
  every IT value. ZL gave 332 cores, 1,707 pairs, 313 ties and 448 reversals.
- The ZL gap comes from `<~>`, found on six lines, `ZL3b-n.txt:1416` and `:1418-1422` (f34r.4 to .9). I split
  words there. The reviewed loader removes the tag, which joins them.
- The ZL match therefore rests on a fitted convention. It is not independent confirmation of that
  step. The IT match needed none.
- The first run of the reviewed conventions gave ZL 322 cores. That was a bug in my code, which
  turned commas into spaces and then split only on `.`. The compare script stopped on it. The
  output was overwritten and not committed.

## Unstated steps

T624's plan says "Use T386's paragraph loader" and does not spell these out. The judged column is
the reviewed code's convention. The last two columns change that one step alone and give
cores / pairs / ties / reversals.

| Step | Judged | Changed to | ZL | IT |
|---|---|---|---|---|
| Glyph | `cth ckh cph cfh ch sh` are one glyph | one letter each | 403 / 1694 / 378 / 459 | 414 / 1777 / 365 / 489 |
| Comma | splits words | joins them | 349 / 1764 / 328 / 486 | same |
| Word with a character outside a-z | dropped | kept | 333 / 1710 / 315 / 448 | 335 / 1753 / 329 / 457 |
| `<~>` | removed, joining words | splits words | 332 / 1707 / 313 / 448 | same |
| Whitespace in the text | does not split | splits | same | same |
| `[x]` without a colon | reads x | left as is | same | same |
| Pages | `f<n>r/v` only, so no fRos | every page | same | same |

"same" means equal to the judged counts. The first four steps each break the ZL match when changed.
Glyph and non-a-z words also break IT.

Other conventions taken as in the loader, not varied: loci of type P only, `<->` splits words,
`[x:y]` reads x, braces are dropped and their letters kept, `<..>` tags and comments are removed.
The order of groups in the shuffle is unstated and changes only the draw stream. I found no step
where the reviewed code departs from T624's plan text.

## Controls

- The hand fixture (substitution, insertion, tie, two-edit pair, short and rare cores) passes.
- The comparison fails a count changed by 1 and a null mean moved by 4 tolerances.
- The planted-power run (20/20, 0 false flags) was not rebuilt. It is outside the issue's rule.

## Files and reproduction

```sh
python3 -I -B scripts/t1234_recount.py <voynich-log>/dl results/t1234
python3 -I -B scripts/t1234_compare.py <repo> results/t1234
```

Python 3.10.0, standard library, one process, below-normal priority, about 7 minutes a run.

- `plan.md`: rule and tolerances, pushed at 24e55c72 before any count.
- `checks.csv`: every check with its file:line. No judged check fails.
- `compare.txt`: the failures of the blind pass and of each changed step.
- `counts.json`, `zl_cores.csv`, `it_cores.csv`: judged counts and cores.
- `blind/`: the blind pass. Its script is the one at 3769b659.

Two runs gave byte-identical `counts.json`, both core tables, `checks.csv` and `compare.txt`.
