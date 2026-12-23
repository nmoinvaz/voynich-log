# T1378 plan: recount of T218

Written before any count. Sources read: the T218 section of results/t217_218.md, T218's row in tasks.csv, F216 and issue #981.

## What is counted

Text: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt and a Latin reference. Python 3.14 standard library, one process.

### Voynich parse (blind readings of unstated steps)

1. Page language is `$L=A` or `$L=B` in the page header. Other pages are dropped.
2. Paragraph loci only (locus type P). One locus is one line.
3. `<!...>` comments and `<%>`, `<$>` marks are removed. Other `<...>` marks (drawing breaks) split words.
4. `[a:b]` reads `a`. Braces are removed and their letters kept. A second pass deletes letters inside braces (the loader before T796).
5. `.` and `,` both split words. A word that is not all a-z is unreadable.
6. Pairs are adjacent words of one line, both readable.
7. A glyph is cth, ckh, cph, cfh, ch, sh or one letter. Stem is the word less its first glyph, and may be empty. Last-off is the word less its last glyph.

### Latin (blind reading)

dl/bible/Latin.xml (Vulgate), lowercased, letters only, one verse per line, first 35,000 words. Stems drop the first letter.

### Statistic

* 10 samples of 4,000 pairs, each drawn without replacement.
* MI is the plug-in estimate in bits over word types.
* Excess = MI - mean MI over 5 shuffles of the second words. Words, stems and last-off use the same sample and shuffles.
* Value = mean excess over the 10 samples. Ratio = mean stem (or last-off) excess / mean word excess.

## Rows and tolerances

Rows, for Latin, A and B: word excess, stem excess, stem ratio, last-off excess, last-off ratio (15 rows). Then the bar and the call.

Every excess and ratio is draw-based. A row passes if |T218 - own| <= 4 * sqrt(SE_target^2 + SE_own^2) + h.

* SE_own of an excess is the sd of the 10 sample values / sqrt(10).
* SE_own of a ratio is the delta-method SE: sd of (s_i - r*w_i) / mean(w), / sqrt(10).
* SE_target = SE_own * sqrt(own draws / target draws) = SE_own (10 samples each).
* h is half the last printed digit: 0.0005 for excesses, 0.005 for ratios.

The bar max(1.5, Latin ratio + 0.5) is exact: it must equal 1.5 to the last printed digit. The call must be the same.

Values T218 prints that are exact counts: none. Timm and model 3 rows are out of scope and taken as printed.

## Deciding rows

All 15 value rows, the bar and the call, since the issue's hypothesis names T218's Voynich and Latin values. Last-off is exploratory in T218 and does not enter the call.

## Decision rule

* T218's rule: supported if the A and B stem ratios are both >= max(1.5, Latin ratio + 0.5); refuted if both <= Latin ratio + 0.2.
* The model 3 ratio and no-plaintext stem MI controls are taken as printed (2.26 and 0.007).
* This recount: supported if every deciding row passes and the call follows; refuted if one fails under the judged reading, with a concrete case; undecided if a check cannot run.

## Reading used to judge

Where the blind reading differs from the reviewed code, the reviewed code's convention is used and listed in unstated.csv. The code is read only after the blind pass is committed and pushed.
