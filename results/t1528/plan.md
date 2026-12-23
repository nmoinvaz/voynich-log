# T1528 plan: independent recount of T692 (items 6 and 10 by hand)

Written before any count of this recount was committed. Read so far: results/t692/, the reports of T668 and T389,
the T692, T668, T389 and T1528 rows, F804, and the quoted docstrings of scripts/t668_hands.py, t668_graph.py,
t389_panel.py, t358_vertical_echo.py, t357_null_audit.py, t402_end_lock.py, t549_glance_habits.py, t549_report.py,
t328_gap_junction.py and t459_hands.py. No other line of those files. One scratch parser pass was run before this plan
to fix the parse against T692's line and word counts (step 2); no item value was computed.

## What is counted

Both readings (ZL3b-n deciding, IT2a-n beside), groups all, 1, 2, 3, 5, A-1: lines, words, words of 2+ glyphs, pages,
layouts; item 6 (pairs, O/E at d = 0, peak, z0, positive, page bootstrap); item 10 (value per layout, hand minimum,
window SD, page bootstrap); item 6 gate (calibrated share, added peak, detections of 20 unplanted, half and full,
mean peak and z0, pass); the two item verdicts.

## Parse (natural readings, fixed)

1. Loci of type P in file order. Page header gives $L and $H; $H comes from ZL3b for both readings, $L from the file
   read. Pages named f<number><r|v>[<number>] (so fRos is out).
2. Lines of pages with $L A or B. Drop <! >, <%>, <$>. <-> and <~> break words, as do . and ,. [a:b] takes a.
   Braces are removed and their letters kept. A word with any character outside a-z is dropped. Empty lines are dropped.
3. Glyphs: ch, sh, cth, ckh, cph, cfh are one glyph each; every other letter is one.
4. Hands 1, 2, 3, 5 by $H; A-1 = $L A with a hand other than 1; "all" = every line kept, with or without a hand.
5. Item 6: each non-first word of a line against the previous kept line of the same page. Offsets in glyphs with one
   space between words. The covering word is the last upper word starting at or before the lower word's start; no pair if
   that start is past the upper line's end. Upper word d words from it, d = -2, 0, +2. Match = same first glyph.
   Null: permute lower first glyphs within (page, fifth of the lower line by word index, parity of the lower line in its
   page). E and the null SD are the exact permutation moments (no draws). O/E per d; peak = O/E(0) - mean O/E(+-2);
   z0 = (O - E)/SD at d = 0; positive if peak >= .05 and z0 >= 4.
6. Item 10: per layout, the group's words of 2+ glyphs in order; 200 windows of 150 consecutive words, start uniform,
   Random(402) fresh per layout; value = mean over the window's words of P(final | its last glyph) in the window.
   Hand value = minimum over layouts with at least 151 words. Positive if >= .777.
7. Gate base: words from the second on shuffled within (page, fifth). Plant: walk the lower words; if the first glyph
   differs from the covering upper word's, with probability frac swap with a random later non-first word of the page
   that starts with that glyph. frac by bisection (12 steps on [0,1]) on 3 bases (seeds 691000-2, plant Random(seed))
   so the mean added peak is +.02647 (half) or +.05293 (full). Runs i = 0..19: base Random(692000+i), plant
   Random(693000+i) half, Random(694000+i) full. Pass = at least 16 of 20 and at most 2 false positives of 20; groups
   under 50 lines are not gated.
8. Page bootstrap: 1,000 page resamples for the peak, 200 for item 10 (each with 200 windows), 2.5 and 97.5 points.

## Tolerances

- Counts (lines, words, pages, pairs) and yes/no calls built from counts: exact, to the last printed digit.
- Draw-based values: |T692 - recount| <= 4 * sqrt(SE_t^2 + SE_own^2) + half the last printed digit. R is the draw
  count of T692's code once read (1,000 permutations until then). SE_own = 0 where this recount uses exact moments.
  - z0: sqrt((1 + z^2/2) / R).
  - O/E: (O/E) * SD / (E * sqrt(R)); peak: sqrt(se0^2 + (se_-2^2 + se_+2^2)/4).
  - detections of 20: sqrt(p(1-p)/20) per run; at 0 or 1 in either run both SEs come from pbar =
    (hits_t + hits_own + 1)/(20 + 20 + 2).
  - mean peak, mean z0 over 20 texts: own SD over texts / sqrt(20), used for both sides.
  - item 10 value: window SD / sqrt(200) per side; window SD: SD / sqrt(400) per side.
  - bootstrap points: sqrt(q(1-q)/B)/f per side, f the density of this run's draws at the point.
  - added peak and share: SD over the 3 calibration bases / sqrt(3) per side.
- A positive or pass flag matches if equal, or if the value behind it matches within the above and lies within that
  tolerance of the threshold (a gate decided by one draw).

## Deciding rows

ZL3b only: line, word, page and pair counts of groups all, 1, 2, 3, 5, A-1; item 6 peak, z0 and positive for all, 1, 2,
3; O/E at d = 0 for 1, 2, 3, 5; item 6 detections (false, half, full) and mean full-plant z0 for 1, 2, 3; gate pass for
all five groups; item 10 values for all, 1, 2, 3 and hand 3's A words; false positives for all groups; the item 6
verdict. IT2a and every other row is reported and not deciding.

## Decision

supported if every deciding row passes (under the reviewed code's conventions where T692 leaves a step unstated) and
the gate outcomes and the untestable call follow; refuted if one fails, with the case; undecided if a check cannot run.
