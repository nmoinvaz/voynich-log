# T716 · The last word against the room left on its line

Fixed before any D by room is computed for #319. T667's published paragraph-final D is already known
(ZL A +.46484, B +.26525; IT2a A +.46909, B +.15595).

## Lines

T667's readers and selection (`t663_lines`), imported. A paragraph is what T667 treats as one: a marked paragraph
or, where a manuscript marks none, its block. Its last line is used when T667 counts it as a final line. The
script must reproduce T667's final-line records exactly, and its ZL and IT2a means, before anything else.

- D = (last word length − mean of the other words) / SD, with T667's SD: population SD over all words of the
  text's continuing lines. A word is one EVA glyph count (manuscripts: letters).
- Line glyph count: every word on the physical line, plus one for each space. In the Voynich an unreadable or
  rare unit counts as one glyph and the apostrophe mark as none. A drawing gap is one space.
- Room = 1 − final line's count / median count of the same paragraph's continuing lines. Continuing lines are all
  its lines but the last. Paragraphs with fewer than 2 are left out and counted.

## Statistic

Within each text, cut room at its 1/3 and 2/3 quantiles (linear). Bottom = room at or below the first, top = at
or above the second. T = mean D in the top minus mean D in the bottom. Interval: resample whole pages with
replacement 2,000 times, `Random(716)` per text, terciles held as cut; linear 2.5 and 97.5 percentiles.

## Gate

Per section, ZL first and IT2a beside. The plant never uses which final word sat on which line.

1. Replace every final word by a word drawn from all readable words on its page (same section).
2. The draw has weight exp(θ·s·length/SD) per word. s = +1, −1 or 0 as the line's room **before the last word**
   (1 − (count − last word − 1)/median) is in the top, bottom or middle tercile. That is what a scribe choosing a
   word would see.
3. Recompute the line's count, room and terciles from the new word, exactly as for real lines.
4. Choose θ by bisection so that the mean T over 200 calibration draws (`Random(1716)`) is half the section's
   paragraph-final D above. So "planted difference" means the T the code measures, not the increment injected.
5. Run 20 trials (`Random(2716)`). A trial detects when T's interval is above 0. Fewer than 16: untestable.

The same code at θ = 0 gives T when the last word ignores the line. Report its mean over the 200 draws and the
detections in 20 trials.

**Why θ = 0 need not give 0.** The last word is part of the final line's count, so a long last word lowers room
by itself. Room is kept as registered. θ = 0 shows the size of this pull.

## Verdict

As registered, over ZL's testable sections: room-driven if every one has an interval above 0; not room-driven if
every one includes 0 with T under a quarter of the section's D; else mixed. No testable section: no verdict.
Observed values are read after the gate is committed and reported for every section; an untestable one carries no
weight.

## Beside

Not in the verdict.

- Spearman rho of D against room.
- T with room before the last word, with its own θ = 0 value. Its pull goes the other way: a line whose other
  words are short has more room and a lower mean to beat.
- IT2a-n, and T652's 21 manuscripts through the same code, descriptive. No gate for the manuscripts.

## Added after the gate, before any observed D by room

The gate left both ZL sections untestable, and θ = 0 gives T well below 0. Beside the θ = 0 mean, report the 2.5 to
97.5 percentiles of T over its 200 draws, for both room measures, and where the observed T falls among them.
Descriptive only.

## Added after the observed values were read

Post hoc, takes no part in the verdict. The θ = 0 draw takes words from the whole page, which are shorter than real
final words. So also permute the real final words across the section's final lines, 2,000 times
(`Random(3716)`), recompute room and terciles, and report T's mean, 2.5 and 97.5 percentiles and the share of
permutations at or above the observed T, for both room measures.
