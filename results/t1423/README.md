# T1423: recount of T206

**Verdict: supported.** All 112 deciding rows match under the reviewed code's conventions with brace letters kept, and the calls follow: A and B are undecided. The two diagnostic rows (232 A and 417 B paragraphs) match too. No check failed.

| Value | T206 A | Recount A | T206 B | Recount B |
|---|---:|---:|---:|---:|
| JS | .0285 | .02854 | .0198 | .01983 |
| Top-5 share | .33 | .333 | .19 | .191 |
| Null top-5 median | .12 | .1200 | .14 | .1405 |
| Null top-5 95th | .16 | .1593 | .18 | .1793 |
| Edge-pair share | .25 | .247 | .25 | .248 |
| Null edge median | .14 | .1402 | .16 | .1628 |

All 80 top-10 entries (pair, share, both rates) match in order.

## Loader

The committed reader, which keeps the letters inside `{...}`, is judged. It is the one that reproduces. With the letters deleted, 23 of the 100 exact rows differ, among them JS (.0280 A, .0197 B) and the B top-10 order (column `braces_deleted` of checks.csv). The verdicts are the same.

## Blind first pass

blind_kept.json, blind_deleted.json and blind.log were committed before any T206 or T204 code was read. They already gave both calls and the A values. B JS was .0196 (kept) against .0198.

The blind script also had a bug against its own plan. It tested `p` and `f` against whole glyphs, so words with cph or cfh were not removed. Fixing it alone, under the blind reading, leaves B JS at .01957. The B difference comes from the paragraph conventions in unstated.csv taken together, mainly paragraph starts at `@` loci and the omission of fRos.

## Unstated steps

The effects below undo one reviewed convention at a time (kept loader). Full numbers are in unstated.csv. None changes a call.

| Step, as the code does it | Effect if read the other way |
|---|---|
| Every `@` locus also starts a paragraph (t130_133.py:18) | B 415 paragraphs, JS .01967 (prints .0197) |
| `<$>` does not close a paragraph (t156_161.py:17) | none |
| Lines with no a-z word are dropped before the line count (t130_133.py:21) | none |
| Only `f<number><r or v>` pages are read, so fRos is out (t130_133.py:14-16) | B 419 paragraphs, JS .01974 (prints .0197) |
| `<~>` joins words (t130_133.py:19) | B top-5 .1906 for .1908 |
| Lines emptied by p/f removal stay; the first line may be empty (t206_208.py:41) | none |
| The null may draw an emptied later line (t206_208.py:47) | none at four decimals |
| Top-5 null median is sorted[500] (t206_208.py:48) | B .1404 for .1405 |
| Divergence in bits; the printed later rate is length-reweighted | none; also the blind reading |

## Text slips

- findings.csv:358 (F357): "partly concentrated in A, not B". The filed rule makes no such distinction. B's top-5 share (.19) is also above its null 95th percentile (.18; recount .1908 against .1793). Both miss only the .5 bar, and both are filed as undecided. A's excess over its null is much larger.
- results/t206.md: no numerical slip.

## Runs

Python 3.14 standard library, one process, nice 10. `ZL` is ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1423_recount.py ZL <out>` (twice, identical) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1423_checks.py ZL results/t206.md <out>` (twice, identical) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t206_208.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl 206` (after the blind commit) | 0 |

The last run reproduces the T206 section of results/t206.md, apart from a trailing blank line. The ZL3b copy it reads is byte-identical to the one in dl/ivtff.

The recount's null uses its own seed (1423), so the draw-based rows are independent of T206's draws.
