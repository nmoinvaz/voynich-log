# T641 · Ordinary prose line starts

Fixed before computing any opening share for #250. Dates, prose identification, rights, credits,
versions and file hashes are in [sources](sources.md). This is a convenience sample across three
ALTO datasets. Select twelve distinct witnesses with dated prose and at least 400 physical text
lines. Use the Lisbon volumes as one witness following LIBER. The two copies of Bersuire represent
separate manuscripts, not independent works. No verse arm. Counts are from XML inventory only.

| ID | Manuscript | Date | Language | Prose | Main lines |
|---|---|---|---|---|---:|
| L1 | Montpellier H 318 | 1100–1299 | Latin | Medical treatises and recipes | 414 |
| L2 | Munich Clm 13027 | 1250–1299 | Latin | Medical treatises | 609 |
| L3 | Paris BnF Latin 16195 | 1250–1299 | Latin | Medical questions | 430 |
| L4 | Paris Sorbonne BIS 193 | 1300–1399 | Latin | Wodeham commentary | 598 |
| L5 | Paris Mazarine 915 | 1300–1399 | Latin | Wodeham commentary | 418 |
| L6 | Leipzig UBL 758 | 1320–1340 | Latin | Annunciation teaching text | 460 |
| L7 | Vatican Pal. lat. 373 | 1400–1499 | Latin | Plaoul lectures | 432 |
| F1 | Paris BnF fr. 412 | 13th century | French | Wauchier, saints' lives | 5960 |
| F2 | Paris BnF fr. 1728 | 14th century | French | Instruction of kings | 593 |
| B1 | Paris BnF NAF 27401 | 14th century | French | Bersuire, Roman history | 1000 |
| B2 | Paris BnF fr. 263 | 15th century | French | Bersuire, Roman history | 1043 |
| B3 | Lisboa Il. 134–135 | 15th century | Latin | Trevet commentary | 1735 |

## Physical lines and split words

Count alphabetic ALTO TextLines in main zones, including numbered main columns and unlabeled blocks
when present. Keep default, main and unlabeled lines. Exclude explicitly labeled headings, running
titles, marginalia, interlinear additions and drop capitals. Keep ALTO order in each block. Treat
block starts as potential page or column starts since some images span facing pages. Treat explicit
initial pilcrows as paragraph starts. Report these openings apart. The primary test uses later lines.
For adjacent pairs use consecutive words' line initials within a text block, without joining blocks.

Split at whitespace and punctuation. Case fold and remove combining marks, retaining alphabetic
abbreviation signs as letters. Retain each physical line. Some split words lack hyphens. Build a
reference vocabulary of interior words only, pooled by language. Exclude a line's initial token
if its predecessor ends in a hyphen or equals sign, if the joined form occurs internally and the
separate form is less frequent there, or if the initial token is unattested internally and the
preceding line has no terminal punctuation. Take the next available word as opener. Count losses
by reason. Omit empty lines. This heuristic may reject genuine rare words and miss unmarked splits.
It does not recover punctuation, spacing, missing capitals or paragraph breaks absent from the XML.

## Measurement and controls

Use T632's exact moments for each initial letter present in at least 100 words of the tested lines.
For each line, sum p = k/n and p(1−p), where k words of n have that initial. Call a manuscript
Voynich-sized if one letter has opening count ≥ 2.4 times expectation and another ≤ .4 times, both
at least five shuffle standard deviations away. Ordinary if at least one quarter qualify, unusual
if none qualify, otherwise mixed. Secondary T586 same-initial O/E uses the exact expectation for
random line order per block. It is not part of the decision.

Reproduce T632's ZL rows at printed precision and check split handling on invented lines. For each
witness start Random(641) and shuffle words independently within each later line twenty times.
Require at most one Voynich-sized shuffle. On each shuffle plant a preference for one letter and a
shortage for another. Choose a feasible pair from line multisets only, without observing openings.
Choose the shortage with greatest expected count, then the preferred initial with greatest expected
count, requiring enough lines to reach each threshold and its z cutoff at the first integer crossing.
Move the shortage away first, then the preferred initial forward. Stop at the ratio thresholds.
Infeasible plants count as misses. Require the planted letters to meet both criteria in at least
18 runs per witness. Stop before real measurements on any failure. Report which controls lack power
and retain the whole fixed sample. Do not replace manuscripts or vary thresholds after scoring.
