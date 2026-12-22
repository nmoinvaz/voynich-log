# T641 · Prose sources and rights

These are transcriptions of handwritten pages, prepared as ground truth for handwriting recognition.
Use the original ALTO XML files only. The duplicate ChocoMufin exports, photographs, models and code
are outside the sample. [SHA256SUMS](SHA256SUMS) gives the SHA-256 of every input relative to
`~/Source/voynich-log/dl`. The manifest itself has SHA-256
`6fa19e9ea250a436f0162e020a9c4a52bd5d0f09fb7757d6581a6822120f7c11`.

Each collection explicitly licenses the transcription data under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The measurement extracts main text lines,
folds letter case, simplifies marks and excludes probable word continuations. No text or image is
redistributed. The links below pin the original inventories, credits and license declarations.

## L · CREMMA Medii Aevi

Thibault Clérice, Alix Chagué and Malamatenia Vlachou Efstathiou.
[Registry of shelfmarks, dates, contents and facsimile URLs](https://github.com/HTR-United/CREMMA-Medieval-LAT/blob/292525969ad98380b398e6606a9c2a36d51913ae/data-registry.csv)
· [CC BY data record](https://github.com/HTR-United/CREMMA-Medieval-LAT/blob/292525969ad98380b398e6606a9c2a36d51913ae/htr-united.yml)
· [Text and contributor credits](https://github.com/HTR-United/CREMMA-Medieval-LAT/tree/292525969ad98380b398e6606a9c2a36d51913ae).

The registry's date ranges apply to individual manuscripts. The CREMMA editors credit Jeffrey C. Witt
and the Sentences Commentary Text Archive for commentary sources and Enrique Montero Cartelle for
medical reference editions. The present inputs are CREMMA's manuscript-specific ALTO readings.

## F · CREMMA Medieval

Ariane Pinche and contributors. [Manuscript dates and contents](https://github.com/HTR-United/cremma-medieval/tree/bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4)
· [CC BY data record](https://github.com/HTR-United/cremma-medieval/blob/bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4/htr-united.yml).
Noé Leroy transcribed BnF fr. 1728 and Ariane Pinche transcribed BnF fr. 412.
[Pinche's edition](https://www.univ-lyon3.fr/pinche-ariane-52) describes the latter's hagiographies.
The collection warns that medieval spacing and lexical spacing coexist.

## B · LIBER

Davide Aruta, Martina Lenzi, Armelle Le Huërou, Marylène Possamaï and Ariane Pinche.
[Manuscript inventory with transcribers, dates and texts](https://github.com/CIHAM-HTR/Liber/tree/c4d4d3e388f96639c44e9776674e279cc17e26fb)
· [CC BY data record](https://github.com/CIHAM-HTR/Liber/blob/c4d4d3e388f96639c44e9776674e279cc17e26fb/htr-united.yml).
The root LICENSE says MIT. Both the dataset record and README explicitly give CC BY 4.0 for
the dataset. The inventory identifies two French Livy translations by Pierre Bersuire and
the two Lisbon volumes of Nicolas Trevet's Latin commentary. Use individual shelfmark dates
from the inventory because its fifteenth-century entries exceed the collection metadata's
end date of 1400. Both dates fall before the cutoff.

## Local layout

Under each `dl/t641_<collection>/src`, preserve the archive paths in the manifest. The version is
the commit in the corresponding link above. To check the files from this worktree, run

```sh
nice -n 10 python3 -I -B scripts/t641_sources.py ~/Source/voynich-log/dl | diff -u results/t641/SHA256SUMS -
```
