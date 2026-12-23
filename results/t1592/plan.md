# T1592 plan: independent recount of T378

Written before any count. Issue #1195.

## Sources read

- `results/t378/` (both reports and both logs), the T378 row of tasks.csv, F387.
- One grep also printed the T376 row, F384, F390 and the start of F1336 (T1253). The issue allows the first three.
- Headers only, with the issue's awk command: `scripts/t378_allographs.py`, `scripts/t376_display_forms.py`, `scripts/vx.py`. Each printed its module docstring and nothing else.
- The head of the ZL3b-n and Latin.xml data files.
- No T378 or T376 code body, and no import of either.

## Stated by the reports and headers

- Word types with at least 5 tokens. Minimal pairs differ in one glyph at one position.
- Similarity: mean cosine of left-neighbor, right-neighbor and page counts, neighbors within the line.
- Residual against all one-glyph minimal pairs of similar frequency. z of the glyph pair's mean residual.
- Glyph pairs with at least 10 minimal pairs.
- ZL paragraph lines with Currier language. Latin is Bible words (first 60k) poured into the Voynich lines.
- Planted control: u written V at rate .5.
- Gate: planted u/V is the top Latin pair with z >= 5.
- Candidate: A+B z >= max(5, plain Latin top z + 2) and mean residual >= .5 x the planted pair's.

## My choices for unstated steps

1. Loci: every IVTFF locus whose type starts with P. Page language from the header's `$L`.
2. Text: drop `<!...>`, `<%>`, `<$>`. `<->` and `<~>` break words. `[a:b]` reads a. `{ab}` reads ab. `@NNN;` reads `?`. Drop `'`. Split at `.`, `,` and spaces. Lowercase. Drop any word with a character outside a-z. Drop empty lines.
3. Glyphs: `cth ckh cph cfh ch sh`, else one letter. Latin: one letter.
4. A+B: lines on pages with language A or B. A, B: that language alone. Types and the 5-token floor are per text.
5. Latin: `dl/bible/Latin.xml`, all `seg` texts in order, lowercased, runs of a-z, first 60,000. Pour over all paragraph lines of the transcription, each line taking as many words as it has. Pages are the Voynich pages.
6. Plant: each u becomes V with probability .5, per occurrence. Seeds 0 to 19 of `random.Random`.
7. An empty context vector gives cosine 0. No line-boundary token.
8. Frequency bin: (floor log2 of the smaller token count, floor log2 of the larger). Residual = similarity minus the bin mean.
9. z = mean residual / (sd / sqrt(k)), sd the population sd of all residuals of the text, k the glyph pair's minimal pairs. Rows sorted by z.
10. Position: first if position 0, else last if final, else inside.

## Deciding rows

Every number in F387 and in the issue's hypothesis, the planted-control gate, and the call per transcription (ZL, IT2a). The other cells of the two report tables are compared and reported, but do not decide.

## Tolerances

- Exact rows (all Voynich and plain Latin counts, positions, residuals, z): counts equal. Residuals equal at 3 decimals. z equal at 1 decimal.
- Draw-based rows (anything from the planted text, including its minimal-pair total, the u/V row and the residual bar .046/.047): |target - mean| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit. SE_target is the sd of one draw over my 20 seeds, SE_own that sd / sqrt(20). For the residual bar both sd are halved.
- Gate shares at 0 or 1 use the pooled value, as the issue states. A gate decided by one draw is judged by this rule, not as exact.
- If the reviewed code makes a value draw-based that I treat as exact (a shuffle z), that value takes the draw rule with the code's draw count. Both readings are then reported.

## Decision

- supported: every deciding value matches, and the gate and calls follow.
- refuted: a deciding value fails, shown with a concrete case.
- undecided: a check cannot run.

After my counts are pushed I may read T378's code. Each step the reports left open is listed in `unstated.csv` with its effect, and the judgment uses the code's convention. If the logged values reproduce only with the loader as it ran when T378 was logged, the judgment uses that loader and reports the committed loader beside it.

## Run

`python3.14 -I -B`, standard library only, one process at `nice -n 10`. Data from `~/Source/voynich-log/dl`.
