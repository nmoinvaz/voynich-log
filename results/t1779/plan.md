# T1779 plan (issue #1385)

Does an interior merge that removes as many types also raise the Voynich's word link? Measure only.
This version is committed before any type is counted under an interior merge and before any
interior link value.

## Inputs and code

- T1776 at 5b7bff98. `scripts/t1776_lib.py` is imported unchanged: units, loaders, 11,000 tokens,
  `link`, the edge merge and the shuffle seeds.
- IT2a-n.txt, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 (deciding)
- ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc (not deciding)
- Latin and Italian from `dl/bible` at 44e5fca1bfb369a5da2ee23ebc6f421c88489c5c (not deciding)
- Solver built from origin/main, solver commit 73d38a1c. No script here calls it.

## Interior merges

Only words of 3 or more glyphs change. The first and last glyph stay.

- (a) drop the second glyph.
- (b) drop the second-to-last glyph.
- (c) map each interior glyph to a class: gallows (`k t p f cth ckh cph cfh`), `e ch sh`, or other.

## Choices the issue leaves open

1. No twin step in the interior merges: no `sh` to `ch`, no run collapse. The twins belong to the
   edge merge under test, and (c) lists `sh` on its own.
2. Types are counted on the first 11,000 tokens, the ones the link uses.
3. "Removes 60 to 65%" is `1 - types after / types before`, unrounded, both ends included.
4. The classes of (c) are written `G E O`, which no glyph uses.
5. Latin and Italian take the chosen merge on letters as written. Under (c), `k t p f` count as
   gallows and `e` as the `e ch sh` class.
6. "Shuffle-seed spread" is the highest minus the lowest interior G over seeds 1776 to 1780.
7. The deciding interior and edge G use seed 1776, as T1776 did.

## Choice of merge

`scripts/t1779_run.sh count` counts types only. It takes the first of (a), (b), (c) that removes
60 to 65% of IT2a types in A and in B. The result is added below and committed before any link
value.

## Gate and power forecast, run first

| Item | Bar |
|---|---|
| One of (a), (b), (c) in range | in A and in B |
| T1776's edge G reproduces | within .02 of 1.926 (A) and 1.641 (B) |
| Interior G spread over 5 seeds | below .15 in A and in B |

Any item short: **control-failed**, and the scored part stops. If no merge is in range, no link
value is computed at all.

The issue plants no positive control. The edge G reproduction is the control on the code.

## Decision

| Verdict | Rule, in IT2a A and in B |
|---|---|
| supported (the edges are special) | interior G below 1.3, and at least .3 below the edge G |
| refuted (any merge that large raises the link) | interior G at least the edge G minus .1 |
| undecided | anything else |

Abstain: **undecided** if a G is undefined, if two runs differ, or if an input hash differs from
those above.

## Not deciding

- ZL3b under both merges.
- Latin and Italian under the chosen interior merge.
- Interior G under each shuffle seed.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. `scripts/t1779_run.sh count`, then
`gate`, then `score`. Each runs its step twice, with `PYTHONHASHSEED` 0 and 1, and compares the
outputs byte for byte. The type counts use sets, and only their sizes are read.

## Result of the count

No merge is in range: (a) removes 25.6% and 25.7% of types in A and B, (b) 20.7% and 21.9%, (c)
42.6% and 41.5% (`count.md`). **control-failed.** No gate or score run, and no link value.
