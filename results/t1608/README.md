# T1608: recount of T1402 (footnotes in the Dioscorides control)

**Verdict: supported.** All deciding values match and F149 reads refuted without the
footnotes. The call rests on a slip in the Voynich scoring (below): with each Currier
language scored by its own letter model, it would read supported.

## Deciding rows

| Row | T1402 | Recount |
|---|---:|---:|
| words with footnotes | 169,889 | 169,889 |
| words without footnotes | 93,677 | 93,677 |
| chapters, both texts | 834 | 834 |
| chapter-first odd, without | 12.0% | 12.0% |
| odd elsewhere, without | 4.9% | 4.9% |
| p, without | 1.1e-15 | 1.1e-15 |
| Voynich herbal odd at title | 12.1% | 12.1% |
| Voynich herbal odd elsewhere | 5.0% | 5.0% |
| Voynich herbal p | .025 | .025 |
| F149 call without footnotes | refuted | refuted |

The control passes without the footnotes (p < .01). The herbal row does not (p .025),
so F149 is refuted under T153's rule.

No deciding value is draw-based. Hash seeds 0 to 4 give identical `recount.txt` and
`checks.csv`. No row of `checks.csv` fails. Rows marked `not recounted` belong to the
other eight tasks, so this recount does not confirm that their calls hold, except for
T154's two title-recurrence shares, which match.

With the braces' letters deleted (the loader behind F149's row) the recount gives
59 title words, 11.9% against 5.0%, p .028, and hapax 78.0% against 21.7%, all as
logged in F149. The call is the same.

## How the match was reached

The plan and a blind pass were committed and pushed before any code was read. The blind
pass (`blind.txt`) gave 171,089 and 94,621 words, 830 chapters, 12.0% against 5.0%
(p 1.2e-15) and Voynich herbal 20.3% against 4.6% (p 1.6e-5). Before that commit two
bugs of mine were fixed: Latin letters counted as words, and chapter divs nested in
the XML dropping chapter-first words.

The first runs under the code's conventions failed the three Voynich herbal rows. I
had read one 5% threshold for all rows, then one letter model per language. Each was
replaced once the committed code showed otherwise. As a diagnostic, the committed
`anomaly_map.py` and `t153_odd.py` were then run into `<scratch>`; they reproduce the
tables of `results/t153.md`. The recount's numbers come from my own code. No tolerance
was changed.

## The slip the call depends on

`scripts/anomaly_map.py:57` defines `odd()` inside the loop over A and B (line 44).
Python looks the counts up when the function is called, after the loop, so Currier A
words are scored with Currier B's counts. `pos()` and `pmi()` (lines 60 and 63) do the
same. Other readers of these scores were not audited.

Herbal row without that slip or with other choices (exploratory, after the results):

| Scoring | Title | Elsewhere | p | F149 |
|---|---:|---:|---:|---|
| as the code runs (B model) | 12.1% | 5.0% | .025 | refuted |
| each language's own model | 17.2% | 4.9% | .00056 | supported |
| one model over A and B | 13.8% | 5.0% | .0084 | supported |
| B model, no centering or rounding | 13.8% | 4.9% | .0078 | supported |

The footnote result itself does not depend on this: the control passes either way.

## Unstated steps

`unstated.csv` lists each with its effect.

## Text slips

- `scripts/anomaly_map.py:57-64`: the late-bound closures above.
- `findings.csv:150` (F149) and `findings.csv:149` (F148) print the values of
  `results/t153_before_ligature_fix.md`, but name `results/t153.md`, which differs
  (58 title words, 12.1%, p .025).
- `results/t153.md:1` gives a threshold over all words (+1.54). The table at line 17
  uses a separate threshold in each row.
- `scripts/t153_odd.py:117` sorts a set, so tied rows of the report's last table change
  order between runs.

## Run

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1608_blind.py > results/t1608/blind.txt` | 0 |
| `sh scripts/t1608_run.sh <scratch>` | 0 |
| `python3.14 -B scripts/anomaly_map.py ~/Source/voynich-research dl/bible <scratch> dl <scratch>/data.json` | 0 |
| `python3.14 -B scripts/t153_odd.py ~/Source/voynich-research dl/bible <scratch> dl <scratch>/data.json` | 0 |

`t1608_run.sh` runs the recount once isolated, then under hash seeds 0 to 4, compares
the outputs with `cmp`, and checks that the blind pass is unchanged.
