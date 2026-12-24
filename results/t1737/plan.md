# T1737 plan: recount of T434b

Written before any count. Inputs read so far: results/t434/summary.md, the four t434b files, F495, and the T434/T1737 task rows.

## Data
- ZL3b-n.txt and IT2a-n.txt (dl/ivtff; identical to the archive copies at revision 816e49d8).
- Naibbe: archive voynich_20261028/controls/generated/naibbe_ciphertext.txt.
- Timm: archive voynich_phase6/data/timm_generated_text.txt (comment lines skipped).
- Bibles: dl/bible/{Latin,Italian,German}.xml, `seg` text, NFC, lowercase, runs of letters.
- Human gibberish: dl/gaskell (for the descriptive row only).

## Blind parse (first pass, most natural reading)
1. Paragraph loci only (type starting with P). Page = folio name. A paragraph opens at `<%>` and closes at `<$>`; a new page also closes it.
2. `<->` splits words; other `<...>` comments are removed. `[x:y]` takes x. Braces are dropped, letters kept. `@nnn;` becomes `?`. Words split at `.` and `,`; only a-z and `?` are kept.
3. Word length = characters. Line length = sum of word lengths + one per gap. Start of last word = line length - its length.
4. A line enters the regression if it is not paragraph-final and has a non-final neighbor line (k-1 or k+1) in the same paragraph. Width proxy = mean length of those neighbors.
5. F = -beta(start) in OLS of last-word length on start and width proxy, all variables demeaned within page.
6. CI: 2.5th and 97.5th percentiles of 1,000 page-cluster bootstraps.
7. Line-final shortening = mean last-word length / mean other-word length - 1, over the regression lines.
8. Pours: the source is read as one word stream (wrapping if needed) into the Voynich's pages, paragraphs and lines. Width = Voynich line length + U(0, mean source word length + 1). Greedy: add words while the line fits. Threshold: add words until the length reaches the width. Fit: greedy, but the last word is the one among the next 5 that fills the room closest without overflow.
9. G = beta(length of 2nd word of line k+1) - beta(length of 1st word of line k+1) in a within-page OLS of line k's length, within paragraph.
10. Bar M = midpoint of the mean threshold F and mean fit F over the Naibbe and Timm pours (version 2). Version 1: midpoint of the median threshold and median fit F over all five sources.
11. Gate: Naibbe and Timm fit CI lower bounds both exceed both threshold CI upper bounds.
12. Call: supported if the gate passes and the Voynich F CI lower bound exceeds M in ZL and IT2a; refuted if a CI upper bound is below M; else undecided.
13. Splits: hands from page header $H (1, 2, 3), language $L, quire $Q=T; "without line-final m" drops lines whose last word ends in m.

## Judging
After the blind pass is committed and pushed, the T434b code is read. Each step left unstated above goes to unstated.csv with its effect, and values are judged under the reviewed code's convention, computed by my own code.

## Tolerances
- Exact (match to the last printed digit): line counts, Voynich F (all, subsets, hands, without m, paragraph-final), Voynich penultimate slope, line-final shortening of the Voynich.
- Draw-based (Voynich CI bounds; every pour value; means, medians, bars): |target - recount| <= 4*sqrt(SE_target^2 + SE_own^2) + half the last printed digit. SE is the standard deviation of that value over 20 reruns of my own code with independent seeds (pour noise and bootstrap), using the draw count the target's code ran; SE_target = SE_own. The recount value is the run at seed 0. Where a value does not vary over my seeds, it is judged as exact.
- Set or dict order: the whole output is compared under PYTHONHASHSEED 0 to 4.

## Which rows decide
Deciding: Voynich "all" line counts, F and CI bounds (ZL and IT2a); Naibbe and Timm pours under greedy, threshold and fit (lines, F, CI bounds); their mean F; bar M; gate outcome; the call.
Compared, not deciding: G; line-final shortening; A, B and quire T subsets; Latin, Italian, German pours; own-line texts; version 1 bar; t434b2; per-hand F, without-m F and paragraph-final F (filed under "Exploratory checks" in summary.md, although F495 and the hypothesis repeat the hand and m claims; a failure there will be stated in the verdict text).

Verdict: supported if every deciding value matches and gate and call follow; refuted if one fails; undecided if a check cannot run.

Positive control: the gate (row 11) is reported before the Voynich is scored.
