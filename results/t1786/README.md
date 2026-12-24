# T1786: held-out gain over rank matching on the merged text (#1392)

**Verdict: supported, a weak candidate that needs an independent reader.** One of six cells, German in Currier B, beat Timm, Naibbe and all 5 line shuffles by more than the restart spread. It cleared Naibbe by .028 beyond that spread, and its key is not reproducible. Nothing here reads the manuscript.

Plan: [plan.md](plan.md), pushed before any value. Full tables: [gate.md](gate.md), [score.md](score.md).

![H by language and section](t1786_score.svg)

## Manuscript

H is the held-out gain over the rank key. "Past the spread" is the smallest margin over the seven comparisons less the spread; above zero passes.

| language, section | Voynich H | highest no-plaintext H | past the spread, 300 | 200 refit | 200 same key | above best shuffle |
|---|---:|---|---:|---:|---:|---|
| Latin A | 0.429 | Timm 0.679 | -0.399 | -0.413 | -0.381 | no |
| Latin B | 0.788 | Timm 0.653 | -0.129 | -0.032 | -0.145 | yes |
| Italian A | 0.943 | Timm 1.345 | -0.584 | -0.725 | -0.612 | no |
| Italian B | 1.565 | Timm 1.406 | -0.269 | -0.159 | -0.268 | yes |
| German A | 0.569 | Naibbe 0.789 | -0.411 | -0.289 | -0.434 | yes |
| **German B** | **0.901** | Naibbe 0.760 | **+0.028** | **+0.123** | **+0.060** | yes |

Timm's margin is against the Voynich cut to Timm's length.

## Why the candidate is weak

* One cell of six passed, with no correction for six tries.
* In Currier B the Voynich beat all 5 line shuffles by more than the spread in all three languages. An excess that all three show does not point to German.
* Texts with no word-level plaintext gain 0.34 to 1.41. H rewards any order between neighbors that a key can line up.
* The Voynich's H is about half the planted text's: 0.90 against 1.86 to 1.92 for German.
* The 300 commonest families cover 86% to 90% of the Voynich's tokens. They cover 59% to 71% of the planted texts, which spell a language one word per family. Timm and Naibbe cover about 90%. This is not what one family per word predicts.
* The key is unstable. Over the 30 commonest families the median agreement is 2 of 8 restarts, and 13 families agree with no other restart. The 30 families share 22 words.

## Gate

Detection: planted H above every no-plaintext H by more than the spread, seeds 4 to 6. All three languages passed, also after the 200-family cut.

| language | planted H | highest no-plaintext H | seeds passing | recovery (not gating) | rank key recovery |
|---|---|---:|---:|---|---|
| Latin | 1.81 to 1.98 | 0.68 | 3 of 3 | .30 to .38 | .26 |
| Italian | 2.60 to 2.68 | 1.35 | 3 of 3 | .39 to .42 | .12 to .13 |
| German | 1.86 to 1.92 | 0.79 | 3 of 3 | .43 to .52 | .10 |

## The 30 commonest families, German, Currier B: unverified

**Unverified. The objective prefers wrong keys:** the solver rewards keys other than a planted one, and recovered only part of planted texts. No passage is translated.

| rank | family | word (unverified) | restarts agreeing of 8 | rank | family | word (unverified) | restarts agreeing of 8 |
|---:|---|---|---:|---:|---|---|---:|
| 1 | ed | und | 7 | 16 | eo | aber | 4 |
| 2 | e | und | 2 | 17 | ka | den | 1 |
| 3 | ai | sie | 4 | 18 | ta | wird | 2 |
| 4 | o | zu | 2 | 19 | ar | ihm | 1 |
| 5 | a | sie | 4 | 20 | ked | ihr | 1 |
| 6 | i | der | 1 | 21 | tai | der | 1 |
| 7 | okai | er | 2 | 22 | ted | die | 4 |
| 8 | kai | ist | 1 | 23 | or | gott | 1 |
| 9 | oked | die | 6 | 24 | l | auf | 2 |
| 10 | ol | nicht | 1 | 25 | al | nicht | 1 |
| 11 | oke | die | 5 | 26 | d | der | 3 |
| 12 | ched | da | 5 | 27 | te | an | 1 |
| 13 | che | du | 2 | 28 | ckh | das | 3 |
| 14 | oka | ich | 1 | 29 | oted | sprach | 1 |
| 15 | ke | die | 2 | 30 | y | mir | 1 |

## Departures and choices

* The issue's runner paragraph says to attempt no decoding, while its rule and the assignment say this is a decode attempt. The line was taken as boilerplate.
* The issue says T1784 showed the objective prefers wrong keys. T1784's comparison kept the other families at their solved values, which favors the solved key. The warning stands as caution, not as a measured result.
* The 200-family cut can be read as a new solve or as the same key over fewer pairs. Both are reported.

## Commands

Python 3.14 standard library, `solver/` at 73d38a1c, at most 2 solver processes at nice 10. Gate and score ran twice, `PYTHONHASHSEED` 0 and 1.

| command | exit codes | outputs byte-identical |
|---|---|---|
| `sh scripts/t1786_twice.sh gate` | 0, 0 | yes |
| `sh scripts/t1786_twice.sh score` | 0, 0 | yes |
| `python3.14 -B -s scripts/t1786_graph.py` | 0 | not compared |
