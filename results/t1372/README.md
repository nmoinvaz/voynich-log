# T1372: recount of T113

**Verdict: supported.** All 18 values of the T113 table match to the last printed digit, as do the
F110 ranges and the call. No prose row reaches half of Voynich A on both sides, and none falls
below a quarter on both, so "undecided" follows. One non-deciding number in F110's caveat does not
match (below). No value is draw-based.

| Text | Units | First info | Last info |
|---|---:|---:|---:|
| Voynich A lines | 1,557 | 2.5% | 2.1% |
| Voynich B lines | 2,467 | 3.9% | 2.6% |
| Herodotus, sentences | 2,985 | 0.5% | 0.9% |
| Herodotus, sentences and comma clauses | 6,334 | 1.2% | 2.0% |
| Dioscorides, sentences | 3,202 | 0.5% | 1.8% |
| Dioscorides, sentences and comma clauses | 6,381 | 1.2% | 3.0% |

The match is under the reviewed code's convention with the loader as logged (letters inside {...}
deleted, see T796). With the committed loader only one value moves: Voynich B units 2,467 to 2,466.

## Failing check

- findings.csv:111 (F110 caveats): "first info misses the half-A bar by 0.05 points". That is
  2.5/2 - 1.2 from rounded values. Unrounded it is 2.5407/2 - 1.2297 = 0.04 points. The call does
  not change. The plan's deciding rows do not include this number.

## Blind first pass

first_pass.txt, committed before any T113 or T110 code was opened, did not match: for example
Voynich A 1,515 units, 11.5% and 8.4%. The task text does not define the statistic. The blind pass
divided by the entropy of the edge flag, used edge or not, read each whole book and kept no accents.
unstated.csv varies one step at a time from the reviewed convention. Those runs were made after the
results were seen and are exploratory.

## Run

From the repository root, data in ~/Source/voynich-log/dl:

    nice -n 10 python3.14 -I -B scripts/t1372_recount.py          (exit 0, blind pass)
    nice -n 10 python3.14 -I -B scripts/t1372_checks.py results/t1372   (exit 0)
    nice -n 10 python3.14 -I -B scripts/t1372_checks.py <scratch dir>   (exit 0)
    cmp of checks.csv and unstated.csv between the two runs             (exit 0)

## Unstated steps

Each row is the reviewed code's convention. "Moved" counts the table values (of 18) that change at
printed precision when that step alone is replaced; unstated.csv lists them.

| Step | Moved |
|---|---:|
| Information is divided by symbol entropy, not place entropy | 12 |
| Place is first, middle or last, not edge or not | 12 |
| The raised dot is a sentence mark | 12 |
| A page end every 300 words ends a prose unit | 9 |
| Greek accents and breathings are part of the symbol | 8 |
| Each Greek book is cut to 60,000 tokens, punctuation included | 6 |
| Only notes are removed from the TEI body, so headings stay | 3 |
| cth, ckh, cph, cfh, ch and sh are one symbol each | 2 |
| Voynich unit counts include 1 and 2 word lines | 2 |
| Letters inside {...} are deleted (logged loader) | 1 |
| The colon is a sentence mark | 1 |

The code also fixes these, not varied here: paragraph loci only, first reading of [a:b], comma as a
word break, words with other than a to z dropped, pages matching f<number><r or v> only.

## Read before the counts

The T113 report section is in results/t113_116.md. The issue points to results/t109_112.md, which
has only T109 to T112. The T113 section of t113_116.md was read before the plan, and no script.

## Text slips

- results/t113_116.md:5-6: the Units column counts every Voynich line (1,557 and 2,467), but the
  information values use only lines of 3 or more words (1,514 and 2,439). The prose rows count
  3 or more words only. Source: scripts/t113_116.py, lines 19 and 24.
- results/t113_116.md:7-10: nothing says that each Greek book is cut to its first 60,000 tokens
  or that a page end every 300 words also ends a unit (scripts/t109_112.py, prose and punct_text).
- findings.csv:111: 0.05 should be 0.04 (above).
