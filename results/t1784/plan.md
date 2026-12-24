# T1784 plan: corrected word-level decode of the merged text (#1390)

Fixed before any value. The rule is the issue's. Choices it leaves open are marked **(choice)**.

This is a decode attempt: the issue's rule and the assigning message both say so. The issue's "Attempt no decoding of the manuscript" line in its runner paragraph contradicts that and is taken as boilerplate **(choice)**. No passage is translated. Assignments are reported as unverified.

## What changes from T1777 (28c1eeba)

| item | T1777 | here |
|---|---|---|
| plaintext alphabet | 299 words + OTHER | 300 words, no OTHER |
| q | share of all training tokens | share among tokens of the 300 words |
| restart start | greedy frequency match | the rank key |
| score | S | H, held-out gain over the rank key |

The stems arm was T1777's coordinator addition and is not in this issue's rule. It is left out **(choice)**.

## Inputs

* The same files as T1777, with their hashes written into every output. ZL3b-n is checked against its known hash.
* Lines: ZL3b paragraph lines by `t328_gap_junction.lines`, families by `scripts/t1776_explore.py` cut 9, 9 (unchanged since 33bc5962).
* Bibles: T1768's loader, never `bible_u`.
* Solver: `solver/` source unchanged (last commit 73d38a1c), the build made for T1777.

## Language model

* Stretches as T1777: 11,000 tokens at n//4 (development) and at n//2 (gate). Both are left out of the counts.
* Words: the 300 commonest of the rest, ties by spelling.
* Bigram table: add-0.5 counts of adjacent pairs inside a sentence part whose two words are both among the 300.
* q: each word's share among training tokens of those 300 words.

## Cipher stream and solve

* Keyed: the 300 commonest families of the fitted lines, ties by glyphs. Other tokens and line breaks are -1.
* Each solve: 8 restarts, one process call each, seed 1777 + restart, order 2, autokey off.
* The solver starts a single id from a greedy frequency match, so families go in as 150 pairs, ranks 2i and 2i+1, with pair-move rate 0. A start table (cell i = 1 + (150 - i) x 0.0002) makes the greedy start the rank key exactly. Single-family moves are unaffected.
* Every solve first runs with 0 moves and must return the rank key, or the run stops.
* **(choice)** The restart reported is the one with the highest objective on the fitted text. The held-out folios play no part in choosing it.

## H

* Rank key: k-th commonest family of the fitted lines to the k-th commonest word.
* Key fitted on odd folios, scored on even folios.
* **(choice)** H = mean bigram log-probability of the solved key over adjacent keyed pairs of the held-out lines, minus the same mean for the rank key. Both keys key the same families, so the pairs are the same.
* Reported beside it, not deciding: the difference in summed log-probability divided by all held-out keyed tokens, and the highest H among the 8 restarts.
* Spread: highest minus lowest H over the 8 restarts.

## Settings (lambda, moves, temperatures)

Chosen by T1777's procedure on the development stretch, then written below before the gate.

* Grid: lambda 0.5, 1, 2; (t0, t1) (3, 0.3), (10, 0.5), (30, 1); moves 5,000,000 and 20,000,000.
* Each cell: the planted development text of each language, whole stretch, 4 restarts.
* Winner: highest mean recovery over the three languages. Ties go to fewer moves, then lambda nearest 1, then lower t0.
* Recorded, not deciding: the solved key's objective against the same key with every family of an in-vocabulary word reset to its true word.

## Planted text

T1777's design (`t1777_lib.plant`): the stretch laid into Currier A's first 11,000 tokens of lines and folios, one Voynich-shaped code word per word type, spelled with variants that the merge removes. Code words are new: seed `1784-<language>-<dev|1|2|3>`.

## Gate (positive control and power forecast)

Per language, for seeds 1, 2, 3. All must hold in all 3 seeds.

1. Recovery at least 0.40. Recovery is the share of tokens whose true word is among the 300 that the key reads correctly, unkeyed counted as missed, from a fit on the whole stretch.
2. Recovery at least 0.05 above the rank key's on the same tokens.
3. The planted text's H above every no-plaintext text's H: Timm, Naibbe, 5 line shuffles of the planted text (seed `1784-shuffle-<language>-<seed>-<i>`). "Above" means greater, with no spread margin.

As in T1777, Timm (10,832 tokens) is compared with the planted text cut to the same length, and Naibbe's first 11,000 tokens are laid on the planted text's folios.

A language failing its gate is not scored. If all three fail, the verdict is **control-failed** and the manuscript is not solved.

## Scored texts and decision

Per passing language and Currier section A and B, as T1777: the section (V), V cut to Timm's length against Timm, Naibbe laid on V's folios, and 5 line shuffles (seed `1784-shuffle-<section>-<i>`).

* **Supported** (a candidate only, needing an independent reader): in some scored language and section, V's H exceeds the H of Timm, Naibbe and each of the 5 shuffles by more than the spread (the larger of the two texts' spreads).
* **Refuted:** in every scored language and section, V's H is at or below the best of its 5 shuffles.
* **Undecided:** otherwise.

Assignments: the 30 commonest families of the best scored language and section, from its odd-folio fit. Best is the largest smallest (margin - spread) over the comparisons **(choice)**.

## Known limits

* A family whose true word is outside the 300 is still keyed to one of them.
* The planted text is the best case: the merge removes all the variation added.
* q comes from a Bible, so the frequency term assumes the plaintext's word shares resemble it.

## Runs

Tuning, gate and score each run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs must be byte-identical. At most 2 solver processes, nice 10.

## Chosen setting (appended after tuning, before the gate)

lambda 1, 20,000,000 moves, t0 30, t1 1 (`tune.md`).
