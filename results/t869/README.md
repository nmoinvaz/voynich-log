# T869 · Independent recount of T860's i-run direction

[Plan](plan.md) · [Checks](checks.csv) · [Failing cases](failing_cases.csv) · [Pages](pages_t869.csv) ·
[Disagreements](differences_t869.csv) · [Variant](variant.csv)

**Refuted by the rule as fixed in the plan, on one parse check (C11). Every number T860 reports reproduced.**

The recount uses T412b's loader semantics (reimplemented) and T860's stated pairing, with no T860 code.
It reproduces the denominator, the rate, both counts, D, all three p values, every page row, every
disagreement row and the numeric row exactly. One check fails: the T412b loader reads ZL3b's `<~>`
drawing-gap mark as nothing, so it joins the words on either side.

| Quantity | T860 | Recount |
|---|---:|---:|
| Comparable (T412b pairing) | 3,866 | 3,866 |
| Discordant; unsigned rate | 71; .018 | 71; .018 |
| ZL longer / IT2a longer / D | 52 / 19 / +33 | 52 / 19 / +33 |
| Pooled exact two-sided p | .000707 | .000707 (6068999/8589934592) |
| A: comparable, counts, p | 1,182; 13/7; .148438 | same |
| B: comparable, counts, p | 2,684; 39/12; .003598 | same |
| Pages ZL / IT2a / equal | 28 / 8 / 7 | 28 / 8 / 7 |
| Numeric pooled | 4,182; 55/23; .002461 | same |
| Numeric A / B | 1,286 13/7; 2,896 42/16 | same |

Page tables, unsigned.csv and differences.csv rows (both samples) match with zero differences. Self-copy of
each file gives zero discordances. The p is the same from an integer array DP, brute force on random
14-page subsets and tie cases, and a Monte Carlo (mc .000668, s.e. .000042).

## Failing case (C11)

`scripts/t328_gap_junction.py:22` deletes every `<...>` tag, `<~>` included, after replacing only `<->`
with a word space (line 20). The numeric reader splits on both (`scripts/t442_ivtff.py:32`).
ZL3b-n.txt joins words at `<~>` on 6 lines, all on f34r, where IT2a writes `<->`:

| File:line | Locus | Joined text |
|---|---|---|
| ZL3b-n.txt:1416 | f34r.4 | `chckhy<~>oltchedy` |
| ZL3b-n.txt:1418 | f34r.5 | `ar<~>ykeed,l` |
| ZL3b-n.txt:1419 | f34r.6 | `chesy<~>daiin` |
| ZL3b-n.txt:1420 | f34r.7 | `ykch[y:?]<~>ykedy` |
| ZL3b-n.txt:1421 | f34r.8 | `checkhy<~>ys` |
| ZL3b-n.txt:1422 | f34r.9 | `a[{ikh}:ckh]y<~>or` |

f34r has 15 retained lines in both files, so its lines enter the pairing. Lines .5 and .9 reach equal
word counts by chance and pair misaligned words (`arykeed` against `ar`; `aikhyor` against `aikhy`).
None of those pairs has a matching frame, so no count changes.

**Effect (exploratory, not in the verdict):** reading `<~>` as a space in both files gives 3,869
comparable, 52 and 19, D +33, p .000707; A 1,182 and B 2,687. The rate stays .018. The numeric sample was
unaffected because its reader already splits at `<~>`.

## Notes

* The 4+ cap never binds. No comparable pair has a run above 4 (max 4), so dropping the cap adds no
  disagreements. Hand cases (`aiiiin`/`aiiiiin`, 5 against 4) confirm the cap logic.
* T860's `pairs` iterates dicts in insertion order and sums by page; the result does not depend on set or
  dict order. The numeric sample uses `sorted(z.keys() & t.keys())`.
* "Original P loader" is not defined in T860's plan or README. The recount took its meaning from
  `scripts/t328_gap_junction.py:12-28`, which T412b uses. Matching all 3,866 positions and every page row
  supports that reading.
* Neither T860 nor this recount says which reading is right.

## Reproduction

```sh
cd ~/w472 && nice -n 10 python3 -I -B scripts/t869_recount.py dl results/t869 results/t860
```

About 5 s, standard library only. Replay gives byte-identical tables.
