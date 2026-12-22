# T770 plan: does a line's opener pair with the second word of the line above?

Fixed before any observed total. Script `scripts/t770_second.py`, run by `scripts/t770_run.sh`. Issue #373 gives the rule, with its control amended before any score (eace62dc); this file fixes the readings it leaves open.

Seen before fixing: no unit count and no total on these units.

## Units

- Text: ZL3b-n (decides) and IT2a-n (beside), read as written by T762's loader. A rare-glyph code or a braced group holding one is one glyph; `?` is one glyph.
- Paragraphs: as T767 (T760's split: `<%>`, `<$>`, page change).
- Pair: two consecutive lines of one paragraph. The upper line is never the paragraph's first line, so T767's heads are out.
- Opener above: T658's class of the first glyph of the upper line's first word. It must be y, o, d, s or q.
- Second word: the upper line's second word not starting with `?`. Third word: the next such word. A word after a drawing gap counts; the number of second words that follow one is printed beside.
- Lower: T658's class of the first glyph of the next line's first word. A pair whose lower line opens on `?` drops.
- A pair needs a second word. The control uses the same pairs.

## Statistic

- Total count of T658's seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper word above lower opener.
- Two exchanges of the lower openers, 10,000 draws each, `Random(770)`: within page, and within page and the upper opener's first-glyph class. p is the upper tail, (1 + draws at or above O) / 10,001.
- E is the exact expectation under each exchange. A stratum of one pair cannot move; it adds the same to O and to the null.
- O/E interval: central 95% of 2,000 page draws, `Random(770)`, with each exchange's own expectation.

## Control

On the same pairs, the first word above against the lower opener: p < .05 and O/E > 1 under the page exchange. The second exchange fixes these pairs by construction, so it cannot judge them.

## Gate (exchanged data only)

Per reading, 20 copies exchanged within page. Each gets a planted total drawn from Binomial(n, 1.31 E / n) (T739), n the pairs and E the page expectation; a goal at or below the copy's own total leaves it as drawn. Swaps are T708's plant, within page. A copy is detected if its plant completes and it has p < .05 and O/E > 1 under both exchanges. Fewer than 16 of 20: untestable.

## Verdict, on ZL3b, in this order

1. **void** if the control fails.
2. **untestable** if the gate fails.
3. **carries** (the rival) if the second word has p < .05 and O/E > 1 under both exchanges.
4. **glance holds** if both intervals' tops are under 1.31.
5. **undecided** otherwise.

Beside, with no verdict: Currier A and B; the third word; IT2a; O/E per pair.

## Checks

The `fixture` phase reads a toy transcription with one case per rule and runs T739's own fixture. Each of `--mutate=head`, `cross`, `opener`, `skip`, `strata` and `cut` must make it fail. After scoring, an independent parser recounts units, O and E.
