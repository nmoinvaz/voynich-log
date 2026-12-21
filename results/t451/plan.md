# T451 plan: labels as abbreviated plant and star names

Written before any Voynich label was scored. Script: `scripts/t451_label_names.py`.

## Hypothesis

A scribe labeling drawings writes the plant's or star's name, shortened to fit the room. Standard scribal abbreviation (T448's heavy rules) shortens names, evens out their lengths and locks their last signs. If so, abbreviated Latin plant names and star names should look like Voynich plant and star labels on word-length CV and end lock, and plain names should not.

## Data (public domain or freely licensed; see sources.md)

| Set | Source | Unit |
|---|---|---|
| Plant names | Macer Floridus, *De viribus herbarum*, headings (77), and Walahfrid Strabo, *Hortulus*, headings (23), Latin Wikisource; pooled, normalized, deduplicated | one name per heading, words kept apart |
| Star names | IAU Catalog of Star Names, ASCII names of stars with an `HR` designation approved by 2017-09-05 (traditional names of naked-eye stars; later modern names dropped) | one name per star |
| Voynich plants | ZL and IT2a loci `Lp` and `Lf` | label words |
| Voynich stars | ZL and IT2a loci `Ls` | label words |
| Voynich zodiac (descriptive) | `Lz` | label words |

`dl/dioscorides` is Greek (Wellmann) with no chapter headings, and `dl/stars` is a CDS 404 page, so neither is used.
Names are normalized as in T448 (`norm`: a-z, j to i, v to u). Voynich labels are parsed as in T390 `labels` (markup cleaned, labels with any non-a-z character dropped). Words split on `.`; `,` (uncertain space) joins. Split-on-`,` is a sensitivity row. Glyph units are `vx.glyphs`.

## Abbreviation

T448 `abbreviate(word, heavy=True)` on each name word (imported, not copied). Plain = letters as is. Light is descriptive.

## Measures

1. Word length in signs: mean, CV, histogram.
2. End lock MF (T402: mean P(final | last sign), words of 2+ signs). Labels are few, so MF is computed on random subsets of n words, n = the smaller of the Voynich class and the name set, 2,000 draws each, for every set in the cell. Same n for all sets in a cell.
3. Final-sign distribution: share of label or name words ending in a closer (`y n r l m s g` for Voynich; the same sign classes cannot apply to Latin letters, so Latin gets top-3 final-sign share and last-sign entropy instead).
4. Share of two-word labels or names.
5. Second words: share of second words in the 3 commonest second-word types, against first words.

Measures 3 to 5 are descriptive. The decision uses 1 (CV) and 2 (MF).

## Controls (run first, output kept)

| ID | Control | Pass |
|---|---|---|
| C1 | Heavy abbreviation shortens names by >= 20% in mean signs, for plant names and for star names | both >= 20% |
| C2 | The small-n MF reads the lock: Voynich A paragraph text minus plain Latin Bible, same n | >= .25 |
| C3 | T448's control at small n: Bible heavy minus plain MF | >= .03 |
| C4 | Planted lock: plain names with a final `y` sign appended read higher MF | >= +.10 |
| C5 | The label parser reproduces T390's counts: Ls 74 (ZL) and 76 (IT2a) after the same filter | equal |

If any control fails, report it and do not score the Voynich labels.

## Rule (fixed)

Target t = the Voynich label value for the class (plants or stars) in the same transcription, at the same n for MF. A name set matches a measure when |value - t| <= max(.25 |t|, floor), floor .03 for MF and CV (T448's band). Cells: plants and stars, each in ZL and IT2a (4 cells).

* Moved: plain misses the measure and heavy matches it.
* Alternative: Timm's generator words, one per name, drawn with the same sign length as the heavy-abbreviated name (200 draws, mean). Same n and band.
* **Favored:** in all 4 cells heavy matches both CV and MF, plain does not match both, and heavy's MF lies no farther from t than the Timm words' MF.
* **Refuted:** nothing moved into the band, on CV or MF, in any cell.
* **Undecided:** anything else, including heavy matching but Timm matching as well or better.
* **Control-failed:** any of C1 to C5 fails.

Not part of the rule: the second-word, two-word share and final-sign measures. If names have almost no two-word forms, that is reported as a limit of the name sources, not as evidence against the hypothesis.

## Abstention

With 80 to 100 plant names and about 60 usable Voynich star words per cell, a measure inside the sampling noise of the target band is reported with its bootstrap interval. The Voynich target gets a bootstrap 95% interval (labels resampled, 1,000 draws). If its half-width exceeds the band half-width for CV or MF, the cell is marked noisy; a noisy cell cannot count toward favored.

## Exploratory (labeled as such, only after the rule is applied)

Anything else tried after seeing results, such as room-fitted truncation, sensitivity to `,` splitting, or the zodiac labels, is marked exploratory in the report and never changes the verdict.
