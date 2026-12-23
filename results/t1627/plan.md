# T1627 plan: recount of T069

Written before any value was computed.

## Read before this plan

results/t069.md, results/t068.md, the T069 and T068 rows of tasks.csv, F063 and F064, and issue #1230.
The T068 row defines its traits by reference, so the T045, T054 and T066 rows and F048, F049 and
F062 were read too. F048, F049 and F062 carry notes from later recounts (letters edited rather than
glyph units, same page only, ties ranked by order, 8-word lines, a brace-deleting loader). Of the
reviewed scripts only the docstrings were printed. The sr files were looked at (line and word counts,
first 500 characters of the 0.004 set).

## Inputs

- results/naibbe/sr_{0.004,0.02,0.05,0.10}.txt. The `_plain` and `_respaced` files are not used,
  because only the unsuffixed files hold the logged 33,288 groups.
- Voynich reference: dl/ivtff/ZL3b-n.txt (~/Source/voynich-log/dl).

## Trait definitions and choices for steps the reports leave open

| Step | Reading used in the blind count |
|---|---|
| Voynich lines | paragraph loci (type P) of ZL3b; language from the page header $L |
| Voynich cleaning | `{...}` deleted with its letters, `<...>` removed (`<->` breaks a word), `[a:b]` takes a, `.` and `,` break words, words with any character outside a-z dropped |
| Naibbe lines | all groups in file order, cut every 8 words |
| Pages | Voynich: the manuscript page. Naibbe: consecutive 300-word pseudo-pages |
| Glyph | units: cth, ckh, cph, cfh, ch, sh, else one EVA letter |
| Edge MI | MI in bits of (last glyph of word, first glyph of next word) over adjacent words in a line |
| Edge MI excess | observed minus the mean over 5 shuffles of words within pages, line lengths kept |
| Across-space O/E | count(a,b) over count(a as last) x count(b as first) / number of across pairs |
| Within-word O/E | the same over adjacent glyph pairs inside words; 0 if the expectation is 0 |
| Stream rho | Spearman over cells with across expectation >= 20; ties ranked by order, cells sorted |
| Edit distance 1 | one substitution, insertion or deletion of an EVA letter; identical words do not count |
| Neighbor-relative excess | share of all words with such a relative among the 10 previous words of the same page, minus the mean of 5 within-page shuffles |
| Lag k repeats | pairs k apart in a line that are equal, over the exact expectation under a within-page shuffle (per page: pairs x sum c(c-1) / n(n-1)) |
| Shuffle stream | random.Random(1627), restarted for each text and trait |

Where the reviewed code turns out to differ, numbers are judged under its convention (issue rule).

## Deciding values and tolerance

| Rows | Logged | Kind | Match if |
|---|---|---|---|
| groups, 4 rates | 33,288 | exact | equal |
| edge MI excess, 4 rates and Voynich A, B | +0.007 +0.009 +0.009 +0.006; +0.118 +0.226 | draw | abs diff <= 4 x sqrt(2) x SE_own + 0.0005 |
| stream rho, 4 rates and Voynich A, B | -0.09 -0.20 -0.06 -0.08; +0.46 +0.62 | exact | equal at 2 decimals |
| neighbor-relative excess, 4 rates and Voynich A, B | -0.5 -0.4 -0.5 -0.8 %; +4.0 +2.8 % | draw | abs diff <= 4 x sqrt(2) x SE_own + 0.05 point |
| lag 1 minimum and maximum over rates; Voynich A, B | 0.43, 0.51; 1.25, 1.24 | exact | equal at 2 decimals |
| lag 2 at 0.004 and 0.10 | 0.75, 1.07 | exact | equal at 2 decimals |

SE_own is the standard deviation of the 5 shuffled values over sqrt(5). SE_target is taken equal to it
until the code shows its draw count. If the code estimates a lag value from shuffles, that row is
judged by the draw rule. The Voynich +2.4% (A, real pages, T054) is reported, not deciding.

## Call

Gates at every rate: edge MI excess < +0.089 (coupling not reproduced) and neighbor-relative excess
< +2.0% (reuse not reached). "Stream rho <= 0" must hold at every rate.

supported if every deciding value matches and the gates and the call follow; refuted if one fails;
undecided if a value cannot be computed.
