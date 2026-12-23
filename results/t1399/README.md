# T1399: independent recount of T177

**Verdict: supported.** All 17 deciding values match: pages, types and median ratios for
Voynich A, Voynich B, Latin and Dioscorides, F179's four medians, and its call (undecided).
No check fails. The Timm and Naibbe rows were taken as printed and not checked.

| Set | Pages | Types >= 20 | Median, committed loader | Median, logged-era loader | T177 |
|---|---:|---:|---:|---:|---:|
| Voynich A | 114 | 89 | 0.896746 | 0.897039 | 0.90 |
| Voynich B | 82 | 192 | 0.866878 | 0.866830 | 0.87 |
| Latin | 352 | 411 | 0.822809 | 0.822809 | 0.82 |
| Dioscorides | 352 | 280 | 0.889147 | 0.889147 | 0.89 |

The logged values reproduce under the committed loader, so they are judged under it.
The reviewed code makes no random draws for T177, so every value is compared exactly.

## Runs

From the worktree root, Python 3.14.7, standard library, `nice -n 10`, each with exit code 0:

    python3.14 -I -B scripts/t1399_blind.py ~/Source/voynich-log/dl > results/t1399/blind.csv
    python3.14 -I -B scripts/t1399_recount.py ~/Source/voynich-log/dl results/t1399/recount.csv
    python3.14 -I -B scripts/t1399_checks.py results/t1399/recount.csv results/t1399/checks.csv

The blind pass was run twice with identical output. The recount and checks were run twice
and compared with `cmp`: byte-identical.

## Blind pass

Committed before the reviewed code was opened.

| Set | Pages | Types | Median | Matches T177 |
|---|---:|---:|---:|---|
| Voynich A | 114 | 90 | 0.90 | median and pages |
| Voynich B | 83 | 200 | 0.86 | no |
| Latin | 352 | 411 | 0.82 | yes |
| Dioscorides | 352 | 315 | 0.95 | pages only |

## Unstated steps

The full list with effects is in `unstated.csv`. Those that change a printed value:

| Step | Reviewed convention | Effect |
|---|---|---|
| Voynich loci | paragraph lines only | blind pass had 83 B pages (fRos) and 200 B types |
| Words with an apostrophe | dropped | keeping them gives 90 A types, not 89 |
| Dioscorides footnotes | kept | removing them gives about 315 types and median .95, not 280 and .89 |

## Text slips and caveats

1. `results/t177_183.md:8` and `findings.csv:180`: the Dioscorides row is not Dioscorides
   alone. `scripts/t153_odd.py:48` strips tags but keeps the text of the editor's footnotes.
   Footnotes supply 21,745 of the 60,000 words used (36%). Without them the median is .95.
   F179's "about as much as Dioscorides'" and "A misses the language bar by 0.01" both rest
   on this: A at .90 would pass the bar. The call stays undecided, because Timm at .78
   still fails the generator bar.
2. `tasks.csv:178`: "Pages of about 170 words" holds for the controls only. Voynich pages
   are folio pages, averaging 98 words in A and 280 in B (paragraph text).
3. `scripts/t177_183.py:31`: "random placement" is each token falling independently, not a
   reshuffle of the slots. `scripts/t177_183.py:32`: the median of an even count is the
   upper middle value. Neither changes a printed value.

    python3.14 -I -B scripts/t1399_notes.py ~/Source/voynich-log/dl/dioscorides/dioscorides.xml

The footnote effect was first seen as a difference between the blind pass and the reviewed
code. The footnote share was counted afterwards and is exploratory.
