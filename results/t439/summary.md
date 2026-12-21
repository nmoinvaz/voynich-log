# T439: stroke classes, paragraph ends and drawing gaps, as the scribe's pen meets them

Each test's rule, falsifier, competing mechanism and controls are in its script's docstring. All were fixed before the Voynich was scored, and each controls file was committed before its scoring run. ZL3b-n is primary and IT2a-n the replication, archive revision 816e49d8. Files whose names end in 2, 3 or 4 (`t439b2`, `t439c3`, ...) are exploratory and carry no rule.

| Test | Question | Controls | ZL | IT2a | Verdict | Commit |
|---|---|---|---|---|---|---|
| T439a | With the rest of the next word fixed, does the end glyph still pick the first stroke's class (stroke rule vs word types)? S = class share of the conditional junction; p against 1,000 random partitions | Class-led synthetic: p < .01 in 10/10 runs. Identity-led: 0/10. Word-type: z < 3 in 10/10. Run 1 (`t439a_controls_v1.md`) set p = 1/201 when S was undefined | S .620 (random median .324), p .008, z 32 | S .613 (median .328), p .013, z 20 | undecided (bar: p < .01 in both) | 44c6ea7 |
| T439b | Where do B paragraphs' missing short last lines go? rho = share of the missing 1-3-word mass that lands on 4+-word last lines under .70 fill | Plants: pad .98 / .99, plan .63 / .61, run to the margin .00 / .00. Bars a .315 / .305, b .806 / .802 | rho .90 (.63 to 1.22) | rho .83 (.61 to 1.06) | undecided between pad and plan; run to the margin lies below both CIs | b57383d |
| T439c | Is the post-stem start a restart of the pen, or a register of words beside the drawing? R_NB = shift of the word before the stem and the second word after it, given their junction | Half the neighbours planted with post-stem words: .50 / .52. Junction-matched swap: +.087 (-.011 to +.186) / -.043. Naibbe and Timm poured: D CI includes 0 | R_NB .147 (.010 to .282) | R_NB .160 (.016 to .301) | undecided; second word after a stem: R -.08 / -.05 | 5f88203 |
| T439d | Is the word before a drawing gap sized to the room before it, as a line's last word is? F = T434b's fit slope on the words before a gap | Own-word pours: fit .157 / .099 vs threshold .025 / .024; bars .091 / .062. Version 1 (all three streams) failed in IT2a (`t439d_controls_v1.md`) | F .234 (.179 to .304) | F .111 (.061 to .222) | undecided (ZL above its bar; IT2a CI lower .061 vs bar .062) | f5c8a45 |
| T439e | On B paragraphs T439b never used (those with an uncertain reading), do last lines gather near half a line? H = share in [.4, .7) minus the pour's | Plan plant H +.110 (CI excludes 0) in ZL. In IT2a only 14 paragraphs: plan plant CI lower .000, so it failed | H +.256 (+.122 to +.375), 74 paragraphs | not scored | control-failed (IT2a). ZL alone clears its bar | 11cdd8d |

## Specificity against Naibbe and Timm

- **T439a.** Given the rest of the word, the generators' end-glyph pull has no class structure. Naibbe has S .514 (p .151) and Timm .304 (p .640), while the Voynich has S .62 at p .008 / .013. If the Voynich's trait holds, it is its own. But the verdict is undecided.
- **T439b and T439e.** Naibbe has no lines. Timm's own paragraph-final lines (`t439b3.md`) pile up at fill .2-.3, which is its 15-character minimum. Their [.4, .7) share is .32, the pour's level. The Voynich B has .56 / .56. So the half-line ending is not Timm's (exploratory).
- **T439c and T439d** cannot occur in either generator, which has no drawings. Poured with the Voynich's gaps, both give nothing (T439c D_NB CIs include 0).

## Exploratory checks

- **The landing word alone loses q, t and k** (`t439c.md`, `t439c3.md`). The second word after a stem starts as a mid-line word. The word before a stem keeps its q/t/k (.17 vs .20 mid-line). On curve-led first glyphs, the post-stem word is .66 / .64 line start and the rest mid-line. That mixture predicts a non-curve share of .27 / .26. The observed share is .05 (ratio .19 / .19, CI .12 to .26). Tall gallows (t, k, p, f) fall to .03 of the prediction, q to .27 and l/r to .41. Gallows inside a bench (cth, ckh) are not lost (.015 vs .014 mid-line). Two effects add up here. The restart brings back line-start forms (d, y, s). Separately, the first stroke after a stem is a curve, and a gallows can come only after it (ok-, ot-, cth-).
- **The word before a stem starts like a line's last word** (`t439c2.md`, `t439c4.md`). Measured as a share of the line-final words' own shift, it is .81 / .75 in A and .57 / .67 in B. This is not its position in the line: position 2+ alone gives .36 / .34 toward the post-stem profile in A. It is not word length either: with length held fixed, D toward the line-final profile stays .30 / .28 (A) and .17 / .20 (B). Line-final words themselves start differently given their length (A D .40 → .40), mostly with more d (A .29 vs .10 mid-line) and less ch/sh. This is partly the edge-only forms of F072.
- **B paragraphs end near half a line** (`t439b2.md`, `t439b2.svg`). Last-line fill peaks at .5-.7 (ZL .23 in .5-.6, IT2a .22 in .6-.7). Full last lines are rarer than in the pour (.06 / .08 vs .11). There is no pile-up at exactly 4 words: ZL has .09 there, the pour .10 and the pad plant .42. The missing short endings land on lines of 5-7 words. This is neither minimal padding nor a proportional plan. On held-out ZL paragraphs the hump replicates (T439e, .60 vs .34).
- **T439d by subset** (descriptive). The word before a drawing is fitted in B as well as A: ZL B .25, A .23, quire M .34 (n 43). IT2a B .21, A .10. So in B the scribe sizes the word before a stem to the room (T439d) and starts it like a line-final word (T439c2). He does not give it a line-end glyph (T434e).

## Corrections

- T439a run 1 reported p = 1/201 when the conditional excess was at or below 0. Only the word-type control row changed. Kept as `t439a_controls_v1.md`.
- T439d version 1 controls failed in IT2a. Version 2 references the own-word pour, for the reason given in its docstring (F scales with word-length spread; T434b v1, T434j). Kept as `t439d_controls_v1.md`.
- In `t439a.md` the Stolfi rows sit under a header that reads "S (pen classes)". Their S is the Stolfi class share.
- STRUCTURE item 4 says the scribe restarts after a stem "without planning for it". In B, the word before a stem is sized to the room (ZL F .25, IT2a .21; descriptive subsets of T439d, whose pooled verdict is undecided) and starts like a line-final word. Only its end glyph ignores the stem (T434e). The planning shows in size and start, not in the end form.

## What it says about the scribe

Right after a plant stem he lands on a curve, never on a tall gallows and seldom on q. The second word after the stem is an ordinary mid-line word again. Before the stem he picks a word that fits the room and starts like a line's last word, in A and B alike. So he knew where the drawing stood when he wrote toward it. In B he does not give that word the line-end glyph.

B paragraphs end on about half a line. Short endings are avoided and full last lines are rare. The missing short endings land on lines of 5-7 words, not just past a minimum, so no word-by-word padding is visible. That fits a scribe who closes a paragraph when a line is about half written. Timm's generator, with its 15-character minimum, piles its ends at a quarter line instead.

Once the rest of the next word is fixed, the end glyph's pull on its first glyph keeps its stroke classes (S .62, p .008 / .013 against a bar of .01). That is undecided. Word types alone carry most of T437's marginal class share (.49 / .50 of .58 / .59) but leave the conditional one at zero.

## Open

- The curve-first rule after stems (T439c3) needs units no test has used. Every gap in both transcriptions is already used, and ring text has the profile everywhere (T434f). Coding gap kinds from the images, or a third transcription with its own gap marks, would test it.
- Half-line paragraph ends: ZL held-out confirms (T439e), IT2a has 14 held-out paragraphs. A third transcription's uncertain-reading paragraphs could decide it.
- T439a sits at the bar (p .008 / .013). A third transcription could decide the stroke rule within word types.
- T439d's IT2a misses its bar by .001. The drawing-first reading rests on ZL until another transcription or image-coded gaps settle it.
- Whether line-final words' d-rich, ch/sh-poor start (T439c4) is a line-end form like m, or a choice of word type at the margin.
