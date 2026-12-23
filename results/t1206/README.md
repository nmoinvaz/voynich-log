# T1206: replay of T657 on its own scripts

**Verdict: supported.** T657's three parts, rerun unchanged, wrote `controls.json`,
`c2_diagnosis.json` and `samples.json` byte-identical to `results/t657/`. Every decisive number
reproduces, and with it T657's own verdict (control-failed).

**One error in the F737 row, not in the data.** F737 says the planted Latin rate falls "from 22.1 to
11.5-12.0 at p .2". The six p .2 values run from 10.7 to 12.0: seed 659 at 1,000 words is 10.66.
`results/t657/t657.md` lists 10.66 correctly, and the replay gives the same value. It is not
decisive: the value is still under its bound (17.2), so the fall stays 12 of 12 and agreement 8 of 12.
This task does not edit `findings.csv`.

Scope: `controls`, `diagnose`, `counts`, in full. `step1` never ran in T657 and was not run here.
Plan: `plan.md` (committed first, 3affc081). No script was patched. No decoding of the manuscript.

## Commands

| Command | Exit |
|---|---:|
| `scripts/t1206_run.sh DL`, part `controls` | 0 |
| `scripts/t1206_run.sh DL`, part `diagnose` | 0 |
| `scripts/t1206_run.sh DL`, part `counts` | 0 |
| `python3.14 -I -B scripts/t1206_compare.py WT` | 0 |

The wrapper's full command line is in `plan.md`. All three parts took about 2 s (T657 reports 9 s for
`controls`). Python 3.14.10, numpy 2.5.5, macmini.

`DL` held a fresh clone of Parisel's repository at 5d50101, because
`dl/t458_currier_signatures/` is no longer in the ledger's `dl/`. Its `RF1b-e.txt` matches the
SHA-256 T458 recorded. `dl/ivtff/RF1b-e.txt` is a different file and was not used.

No replayed file is over 100 kB, so there is no `texts.sha256`.

## Not recomputed

T657's report quotes Parisel's Table 3 (class labels carry 3% of the boundary information). No T657
script produces it.

## Every compared number

98 of 99 match.

| Source | Quantity | T657 | Replay | Match |
|---|---|---|---|---|
| file | controls.json sha256 | eb919b6d9af2d9de | eb919b6d9af2d9de | yes |
| file | c2_diagnosis.json sha256 | cd6dda5d69964814 | cd6dda5d69964814 | yes |
| file | samples.json sha256 | 89573f31450dc8ee | 89573f31450dc8ee | yes |
| file | t458_stored.json sha256 | b49e5e46c6164133 | b49e5e46c6164133 | yes |
| t458_stored | S0 equals T458's signatures.json at 8d5e781 | True | True | yes |
| t458_stored | refs equals T458's signatures.json at 8d5e781 | True | True | yes |
| t458_stored | shuffled equals T458's signatures.json at 8d5e781 | True | True | yes |
| t458_stored | languages equals T458's signatures.json at 8d5e781 | True | True | yes |
| t458_stored | one_piece equals T458's signatures.json at 8d5e781 | True | True | yes |
| t657.md | C1 checks passed | 29 of 29 | 29 of 29 | yes |
| F737 | T458 rates reproduced to 1e-9 | 25 | 25 | yes |
| t657.md, F737 | Parisel A native | 71.0 | 71.0 | yes |
| t657.md, F737 | Parisel B native | 64.3 | 64.3 | yes |
| t657.md, F737 | C2 falls below bound | 12 of 12 | 12 of 12 | yes |
| t657.md, F737 | C2 table and text within 1 point | 8 of 12 | 8 of 12 | yes |
| t657.md | p .2 agreement failures | 4 of 6 | 4 of 6 | yes |
| t657.md | Latin words, verses | 21003, 1296 | 21003, 1296 | yes |
| t657.md | p 0 one piece text | 22.05 | 22.05 | yes |
| t657.md | p 0 one piece table | 22.05 | 22.05 | yes |
| t657.md | p 0 one piece gap | 0 | 0 | yes |
| t657.md | p 0 1,000 text | 20.23 | 20.23 | yes |
| t657.md | p .2 seed 657 one piece text | 11.73 | 11.73 | yes |
| t657.md | p .2 seed 657 one piece table | 9.77 | 9.77 | yes |
| t657.md | p .2 seed 657 one piece gap | 1.96 | 1.96 | yes |
| t657.md | p .2 seed 657 1000 text | 11.99 | 11.99 | yes |
| t657.md | p .2 seed 657 1000 table | 11.09 | 11.09 | yes |
| t657.md | p .2 seed 657 1000 gap | 0.90 | 0.90 | yes |
| t657.md | p .2 seed 658 one piece text | 11.49 | 11.49 | yes |
| t657.md | p .2 seed 658 one piece table | 9.50 | 9.50 | yes |
| t657.md | p .2 seed 658 one piece gap | 1.99 | 1.99 | yes |
| t657.md | p .2 seed 658 1000 text | 11.96 | 11.96 | yes |
| t657.md | p .2 seed 658 1000 table | 10.55 | 10.55 | yes |
| t657.md | p .2 seed 658 1000 gap | 1.41 | 1.41 | yes |
| t657.md | p .2 seed 659 one piece text | 11.51 | 11.51 | yes |
| t657.md | p .2 seed 659 one piece table | 9.56 | 9.56 | yes |
| t657.md | p .2 seed 659 one piece gap | 1.95 | 1.95 | yes |
| t657.md | p .2 seed 659 1000 text | 10.66 | 10.66 | yes |
| t657.md | p .2 seed 659 1000 table | 10.24 | 10.24 | yes |
| t657.md | p .2 seed 659 1000 gap | 0.42 | 0.42 | yes |
| t657.md | p .5 seed 657 one piece text | 0.08 | 0.08 | yes |
| t657.md | p .5 seed 657 one piece table | 0.08 | 0.08 | yes |
| t657.md | p .5 seed 657 one piece gap | 0.01 | 0.01 | yes |
| t657.md | p .5 seed 657 1000 text | 0.20 | 0.20 | yes |
| t657.md | p .5 seed 657 1000 table | 0.14 | 0.14 | yes |
| t657.md | p .5 seed 657 1000 gap | 0.06 | 0.06 | yes |
| t657.md | p .5 seed 658 one piece text | 0 | 0 | yes |
| t657.md | p .5 seed 658 one piece table | 0 | 0 | yes |
| t657.md | p .5 seed 658 one piece gap | 0 | 0 | yes |
| t657.md | p .5 seed 658 1000 text | 0.23 | 0.23 | yes |
| t657.md | p .5 seed 658 1000 table | 0.10 | 0.10 | yes |
| t657.md | p .5 seed 658 1000 gap | 0.13 | 0.13 | yes |
| t657.md | p .5 seed 659 one piece text | 0 | 0 | yes |
| t657.md | p .5 seed 659 one piece table | 0 | 0 | yes |
| t657.md | p .5 seed 659 one piece gap | 0 | 0 | yes |
| t657.md | p .5 seed 659 1000 text | 0.07 | 0.07 | yes |
| t657.md | p .5 seed 659 1000 table | 0.07 | 0.07 | yes |
| t657.md | p .5 seed 659 1000 gap | 0 | 0 | yes |
| t657.md | bound p 0.2 one piece | 18.6 | 18.6 | yes |
| t657.md | bound p 0.2 1000 | 17.2 | 17.2 | yes |
| t657.md | bound p 0.5 one piece | 12.0 | 12.0 | yes |
| t657.md | bound p 0.5 1000 | 11.1 | 11.1 | yes |
| F737 | unaltered Latin rate (one piece) | 22.1 | 22.1 | yes |
| F737 | p .2 text rate, all six values | 11.5-12.0 | 10.7-12.0 | **no** |
| F737, t657.md | p .5 text rate, all six values | 0.0-0.2 | 0.0-0.2 | yes |
| t657.md | units that change class at p .2 | d | d | yes |
| t657.md | d starts | 1,331-1,353 | 1,331-1,353 | yes |
| t657.md | d ends | 609 | 609 | yes |
| t657.md | d table starts | 1,175-1,197 | 1,175-1,197 | yes |
| t657.md | d table ends | 604 | 604 | yes |
| t657.md | verse-first d words | 156 | 156 | yes |
| t657.md | gap from the flip, one piece | 2 | 2 | yes |
| t657.md | unaltered Latin flips | 0 | 0 | yes |
| t657.md | A 1,000 words, unshuffled and shuffled | 69.8, 67.6 | 69.8, 67.6 | yes |
| t657.md, F737 | A fall on shuffling | 2.1 | 2.1 | yes |
| t657.md | B 1,000 words, unshuffled and shuffled | 62.7, 62.1 | 62.7, 62.1 | yes |
| t657.md, F737 | B fall on shuffling | 0.6 | 0.6 | yes |
| t657.md | Voynich A, RF1b-e: lines | 1,555 | 1,555 | yes |
| t657.md | Voynich A, RF1b-e: words | 9,892 | 9,892 | yes |
| t657.md | Voynich A, RF1b-e: samples | 9 | 9 | yes |
| t657.md | Voynich A, ZL paragraphs: lines | 1,550 | 1,550 | yes |
| t657.md | Voynich A, ZL paragraphs: words | 10,692 | 10,692 | yes |
| t657.md | Voynich A, ZL paragraphs: samples | 10 | 10 | yes |
| t657.md | Voynich B, RF1b-e: lines | 2,485 | 2,485 | yes |
| t657.md | Voynich B, RF1b-e: words | 19,640 | 19,640 | yes |
| t657.md | Voynich B, RF1b-e: samples | 19 | 19 | yes |
| t657.md | Voynich B, ZL paragraphs: lines | 2,452 | 2,452 | yes |
| t657.md | Voynich B, ZL paragraphs: words | 22,393 | 22,393 | yes |
| t657.md | Voynich B, ZL paragraphs: samples | 22 | 22 | yes |
| t657.md | Each Bible, A length: lines | 473-604 | 473-604 | yes |
| t657.md | Each Bible, A length: words | 9,892-9,921 | 9,892-9,921 | yes |
| t657.md | Each Bible, A length: samples | 9 | 9 | yes |
| t657.md | Each Bible, B length: lines | 903-1,209 | 903-1,209 | yes |
| t657.md | Each Bible, B length: words | 19,641-19,660 | 19,641-19,660 | yes |
| t657.md | Each Bible, B length: samples | 19 | 19 | yes |
| t657.md | Each Bible, 21,000 words: lines | 962-1,296 | 962-1,296 | yes |
| t657.md | Each Bible, 21,000 words: words | 21,001-21,024 | 21,001-21,024 | yes |
| t657.md | Each Bible, 21,000 words: samples | 20 | 20 | yes |
| F737 | ZL A disjoint samples | 10 | 10 | yes |
| F737 | ZL B disjoint samples | 22 | 22 | yes |
