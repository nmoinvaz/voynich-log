# T477: One key per sheet

Written before any scoring. Read first: ZL3b page headers (`$Q $B $F $H $I $L`), per-page and per-leaf token
counts, and the T386 re-keying search (`t386_two_keys.Search`). No overlap or gain was computed on the Voynich.

## Hypothesis

A 15th-century scribe working from loose bifolios set his glyph table anew when he took up each sheet.
Two leaves of one sheet then share one key; leaves of different sheets (same hand, same section) differ
by a glyph substitution.

## Strongest alternative

One global key, with sheets differing only in subject, season of writing, and chance. A re-keying search
then gains little between sheets, and what it gains is overfitting that a same-sheet pair shows as well.

## Units

- Sheet = bifolio: the four pages sharing `$Q` and `$B` in ZL3b. Eligible: exactly four pages, one `$H`
  (not `@`), one `$I`, text on all four.
- Stratum = hand x section. Eligible strata (>= 3 eligible sheets): H/1 (herbal A, 21 sheets), H/2
  (herbal B, 5), B/2 (biological, 4), S/3 (stars, 4). 34 sheets. Sheets with 6 pages or mixed hands or
  sections are dropped (mixed hand or section would confound a key change with a change of hand or subject).
- Half = leaf (the folio's recto and verso). Each sheet has two halves. A pair draws N tokens at random,
  without replacement, from each half; N = the smallest leaf in the stratum (99, 180, 460, 770). Within-sheet
  and between-sheet pairs share the same N, so overfitting is matched in size.
- Words are glyph tuples as in T386 (`zl_lines`, ligatures kept).

## Measure

Gain of a pair = best mapped overlap minus identity overlap, with T386's token-mass overlap of word forms
and its hill-climb (`Search`; starts: identity, frequency rank, 2 random; both directions, best kept).
Primary search is permutation-only (swaps), the form of a table reset. MING (glyph tokens needed to be
re-keyed) is 10, scaled down from T386's 20 because samples are 10 times smaller.

- within(S) = gain(S half a, S half b).
- between(S) = mean gain over partner sheets T in the stratum (up to 6 partners, fixed seed), each partner
  with both orientations (S_a with T_b, S_b with T_a).
- Delta(S) = between(S) - within(S). Delta of a stratum = mean over its sheets.

## Controls (run first, output kept whether they pass or not)

- Positive, planted: every sheet of a stratum gets its own random permutation of the stratum's glyph units
  (glyphs with >= MING tokens in the stratum), applied to both halves. Per sheet, recovery
  g = mean over its between pairs of (best planted - identity planted) / (unplanted identity overlap of the
  same pair - identity planted). A sheet is recovered if g >= .5. **Passes if >= 90% of the 34 sheets are
  recovered.** The planted Delta (Delta_pl) of each stratum is the effect scale.
- Negative: Latin Bible text (Vulgate) and Italian Bible text poured word by word into the Voynich's
  pages in folio order (single key, text drifts). The same pipeline gives Delta_neg and its planted
  Delta_pl. **Passes if r_neg = Delta_neg / Delta_pl < .25 for both.** Positive control on this text is
  also reported.
- If any control fails: report control-failed and do not score the Voynich.

## Decision rule (fixed before running)

r = sum over strata of (n_sheets x mean Delta_obs) / sum of (n_sheets x Delta_pl), pooled over the 34 sheets,
with a 95% bootstrap interval from resampling sheets within strata (numerator and denominator together).
The margin is M = .5: half the planted effect.

| Outcome | Condition |
|---|---|
| favored | r >= .5 and the lower bound of the interval > 0 |
| refuted | upper bound of the interval < .5 |
| undecided | otherwise |
| control-failed | a control above fails |

## Exploratory (labeled as such, never decisive)

Many-to-one search (T386's full move set); same-side halves (recto of one leaf plus verso of the other, as
in T282's flat-sheet writing) instead of leaves; per-stratum r; sheets with the largest Delta.
