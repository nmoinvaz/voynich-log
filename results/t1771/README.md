# T1771: is a word's first i dotted by whether the previous word ended in a minim letter?

Issue #1377. Plan: [plan.md](plan.md), pushed before any value it judges.

**Verdict: control-failed.** A planted log odds ratio of .4 reached p below .01 in 710 of 1,000
copies, against a bar of 970. The first-letter units were not scored. The observed value is still
unseen.

## Deciding values

| check | value | bar | pass |
|---|---|---|---|
| positive reference, inside the word | p = .0001 (log odds ratio 1.41, 0 of 10,000 at or above) | p below .001 | yes |
| size check, no effect | 10 of 1,000 below .01 | at most 20 | yes |
| **power forecast, planted .4** | **710 of 1,000 below .01** | **at least 970** | **no** |
| across the space | not computed | below .01 supported, above .05 refuted | |
| corpus checksum | all files OK | pass | yes |
| two runs | 8 of 8 files identical | byte-identical | yes |

## The shift that would give 97%

| planted log odds ratio | copies below .01, of 1,000 |
|---|---|
| .40 | 710 |
| .45 | 840 |
| .50 | 910 |
| .55 | 953 |
| .60 | 980 |

![Forecast power by planted log odds ratio](power.svg)

At p below .01 the permutations need |log odds ratio| of about .33 (`null.tsv`), so a planted .4
sits close to the threshold. A log odds ratio of .60 is an odds ratio of 1.8.

## Units

| set | units | strata that can move | units in them | after minim in them | dotted in them |
|---|---|---|---|---|---|
| first letter | 6,088 | 61 of 323 | 4,526 | 1,165 | 2,822 |
| inside the word | 73,606 | 63 of 11,499 | 644 | 314 | 333 |

A stratum can move only if it holds both classes and both forms. Per writer and book counts are in
`counts.tsv`, loader tallies in `loader.tsv`.

The 6,088 first-letter units are T1766's 6,371 less 283 in expanded words. 34 tokens were only an
expansion; none of them cost a unit.

## What to keep in mind

* **The reference rests on few units.** Stratified by word, the letter before an `i` is usually fixed
  by the spelling. Only words with an `i` both after a minim letter and elsewhere can move: 644 of
  73,606 units. It compares positions within a word. It shows the statistic can see such a link, not
  that it has power across the space.
* **Not deciding readings were not run.** Those on first letters would have scored the manuscript.
  The inside reference without word-final letters was left out with them.
* **The forecast was run twice.** After the first run the script was changed to also save the steps
  between .4 and .6. `gates.tsv` and `null.tsv` did not change.

## Commands

Run from `scripts/` with `nice -n 10 python3.14 -I -B`, one process at a time.

| command | exit |
|---|---|
| `shasum -a 256 -c SHA256SUMS` (in the corpus folder) | 0 |
| `t1771_selftest.py` | 1, then 0 |
| `t1771_run.py counts` | 0 |
| `t1771_run.py reference` | 0 |
| `t1771_run.py gates` | 3 (forecast below its bar) |
| `t1771_run.py score`, `beside` | not run |
| `t1771_plot.py` | 0 |
| `t1771_repeat.sh <scratch>` | 0 |

The self-test first failed because its made-up XML lacked a space after an expansion. The test input
was corrected, not the loader, before any judged value. `-I` gives each run a random hash seed.

## Data

Mayr et al., Nuremberg Letterbooks, Sci Data 12, 811 (2025), doi:10.1038/s41597-025-05144-z;
Zenodo record 13881575, CC-BY 4.0. No corpus text is committed.
