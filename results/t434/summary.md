# T434: line breaks, line ends and plant stems, as the scribe's pen meets them

Each test's rule, falsifier, competing mechanism and controls are in its script's docstring, fixed before the Voynich was scored. ZL3b-n primary, IT2a-n replication, archive revision 816e49d8. Pours put Bible, Naibbe and Timm words into the Voynich's own line widths (T434a). Exploratory files carry no rule.

| Test | Question | Controls | ZL | IT2a | Verdict |
|---|---|---|---|---|---|
| T434a | Does the length of line k depend on the first word of line k+1, as when a fixed text is filled greedily? G = beta(2nd word) - beta(1st word), greedy about +.5 | Greedy pours +.36 to +.64, all CIs above 0; threshold pours include 0 in 5/5 and 4/5. Version 1 without line k's last word failed its IT2a negative control | G -.115 (-.293 to +.078) | G -.068 (-.275 to +.130) | refuted: the breaks ignore the next word |
| T434b | Is the last word chosen to fill the room left? F = -slope of its length on where it starts | Naibbe and Timm pours: threshold .028, greedy .093, fit .119 (ZL); bar .073 / .071. Version 1's bar mixed in the Bibles, whose wider word lengths inflate F | F .218 (.178 to .262) | F .179 (.131 to .242) | supported |
| T434c | After a plant stem, does the next word open like a line start? R = post-stem shift over the line-start shift | Half-swapped plant R .63 / .53; mid-line swap -.01 / -.01; Naibbe and Timm poured with the gaps: CI includes 0 | R .670 (.553 to .804) | R .641 (.535 to .756) | supported |
| T434d | When the last word is fitted, does the body or the closer give way? | Closer-fit and whole-fit pours give the same split | not scored | not scored | control-failed |
| T434e | Does the end before a stem change as much as the start after it? Delta = R_start - R_end | Symmetric plant Delta includes 0, asymmetric plant above 0. Version 1 (foreign-page plants) failed its IT2a symmetric control | Delta +.430 (+.279 to +.571) | Delta +.370 (+.218 to +.517) | supported (asymmetric), in B; A near symmetric |

## Specificity

- **T434a and T434b are not the Voynich's own against Timm's generator.** Timm's `generateLine` fills each line to 55 characters by trimming or swapping words. In its own full lines (paragraph-final lines set aside) G is -.034 (-.078 to +.016) and F +.700 (+.682 to +.721): no lookahead, and a far tighter fit than the Voynich's (`t434t.md`). Both traits separate the Voynich from any text copied greedily from a finished stream (Bibles, Naibbe's or Timm's words poured), not from a generator that composes line by line. Naibbe's file has no physical lines, so it has no own-lines score. Handwritten human gibberish (Gaskell and Bowern 2022, 38 writers) shows no lookahead (G -.28, -.85 to +.09) and no fit (F .019, .008 to .108; `t434a2.md`, `t434b.md`).
- **T434c and T434e can't occur in either generator,** which has no drawings. Poured with the Voynich's gap positions, both give nothing after or before a gap. Timm's own lines do have a line-start shift, a third of the Voynich's (D_LS .32 vs .93).

## Exploratory checks

- T434a holds in A, B and herbal pages taken alone, but quire T (full-width text, 706 / 780 pairs) sits between: G +.115 / +.154, CI to +.41 / +.48 (`t434a2.md`). It also holds in glyph units (G -.08 / -.05) and with the first glyph stripped from the next line's words (-.10 / -.06; `t434r.md`). Lines are still filled to a width: words per line fall with word length at elasticity -.97 / -.93, as in the pours.
- T434b: paragraph-final lines, which stop short of the margin, give F .028 / .024. Dropping m-final last words leaves F at .214 / .175, so the fit is not only the line-final m (`t434r.md`). Part of the Voynich's F is general line tightness: the penultimate word also gives .13-.15. The last word's excess over the penultimate (+.07 / +.05) matches the fit pours (+.03 to +.07), not greedy (-.00 to +.01) or threshold (-.02 to -.04; `t434b2.md`).
- T434c given the rest of the word: R .59 / .57 (CI .42 to .73), so a different vocabulary after stems does not make it (`t434r.md`). On the same pages, weighted by post-stem counts (`t434r.md` section 5; T434c's own table pools all pages): after a stem d, y and s rise to line-start levels (d .17 vs .11 mid-line and .18 at line starts; y .14 vs .04 and .14; s .10 vs .04 and .09). But q, t and k nearly vanish (q .04 vs .11 and .16; t .002 vs .02 and .08; k .002 vs .05 and .02) and o rises (.24 vs .17 and .17). In q and o the post-stem start leans toward the labels (q .01, o .52), the other words written after a pen jump.
- T434e by layout: in B the end before a stem barely moves (R_end .15 / .16 vs R_start .56 / .62). In A it moves almost as much as the start after it (R_end .44 / .51, Delta +.15 / +.05, CI includes 0), as T374 saw.

## What it says about the scribe

The scribe did not lay out a finished text. Where a line breaks does not depend on the word that follows, yet the line is filled to a width and its last word is sized to the room left. So the word at each line end was chosen knowing the room, and the line break came before the next word was chosen. This fits writing or enciphering at the pen (Timm's generator does the same, harder). It does not fit copying a prepared text or ciphertext with other line breaks. After a plant stem he restarts the next word with line-start forms, but in B he does not end the word before the stem as at a line end. He treats the stem as a new start once he has crossed it, without planning for it beforehand.

Open: which part of the fitted word gives way (T434d control-failed); whether the text after a stem could be a separate column rather than the line's continuation (T357's missing margin rule after gaps argues against it, not tested here); quire T's intermediate G.
