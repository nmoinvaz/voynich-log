# Voynich word system: what holds so far

Updated 2026-12-22, through task T681. Source: the private `voynich-log` repo (`findings.csv`, `results/`), archive revision 816e49d8.

**Nothing here is a reading.** These are measured regularities of the transcribed text (ZL, checked on IT2a where stated). The model is one way a scribe could produce them. The same habits could also produce meaningless text, so this structure is not proof of a cipher.

Paired numbers are Currier A / Currier B, or the two transcriptions where marked ZL / IT2a. z is a permutation z-score; O/E is observed over expected.

## The structure

```
                              ┌───────────────┐                    ┌───────────┐
                              │ opening above │                    │ next word │
                              └───────┬───────┘                    └───────────┘
                                      │                                  ▲
                                      │                                  │
                                      │ steers                           │ biases
                            ┌╌ word ╌╌│╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌│╌╌╌╌╌╌╌╌╌╌╌┐
                            ╎         ▼                                  │           ╎
┌───────────────┐   biases  ╎  ┌─────────────┐    picks column    ┌──────┴──────┐    ╎
│ previous word ├─────────────▶│ first glyph ├───────────────────▶│ core + last │    ╎
└───────────────┘           ╎  └─────────────┘                    └─────────────┘    ╎
                            ╎                                             ▲          ╎
                            └╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┆╌╌╌╌╌╌╌╌╌╌┘
                                                                          ┆
                                                                          ┆ spelling
                                                                          ┆
                            ┌╌ on the desk (model) ╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┆╌╌╌╌╌╌╌╌╌╌┐
                            ╎                                             ┆          ╎
                            ╎ ┌────────────────┐    looked up      ┌──────┴─────┐    ╎
                            ╎ │ plaintext unit ├┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄▶│ key column │    ╎
                            ╎ └────────────────┘                   └────────────┘    ╎
                            ╎                                                        ╎
                            └╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┘
```

Solid arrows are measured ties; the order of choice they suggest is a reading (item 3). Dashed arrows are the best current model's assumption, not a measurement.

1. **A word has three parts.** About one glyph at each end adapts to the neighbors. The core between them carries the word-to-word links (T219, T225). It holds in IT2a and under a within-page null, which takes away about half of A's core link (44% ZL, 57% IT2a; F462); in A it survives dropping any quire, but in B the adapting last glyph rests on a few quires (without quire T, f103–f116, the B result falls under its bar; T414, F462–F463). Inside the word the columns are chosen together, not one by one: in Stolfi's five layers B's are tied nearly as tightly as a syllable script's slots and A's about half as tightly (D .07 A, .11 B; Korean, Latin, Italian syllables .12–.14; free columns 0), though Timm's copying generator ties them as much as A. The prefix goes with the core (`qo-` with `k`/`t`), while the two ends barely depend on each other, as if each were set by a different neighbor (T395, F418; the tie pattern is exploratory). Which choices the neighbors set (T412d, F446; page held fixed in T412d2, exploratory): `q`, `a`/`o` and, in B, `k`/`t` follow the previous word's last glyph; `l`/`r`, `ch`/`sh` and, in B, the `d` before `y` follow the next word's first glyph. In A these ties are weak (z 2–5) and `a`/`o` leans on both neighbors. The `e` and `i` stroke counts follow neither and are barely fixed by the word itself (the word fixes .09–.17 of a run's length; natural double letters .58–.77; T412b, F444). By the rule only B's `i` runs are as free as a tally; the others are partly free, and Timm's generated runs are as free too. The `t`/`k` inside a bench (`cth`, `ckh`) is the same choice as a plain `t`/`k` (T412c, F445; mostly B). The body barely fixes its closing unit: it fixes a sixth to a fifth (natural stems about half), and a body takes 61–73% of the closers chance allows (natural 24–27%); what it does fix falls into a few shared classes, as in Timm's generator, so it is no sign of a Latin-like declension (T419b, F458). Longer bodies take shorter closers, more than in Latin, Italian or German, even with the word start held fixed (T419d, F460), but as much as in Naibbe's and Timm's generated text, so it probably follows from bounded word lengths (T431, F487, exploratory). Whether the closer pads to a width can't be tested with the EVA font's nearly even widths (F486).
2. **The previous word's last glyph biases the next word's first glyph.** This "junction" holds inside a line and avoids repeating the same glyph across the space (T327, F325). It is firm but small: .10 / .21 bits (F466), or 2–4% of a first glyph's freedom once the rest of the word is known (F396).
3. **The first glyph may be chosen first, then the rest of the word (exploratory).** The ending predicts the first glyph whatever follows it. It predicts the rest given the first glyph too, but with a smaller z (3.0 / 5.1 against 6.0 / 11.8). Of three models tried, the left-to-right one fits that pattern best, though each failed its rule (T333–T335). The contrast is one of z, not of size: in bits both directions are about equal (.016 vs .014; T414, F467, exploratory). It is chosen anew for every token: the commonest word remainders (`aiin`, `ol`, `edy`, the part after the first glyph) bend their first glyph to the previous ending as much as rare ones, so they are not fixed code words written from memory (T384b, F396).
4. **The junction stops wherever the pen jumps:** at the line break, and also where a plant stem splits a line (T328). It does not run on hidden under the opening glyph either (T332). At a line start, the first glyph is steered by the opening glyph of the line above instead. The same opening glyph is avoided; the rest of the opening word is not (T330). Ordinary words do the opposite: they repeat the first glyph of the word straight above a little more than chance (O/E 1.10, T355, T357). The stop is not the positional forms hiding a junction: pairs where neither side is one (no `m` before, no `y`/`s`/`d`/`t` after) show none either (z −1.2 vs 17–21 in-line; T380). Every line ends on a whole word: a line's last word and the next line's first never join into an ordinary word (z −0.1 ZL, −0.4 IT2a; a 1% splitting habit would show, T404, F428), and there is no sign that words are broken around plant stems, though that test was undecided (T410, F434). Word choice still runs on across the break: words a few apart are as alike across it as within a line (T407, F431). A curved line is no jump: in hand 4's text written around circles the junction keeps 86% of its strength in IT2a (.62–1.20) and 95% in ZL, whose control failed (T384c, F397), so it seems to follow the moving pen, not a straight line. After a plant stem the next word opens like a line start (R .67 / .64 of the line-start shift, ZL / IT2a), but `q`, `t` and `k` nearly vanish there and `o` rises. In B the word before a stem does not end as at a line end (Delta +.43 / +.37, ZL / IT2a), yet it starts like a line's last word (.57 / .67 of the line-final shift, ZL / IT2a) and may be sized to the room before the drawing (ZL F .23; IT2a just under the bar). So the scribe may see the stem coming, with only the end glyph ignoring it (T434c, T434e by rule; T439c2 exploratory; T439d undecided; F496, F498, F514, F518).
5. **Line openings show no sign of a key to their line.** The opening glyph doesn't change the glyphs of the rest of its line (T326, F324; IT2a, F462). A key that changes only which words are used would be missed, and in A lines that open alike are more alike further on (T297, F299, exploratory). The column of openings looks too poor in information for an acrostic (a premise check that was never logged).
6. **A faint vertical echo.** A word's first glyph repeats that of the word straight above it a little more than chance (O/E 1.10, z 7.1), mostly in B. Bible text poured into the same lines and the T331 generator don't do this in ZL; in IT2a poured German comes close enough to leave it undecided (F354). Timm's copying generator does it more (F455). Glancing up while writing, or copying from an exemplar with the same line breaks, would (T358). The echo survives a multiple-testing correction, but its peak size is not pinned: [.028, .088] over quires (T414, F464). Copying from a draft is unlikely: copied runs of words add nothing beyond single-word echoes (at most 1–2% of the echo), and two-word dittography is nearly absent (T386, F414).
7. **Each word acts like one unit, not like spelled letter pairs (firm in A only).** Split blindly into a beginning and an ending, a Voynich word links to its neighbours the way natural Latin, Italian and German words do (ending-to-next-start .18 of the within-word link, natural .08–.24); letter-pair codes give .25–.92. The links run from ending to next start (the junction), not ending to ending: no agreement shows beyond each page's mix of endings (A undecided by the rule, F377; T362, T367, T369). This stands on IT2a; in A it survives dropping quires, in B (9 quires) the interval reaches below the natural floor (T414, F462, F465). Inside the word, Sukhotin's vowel-like glyphs (`a e n o y`) sit where natural languages put vowels: in A alternation, first/interior/last shares, runs and templates all fall in the range of ten languages. B's runs (.14, languages at most .12) and first share (.30, at most .29) sit just above it. Both are far from the one verbose glyph-group cipher tried (T391, F402; generators not yet in that panel).

8. **`m` is a line-end form, most likely of `r`.** Given the rest of the word, line-final words end in `m` 14 points more than mid-line words (z 36; IT2a 15 points, z 34), while `r` falls 12 points, `l` 5 and `o` 2. `n` hardly moves (+1), which fits `m` as `-iin` (Bowern & Lindemann 2021) poorly. The swap test cannot pick the partner: swapping `m` back gives ordinary mid-line words for `r` 77%, `l` 76%, `iin` 71%. Before a plant stem `r` is avoided too (−7), but replaced by `d`/`y`/`n`; `m` rises there by only a tenth of the line-end size (+.015; passes a multiple-testing correction, T414, F467), so the form belongs to the line end, not to every pen jump. Paragraph ends use the same `m` (z 14–16). There is no clear sign that it saves space. Against it: versos, whose line ends meet the fold, raise it by at most 4 points (exploratory; T384a, F395), and lines ending in `m` are not fuller than their neighbors (T194). For it: in B, lines of ten or more words end in `m` three times as often as short lines (T089, F086). E. M. Smith proposed `m` as `r`'s line-final form in 2016; the fall of `r` fits it in two transcriptions, but no test here confirms it (T375, T377; corrections F388, F391).

9. **The marks behave like letters, not ornaments.** Given the rest of the word, the `sh` plume (the stroke that turns `ch` into `sh`) ties to the next word (z 7.4 / 7.3, ZL / IT2a; after `sh` the next word starts with `q` 11 points more than after `ch`; a word-pair link, not a line register, T619, F689) and to nearby plumes (+10%). The `k`/`t` loop ties to nearby loops (+10%). Real Latin and German letter contrasts tie the same way. The plume is not a space-saving stroke (long lines .94; last word .70, exploratory); whether marks abbreviate could not be scored (F401). No hand habit shows, but that test failed its control (F400). Inside hand 2 the loop changes along the folios; the change cannot be tied to a section boundary (T620, F690). It rises on a paragraph's first line (+17%) and a line's first words, which looks like layout (descriptive, its control failed; T383, F398–F401).

Line starts favor some first glyphs and avoid others. `y` does so on later lines of a paragraph only; `t` is strongest on first lines (A 60%, B 56% of t-words open them, later lines 31% and 34%; F708). A third of y-words and of t-words open a line (A 32.8%, 38.6% against 14.6% by chance; B 36.5%), while ch avoids line starts (A 3.7%, z -16) and y-words on a paragraph's first line rarely open it (3-5%, chance 10-11%), which looks like a page-top effect: first lines under a short line open with y about as often as chance (exploratory, T638). The excess is not a few formula words: the ten commonest y-words hold a third of it (T611). The y, t and ch shares hold in IT2a and in the independent GC2a, against an exact within-line expectation (T632, T637). The opening above ties to the one below through a few directed pairs (o>q, q>ch, d>q), and the directed pairs hold in IT2a (T635, F710). Inside paragraphs a gallows-initial line is rarely followed by another in A (O/E .45 ZL, .50 IT2a) but not in B; with each line's place in its paragraph held fixed A's shortage stands (.56, .60) and B's is gone everywhere (1.01-1.07), as are its pairs under p, while q above ch stays at 2.2-2.9 times chance (T586 as corrected by T635 and T636). Its order matters inside a paragraph: among the paragraph's own lines q stands directly above ch 63 times against 37 by shuffling, the reverse 23 against 25 (T643); it holds only between neighbors (40 against -1 and 3 at two and three lines), so it is not q-lines just coming earlier (T644). It returns in GC2a, 62 against 25 (T651). Tested over all 89 directed pairs in three readings, the tie sits in seven, which chain down a paragraph: y above o or d, o, d or s above q, q above ch or sh (T658); they do not form longer runs once each paragraph's pairs are fixed (T661). Hands 1, 2 and 3 all show them (T668). Many different words carry them, so they tie glyphs, not recurring words (T679). Ordinary prose scribes show nothing like these line-start preferences: none of 21 medieval manuscripts has a letter at 2.4 times and another at .4 times expectation, the largest excess being 1.67 (T652). The three readings agree on line openings at least as often as on later words (T653, T654). The pair itself was reported first by tavie (2024) and dashstofsk (2025); see Prior work. He keeps no alternation beyond the line above (T630). The best scribe pair has none of these (T606, F687); T331 has the opening tie only because it was built in (F327).

10. **Every word closes with a closing unit.** About 94% of words end in `y`, `n`, `r`, `l`, `m`, `s` or `g` (T409; 92–96% for A and B in ZL and IT2a, words of two glyphs or more, T655). The glyphs `a` and `i` live only inside the closing cluster (`a` or `o`, then `i`s, then `n`, `r`, `l`, `m` or `s`): about 98% (A) and 99% (B) of what follows `i` is `i`, `n`, `r`, `m` or `l` in ZL, so `n` is not the final shape of a free letter `i` (T655, descriptive). Uncertain spaces follow a word ending in `o` 5x as often as one ending in a closer (35% vs 6.5% in ZL; T655, descriptive), so many of the few words without a closer may not be word ends. No natural alphabet, human gibberish or dyslexic errors lock glyphs to word ends this hard (end lock .78 A, .81 B; best of 79 languages .58, Greek and Hebrew with final letters .52, best gibberish .54); among alphabetic texts only those built from the Voynich's own word tables come near (Naibbe .74, Timm .71); Korean syllable blocks lock harder (.83) with a fifth of the units (T441a, F525) (T402, F426; the cluster counts are descriptive). Each glyph keeps its own place: `n` ends 99% of the words it is in and `y` 81–91%, while `a` and `e` sit mid-word 84–99%; in Italian every vowel ends 9–49% of its words. Of `y`-first words, 33 / 37% open a line (36 / 38% without the lone `y`), against 14 / 11% of all words (T583, F679). No dyslexic writing: swapped neighbors are .008 of one-edit variants, below plain Bible text (T403, F427). Labels close too: 92% of label words end in a closer, as matched running text does, so the closing unit belongs to the word, not to the next word or a sentence (T409, F433).

11. **Lines were not filled from a finished running text.** They were made to fit as he wrote, or copied line for line from a draft that was. Where a line breaks does not depend on the next word (G −.12 / −.07, ZL / IT2a; a finished stream poured greedily gives +.36 to +.64), yet the line's last word is sized to the room left (F .22 / .18, ZL / IT2a; poured streams at most .12). A narrow line beside a drawing holds fewer words, not shorter ones. Words are split across at most about 0.2% of breaks. A paragraph almost never ends on a lone word (0 of 398 ZL, 2 of 513 IT2a; finished streams 7–10%), with no squeezed words and, in B, no carried-down ones to show for it. A page holds whole paragraphs. Timm's generator also composes line by line and shares the break, fit and lone-word traits, so these separate the Voynich from copying, not from a generator (T434a, b, g, i, k, l; F494, F495, F500, F501, F503, F504).

**Which items are the Voynich's own** (T389 calibration panel: 14 texts poured into the Voynich's lines, 5 in their own lines; Voynich-specific = Voynich positive, at most 20% of the panel positive, shuffled Voynich negative):

| Item | Panel texts positive | Verdict |
|---|---|---|
| 1 Three parts | 0/14 | Voynich-specific |
| 2 Junction | 0/14 (the Sworn Book's 1/14 came from web-page and editorial text; cleaned, it fails, T481) | specific only by its same-glyph avoidance; the junction alone is in every text |
| 3 First glyph first | 0/14 | Voynich-specific as a z contrast; in bits both directions are equal (F467) |
| 4 Stops at pen jumps | 1/19 (hymns) | Voynich-specific |
| 5 Openings carry no message | 13/18 | generic (it claims an absence) |
| 6 Vertical echo | 1/19 (Timm, own lines) | specific against language, not against a copying generator |
| 7 Word is one unit | 8/14 | generic: groups the Voynich with natural words (8 of 9), not with ciphers or generators (0 of 5) |
| 8 Line-end form | 1/19 (Timm, own lines) | specific against language, not against a copying generator |
| 10 End lock | 0/19 | Voynich-specific |

Item 9 was not on the panel. Items 4, 6 and 8 cannot be positive in poured text, so only the 5 texts in their own lines count there: 1 of 5 each, at the 20% limit (F454). ZL only; no planted controls per panel text (T389, F454–F455).

**Prior work** (from the T388 audit; *not read* means known only through a citing paper). Item 1's split into a start, a core and an end goes back to Tiltman 1951 (reprised 1967) and Stolfi 2000, who also showed the layers are not chosen freely; Rozanova & Temerev (August 2026) and lobsterflo (December 2026) measured that the edge glyph carries the link (T664). Item 2, the junction: Currier 1976, Smith & Ponzi (2018 preprint, *Cryptologia* 2019), including the same-glyph deficit, then Rozanova & Temerev 2026 (.197 bits, y→q) and Zhang & Sheng (October 2026, .204). In bits at equal pair counts it is 4x Pliny's in A and 9x in B (F411, exploratory). Item 4, the line-break reset: Rozanova & Temerev 2026; Currier's "the line is a functional entity". Item 4 at drawings: Steckley & Steckley 2024 measured words before and after drawings; lobsterflo (December 2026) tested all pairs across drawing gaps without deciding, and Bouchard (study 92) found no words cut there. Item 6: Timm 2014 and 2016 and lobsterflo measured whole words repeated from the line above. Item 10's closing cluster is Tiltman's and Stolfi's, and its rarity among scripts was noted by Reddy & Knight 2011 and Bowern & Lindemann 2021. Item 11: Currier and Timm 2014 held that lines were fitted while writing. Naibbe, Timm's generator, grilles and syllable codes were measured against the text by Rozanova & Temerev, Zhang & Sheng and lobsterflo before our runs. Item 8, line-final `m`: Timm 2014, Smith 2016. The margin-glyph rule (T330) and its favored pairs were reported before us by tavie (voynich.ninja 4343, 2024) and dashstofsk (voynich.ninja 4939, 2025, `q`–`ch` 3.75 times shuffled lines), and tested by shuffles inside paragraphs in lets_crack_voynich (October 2026) and lobsterflo (December 2026, `q` above `c` 35 against 15.0, the reverse 16 against 15.0). Smith (2016) measured line-final `m` gaining mostly at the cost of `r`. Kummervold (2026) has one glyph pair at drawing gaps. Not found with T647's and T664's searches: a decided all-pairs test at stem gaps (T328), any gallows avoided below any gallows (T586), the junction around circles, the first-glyph echo with controls, the inner choices each neighbor sets, the plume's ties, labels' closers, and the break and fit tests against poured text. Ours adds the exact within-paragraph test of `q` above `ch` in three readings (T643, T644, T651) and `m` against `r` with the rest of the word held fixed (T375). The marks' ties to the next word (T383) were not searched (T647).

## Measurements

| Rule | A | B | Latin in the same layout |
|---|---:|---:|---:|
| Last glyph → next first glyph (junction, z) | 33.3 | 102.2 | 12.9 / 26.0 |
| Same glyph on both sides of a space (O/E) | .73 | .80 | — |
| Junction across a line break (z) | −1.3 | 0.8 | — |
| Same junction, in-line pairs at the line-break sample size (z) | 10–17 | 28–36 | — |
| Junction across a drawing gap inside a line (z, A+B; same-page in-line pairs 9.1, line breaks 2.0) | 1.31 (IT2a 1.18) | | — |
| Same glyph across a drawing gap (O/E, A+B; in-line .54) | .98 | | — |
| Line opening ↔ opening of the line above (z) | 15.3 | 11.6 | ~0 |
| Same opening glyph as the line above (O/E) | .48 | .77 | — |
| Same word twice in a row (O/E) | .94 | .89 | .00 / .07 |
| Neighbors' endings agree, given the next first glyph (z, exploratory) | 1.9 | 2.8 | 18.2 / 29.1 |
| Stripping the first glyph raises word-to-word links (×) | 2.16 | 1.85 | 0.89 |
| Word cores (first and last glyph removed): types (T655) | 1,391 | 2,220 | — |

Which part of the word the ending reaches (conditional z, T333–T335):

| Text | Ending → first glyph, given the rest | Ending → rest, given the first glyph | Ending → core, given the first glyph |
|---|---:|---:|---:|
| Voynich | 6.04 / 11.79 | 3.03 / 5.12 | 2.61 / 5.70 |
| Left-to-right model (T335) | 5.93 / 12.36 | 1.65 / 3.65 | 2.12 / 3.37 |
| Content-first model (T334) | — | — | 9.9 / 28.4 |
| Latin | 3.3 / 2.9 | 22.8 / 39.8 | — |

The opening glyph as a key to its line (T326, combined z): Voynich words 3–5 1.02, words 6–8 0.06; a planted key 39.3; a planted k/t swap alone 10.5.

Page-level facts that any model must also meet:
- first lines are a display register (longer words, their own vocabulary; T159, T163, T204);
- the space before a line's last word is squeezed at the margin: on held-out lines it is marked uncertain 2.6x as often as matched mid-line spaces (ZL only, since IT2a marks no uncertain spaces; T422b, F478);
- a page's first line is a stronger display line than later paragraph heads: 1.4–1.5x their share of `p`/`f` gallows (A .064 vs .044, B .058–.061 vs .041–.042; body lines .003), in the words after the big initial (exploratory); in B later heads stay level down the page, a step rather than a fade; A could not be scored (T413d, F440; T413f exploratory, F442);
- paragraph last lines are short;
- B shortens line-final words by 7%, A does not (T169);
- vocabulary drifts through the herbal A pages (T183);
- about 42% of the transcribers' uncertain spaces behave as joins (T171).

## How a scribe would arrive at it

Start from the nearest practice of the time and add one craftier step at each stage.

1. **A verbose cipher on the desk.** Italian chanceries around 1400–1450 used homophones: several spellings per letter, often with nulls (Mantua 1401). A verbose variant writes one plaintext letter or pair as a short word-like group, picked from a table (the Naibbe cipher, a modern design; no period example is logged). This would explain the low-entropy, word-like groups. Period ciphers of the ordinary kind raise entropy instead (T229).
2. **The pen leads.** A homophone has to be chosen somehow. Instead of rotating tables, the scribe lets the last stroke just written suggest how the next word begins. That gives the junction, and it explains why it stops at the line break, where the pen lifts and travels back. It also stops where the pen has to jump a plant stem in the middle of a line (T328). A rule applied to the words' order in the text would carry on across the stem; a habit of the moving pen would not. This assumes he wrote across the stem and not in two columns, which could not be tested (T343).
3. **Then the key.** With the first glyph decided, the scribe looks in that glyph's column of the key for a spelling of the next letter. The table above fits this order but does not prove it (F467). A key laid out by first glyph is also easier to use at speed.
4. **The eye guards the margin, by glyph only.** At a new line, the scribe glances at the line above and avoids starting with the same glyph. It is not the copyist's guard against eye-skip on whole words: given the same first glyph, the two openings are as alike as chance (T330). The scribe follows a rule about the first glyph, not about how the line looks. Whether he looks up or remembers it is open (T322).
5. **The key wears in.** Spellings shift through the book, and recent spellings get reused as near-variants. First lines get longer, display spellings.

Each step is a habit, not a secret. A scribe following steps 2, 4 and 5 without any plaintext would also produce most of this structure. Without a plaintext, model 3 loses only word-to-word information and drift (T213). What would separate the two is a fixed key that turns the text into language, or an outside crib.

```mermaid
sequenceDiagram
    box rgb(66, 133, 244) Desk
    participant P as Plaintext
    participant K as Key (columns by first glyph)
    end
    box rgb(52, 168, 83) Scribe
    participant S as Scribe
    end
    box rgb(234, 67, 53) Page
    participant W as Page
    end
    S->>P: read next letter or pair
    alt start of a line
        S->>W: look at the opening glyph above
        S->>S: pick a different opening glyph
    else inside a line
        S->>W: look at the last glyph just written
        S->>S: pick a first glyph that joins it
    end
    S->>K: open that first glyph's column
    K-->>S: spellings of the letter in that column
    S->>S: prefer a near-variant of a recent word
    S->>W: write the word
    Note over S,W: at the line end the pen travels back, so the junction resets
```

## Best models so far

### Current: a scribe enciphering Latin with revised tables (T509-T617)

The scribe enciphers Latin with Naibbe-style tables: each letter or letter pair becomes a whole word, or a prefix half and a suffix half, drawn from a concentrated deck. At each quire he revises his tables, but never a spelling's first or last glyph (T530). Four times in ten he picks the table whose spelling is nearest one of his last five words (T533). A reader who holds the tables recovers the plaintext at 99% or more; our solver without them reads 7-13% (T587, F666). The scorecard is T448's 12 traits; lower is better.

Three limits. The chart that sends each ending to a table was picked on Voynich A, so A is not fully held out (T566, F639). On 27 trait rows it was never fitted to, the best pair of scribes meets 2 (T606, F687). No scribe of this kind makes the two leaves of a sheet as alike as the Voynich's (T617, F702).

| Model | B misses | A misses | Seeds | Note |
|---|---:|---:|---|---|
| T535: card habit, edge-keeping revisions, words run together at .08 | 1 | 2 | 610-614 | registered, settings fixed in advance but chosen earlier on the same targets; fewest misses, tied by T585. T595's two scribes miss 2 and 2 but bring B's word types into range too (F668) |
| T543: T533's scribe on the Italian Bible | 1 | 3 | 650-654 | registered |
| T543: T533's scribe on Pliny's plant books | 2 | 3 | 650-654 | registered |
| T544: no run-together words, pen lifted between half-word units | 4 | 4 | 660-664 | matches split share and singletons in both sections without running words together (T524 matched both with run-together words, missing 5 in B and 6 in A) |
| T546: T544 with the pen lifted by the unit's last glyph | 4 | 5 | 680-684 | split share, singletons and word types all in range; R, word-pair MI and word-length spread miss in both, near-repeats in B, edge and halves in A |

T535 uses the concentrated deck (s 2) in both sections. T533 and T543 used it only in B, with the unconcentrated deck (s 0) in A, which probably explains A's extra word types there: on s 2, A's types come into range on every seed, though the run-together rate changed too (F617, F628). The gaps left: one-off words that split into two common words (B 24-28% vs 41.2%; pen lifts or four tables reach it at full length, but at 4,000 words the scribes have 7% against 24 / 19%, T592, F664), A's near-repeats, too many word types, and h2.

![Seeds that miss each trait, by model](https://gist.githubusercontent.com/nmoinvaz/9ccdd235d7f1346b9d2646f282fe98e2/raw/voynich_t535_trait_misses.svg)

Revisions that keep each spelling's edges give drift without losing the junction coupling; unrestricted ones lose 15-21% of it (T530, T522):

![Junction coupling and drift by revision rule](https://gist.githubusercontent.com/nmoinvaz/9ccdd235d7f1346b9d2646f282fe98e2/raw/voynich_t530_edge_revisions.svg)

The fit held on two other plaintexts, with no margin, so it likely belongs to the scribe's habits and not to the Latin Bible (T543, F614):

![Traits missed on three plaintexts](https://gist.githubusercontent.com/nmoinvaz/9ccdd235d7f1346b9d2646f282fe98e2/raw/voynich_t543_plaintexts.svg)

Lifting the pen between half-word units brings split share and singletons into range, at the cost of word types and coupling (T544):

![Split share and singletons by pen-lift setting](https://gist.githubusercontent.com/nmoinvaz/9ccdd235d7f1346b9d2646f282fe98e2/raw/voynich_t544_pen_lifts.svg)

### Earlier: German Bible through Naibbe tables (18-trait scorecard)

All four encode German Bible text and borrow their spellings from the Voynich itself. Lower misses are better; the scorecard has 18 traits and the oddity profile 9.

| Model | Scorecard misses | Oddity misses | Decodes |
|---|---:|---:|---|
| T250: German through Naibbe tables, scribe's window | 3.4 / 0.0 | 2.8 / 4.2 | not measured |
| T331: T250 plus the margin rule | 3.4 / 1.2 | 1.4 / 3.8 | not measured |
| T335: left to right, key columns by first glyph | 5.8 / 5.6 | 1.4 / 3.0 | 100% |
| T336: T335 with each letter's spellings as near-variants spread through the book | 6.0 / 5.0 | 2.2 / 3.2 | 100% |

T335 is the first to match the join pattern in both sections (exploratory; the pattern does not prove an order, F467). It misses vocabulary traits: drift, near-repeats, word-pair information. T336 made each letter's spellings near-variants of each other; the misses stayed, so near-repeats must come from somewhere else. They are not copies with an end changed either (T342).

## Ruled out

| Idea | Result | Task |
|---|---|---|
| Ordinary 15th-century ciphers (substitution, Mantua homophones, nulls, nomenclators, Tranchedino 1450, abbreviation) | all raise entropy: conditional entropy 3.3–4.3 vs Voynich 2.1–2.3 | T229 |
| Long and short vowels written by doubling the sign (e/ee, i/ii as short/long, as in Roman paastores or pre-Hus Czech) | where long vowels are written double, the word fixes the count (R .56–.82 in Finnish, Estonian, Czech, Slovak, Hungarian); the Voynich runs are mostly free (R .09–.18). Even a scribe who marks length only sometimes keeps doubles rarer than the Voynich's; matching it needs random counts in half the words. Triple runs are 2–3.5% vs ≤ .06% | T438, F493 |
| Words written to a fixed spoken length, some signs said long and some short | the best long/short split makes Voynich beat counts no more even than German's (R .87 vs .87; a strong planted budget .74, a mild one missed at .94). The words are more even than European words (CV .35–.37 vs .45–.60) but no more than Hebrew and Arabic, which leave most vowels unwritten (.32 / .36), or the generators | T443, F519 |
| A new script designed for a spoken language (as Old Permic 1372, Hangul 1443, Cherokee 1821) | no designed script reaches the Voynich's word-end lock (.77) with a word-sized vocabulary; Korean syllable blocks reach .83 but with a fifth of the distinct units | T441a, F525 |
| Invented roots inside a natural grammar (Lingua Ignota, Enochian) | coined roots keep word ends at natural levels (lock .32–.42 vs .77); the Voynich's oddest traits are in its endings | T441c, T441c2, T441e, F528 |
| Left-margin acrostic | not tested: a premise check with no null (T655) put the margin column at ~3 bits a line (A 3.04, B 3.11) over 9–10 symbols where Pliny's Latin letters need 3.97. T319 found no second-order link but had little power | T316–T319, F322 |
| Opening glyph as a key to its line | no effect (above) | T326 |
| Content-first key (spelling chosen, then first glyph) | leaks the ending into the core (28.4 vs 5.7 in B) | T334 |
| Near-variant spellings within a letter's key column as the source of near-repeats | near-repeats and word-pair information still missed in every seed | T336 |
| Near-repeats as a copied word with an end glyph changed | they differ at an end no more often than any one-edit pair in the vocabulary (+0.0 points) | T342 |
| Junction as a rule on the text's word order | it vanishes across a drawing gap inside a line, in both transcriptions; this assumes he wrote across the gap and not in two columns (T343 failed its control) | T328, T343 |
| Avoiding the glyph above as a general habit, or at a block start after a stem | ordinary words lean the other way (O/E 1.10); openings after a stem gap don't avoid it either (O/E .88, z −1.6) once the null is fixed | T348, T357 |
| Margin avoidance as an eye-skip guard on whole words | given the same first glyph, openings are as alike as chance (edit distance O/E .94) | T330 |
| Stacked tables, each the same strip of glyph groups started at a new index, one table per letter (Trithemius/Alberti style) | few tables give too few word types; many tables flatten the common words. No setting gives both (Voynich B: 4,757 types, top 10 words 14.7%) | T345; per-word stepping: T007, T308 |
| Null words or glued-on null glyphs inserted after writing | none found; plants from a list of 4 null words are found at 1% of B and 3% of A tokens, but a list of 40 is mostly missed. The glued-on glyph screen failed its control (F333). In B the screen passes with a verbose-cipher Latin control (chosen after plain Latin raised false flags); A lacks power | T337, T340 |
| Numbers with a remainder and roll-over count (mod 6/7, Latin/Greek letter values) | no better than a surrogate | mod tests |
| Word-repeat patterns of 108 languages under simple schemes | 538 of 540 language × scheme pairs excluded, but only without a spelling habit: reusing the last homophone lets letter and 2-letter schemes pass (F544, exploratory) | repeat screen |
| Each word one plaintext letter, as whole word, word minus first glyph, or word core, in 14 languages | for the 37 pairs whose own control the solver reads at 88–98%, the Voynich reaches at most 0.25 of the control's gain (needs 0.5); shifted tables, Hebrew, Arabic untestable (controls fail) | T347, T349 |
| Each common glyph group (130 or 230 groups by pair merges) one letter, in 16 languages | the solver reads such controls at 95–100%, but the Voynich reaches at most 0.20 of a control's gain; the one flag (Arabic, share 1.11) came from Arabic's small control gain, and independent starts agree on 31% of its letters | T350, T351, T359, T360 |
| Chant melody (glyphs as pitches) | fails the two-way-step test | T004, T009 |
| A square table: each word a row part plus a column part, two letters | over running text the coupling is wrong (end-to-next-start at a fifth of within-word, R .18–.19, vs .68–.92). Solved directly, the solver reads such controls in 12 of 16 languages at 93–99%, but no Voynich reading leads the next language by 0.2 (Spanish .75, Arabic .72) and every decode fits its language far worse than the controls (a comparison chosen after seeing the scores; −2.69 to −3.83 per letter vs −1.86 to −2.50). A split search adds Greek (control 91%; Voynich fits .63–.87 worse) and Latin (fresh tables read 94–96%; Voynich fits .70–.97 worse), Polish and Turkish (fits .99–1.65 worse): 16 languages in all | T362, T366, T370, T372 |
| One invocation (Ihesus, a cross and name) at the head of every page in a fixed code | the commonest page-first word heads 3–4% of pages, no more than line-first words elsewhere | T363 screen |
| Fixed formulas at paragraph edges (Recipe/Item/Accipe at the start, Amen at the end) in a fixed code | no word opens more than 5% of a section's paragraphs (285 star paragraphs: 2%); only A herbal endings reach 12%, and that is daiin, the commonest word | T365 |
| Religious invocations and closings as cribs where a scribe writes them (book and section openings and ends, Latin, Italian, German) under a square table | no placement stands out (best z 3.28, bar 3.5); 72% cannot be placed at all, as at random paragraphs | T363 |
| The plant's name at the head of each herbal page (a word-level crib position) | the page's first word recurs on its page in 4.6% of pages, as later paragraphs' first words do (5.2%, z −0.2); Pliny and Dioscorides poured into the same layout: 23–25% (z 4.1, 3.5) | T373 |
| Glyph groups as letters once the positional forms are cleaned | `m` written back as `r`, and `k`/`t` merged: best share of a control's gain .16–.21 in 15 languages (uncleaned .17–.20; decode bar .5) | T381 (F393) |
| `p` and `f` as display forms of one glyph in first lines | swapped back, first-line words become body words as often with `t` as with `k` (p: 54% vs 53%, written 32%); the same lift shows in body lines (49% → 71%), so the swap test cannot say whether they are display forms at all. **Open, not ruled out** | T376, F390 |
| Grammatical agreement between neighbouring word endings | the ending-to-ending link is mostly each page's own mix of endings; with partners shuffled within page it falls below natural text, near the generator (B by the rule, A undecided) | T368, T369 |
| A pharmacist's lists in the recipes (a separator word every 2–3 words; `i`-runs as counts after short words) | no type recurs at list rhythm (best `chey` z +2.0 / +1.7, ZL / IT2a; a 10% planted list gives +13.7; post hoc, the first control failed); whether `i`-runs are freer of their stems in recipes is undecided | T385, F403 |
| Jar labels named again in the recipes | labels recur in herbal B more than in recipes (−12 / −14 points, ZL / IT2a), and so do zodiac, cosmological and bath labels. **Control-failed, so open**; the lean is only partly spelling style (T623, undecided) | T385, F404, F696 |
| A fast scribe's reduced table: vowels one glyph each, consonants merged | at the Voynich's 15 consonant-like glyphs the lowest language's glyph entropy is 2.98 bits vs the Voynich's 2.09–2.32; even 4 consonant glyphs leave 2.59–2.84. The low entropy comes from fixed glyph order, not a small alphabet | T394, F412 |
| Galen's degrees (hot/cold in the first to fourth degree) as a closed word set at the herbal page heads, with homophones and changed end glyphs | core z 2.4 / 2.2 (ZL / IT2a), no head excess (D −.14, needed +1.31); the plain formula was already refuted by archive S129 | T386, F415 |
| A and B as one language under two glyph keys | best re-keying recovers .01–.02 of a same-language overlap (Latin vs Italian .18); one-to-one keys only. Exploratory: A and B differ in word cores, not end glyphs | T386, F416 |
| A seven-word planet-day cycle through the bath, star and astronomical text | z −1.3 / −.9 (ZL / IT2a; cycles of 16+ repeats within 4 lines; shorter or wider cycles not excluded) | T386, F417 |
| Words read off a table whose columns are chosen one by one (a Llull-style volvelle's rings, a number's digits, a table's coordinates) | the five slot layers are tied beyond free combination (D .07–.11 vs 0) and use only 56–69% of the word types free choice would give | T395, F418 |
| A natural alphabet, invented gibberish or a dyslexic writer as the source of the word-end lock | end lock .78/.81 vs best language .58, best of 34 gibberish samples .54, Latin with dyslexic errors .33 | T402, F426 |
| A dyslexic scribe | swapped neighbors .008 of one-edit variants, below plain Bibles (.012–.014) and a tenth of Bibles with dyslexic errors (.08) | T403, F427 |
| Words split across line breaks | joins z −0.1 / −0.4 (ZL / IT2a) vs 71 for Latin with 10% split | T404, F428 |
| The line as a unit of vocabulary (one entry per line) | same-line vs across-break similarity D +.02, CI includes 0 | T407, F431 |
| A closing register in paragraph-last lines | undecided: size-matched, at most slight (ZL / IT2a: B p .002 / .03, A .04 / .49); first lines differ strongly | T405, T408, F429, F432 |
| Glyphs as the sounds of a known language (shape reading, or vowels and consonants by frequency) | best D 1.09–1.14 (Russian, Croatian) vs .91 for a real cipher decoded the same way | T411, F435 |
| A Naibbe-style verbose cipher: each word one or two units (a letter, or a prefix and a suffix), each unit one letter from one of several tables | a blind segmenter splits Naibbe as its cipher did (93%) and the solver reads it (.79), but on the Voynich no language of 10 solvable reaches half its control's gain (best Dutch A .31, unreadable). Timm's generated text scores higher (.37), and neither is a false alarm. A sharper order-5 model with 32 restarts agrees: 8 controls at 100%, Voynich best .06, Timm .05. With two starts per solve, 10 controls at 100%, Voynich best .05, Timm .09; with 16M-move restarts Portuguese, Polish and Croatian read too, and the Voynich reads as none of them (best Polish B .26, degenerate). 13 of 16 languages excluded for ciphers whose words split cleanly into one or two units. Our own best cipher does not, and the same solver reads only 7-13% of it blind (T587, T597), so this does not test the current model. Czech, Hebrew and Arabic still unreadable | T423, T425, T429, T444, T446, F482, F483, F490, F531, F532, F536, F537 |
| *Caveat on the solver rows:* T351's chunk solver cannot read a real verbose cipher (Naibbe's Latin: share at most .23 at 100–1,600 merges vs bar .5), so its negatives do not exclude the Naibbe family. Handed Naibbe's true units, the solver reads it (.886), so the failure was in finding units. A blind word-halves segmenter finds them (.792), so Naibbe itself is tested directly in the row above; looser ciphers of the family are not (F666). Hebrew can't be tested: its control stays at 4–16% even with final forms folded (T433) | T415, T417, T420, T423, T433, F436, F456, F468, F482, F489 |
| Each page written in one sitting with a steady change down the page | no common top-to-bottom drift (sign-flip p .06–.72; planted drift p .002) | T413c, F439 |
| Ink-dip rhythm in doubtful readings (faint ink before each re-dip) | ZL's 695 doubt marks show no period (p .81; planted cycles p .002); IT2a too sparse | T413e, F441 |
| Line-initial `y` as the line-start form of `o` or `qo` | swapped back, `o` wins 0% and `qo` 0–2% of reps; plants found 100% (exploratory, control fixed after T412a failed). A second test for any glyph failed its control (T631), so this stays open | T412a, F443, F707 |
| `g` as a line-end form of `m` | another closer fits `g`'s words better in both transcriptions; `m` follows `a`/`o`, `g` follows `e l a o d`. Exploratory: some ZL `g` are IT2a's `m` with a tail; the rest is a line-end sign of its own | T421a, F470 |
| Rare glyphs `g`, lone `c`, lone `h` as pen slips of a common glyph | they fit their nearest glyph's places far worse than slips would (exploratory: the registered test failed its control, bars set after) | T421d2, F473 |
| Castled words (vowels to the middle, consonants to the ends) | castling breaks vowel alternation: at most 7–11% of tokens could be castled (A .11, B .07–.08), about 0.5% if by whim; castling sorts by class, not glyph by glyph, so it can't make the rigid glyph order or the end lock | T424, F474–F476 |
| A cipher of fixed chess-like moves inside the word (e.g. a rook letter slides to the far end) | fixed moves sort each word, leaving no anagram pairs, but a fifth of the Voynich's types have one (.19–.21 vs European Bibles .03–.07); moves can't lower glyph entropy (exploratory) | T426, F477 |
| Words written backwards: plaintext words reversed before enciphering, or enciphered words written mirror-wise | solver share .18 (groups reversed) and .08 (glyphs mirrored) vs forward .20 and a decode bar of .5; no language read backwards matches the vowel lean either (exploratory) | T398–T400, F421, F424, F425 |
| Decoding by word substitution | our solver recovers 33% of the 400 commonest types in Bible-coded and 16–20% in Pliny-coded test text (undecided by the rule), so this solver cannot decode a Voynich-length text without a crib | T221–T223 |

## Open

| Question | Task | State |
|---|---|---|
| Do B pages share an e-stroke and i-minim habit (one writing session)? r +.22 / +.20, z 3.07 / 2.96 (ZL / IT2a) at the bar of 3; across page halves +.19 / +.17 (exploratory: IT2a's control power .78, bar .80) | T419c, T421c | undecided |
| Do labels name words of their own page's text? Latin control failed; exploratory: no more than random section words (lift 1.09 / 1.08, ZL / IT2a) | T413a | control-failed |
| Do B page heads carry more `p`/`f` on rectos (.064–.066) than versos (.052–.055)? Seen after the fact; A can't decide (recto .062 vs verso .063, CI too wide); the lead does not reach later paragraph heads, so if real it marks a leaf's start | T413f, T418a, T418f | undecidable: no untouched page heads left (T422c) |
| Is the page-head excess an entry-heading habit? No difference between sections shown, but the test finds a real one only half the time; recipe pages show almost no excess | T418b | undecided |
| Do last glyphs echo the word straight above? B exploratory: O/E 1.05, only at the word straight above, separate from the first-glyph echo and not near-copies; the manuscript lacks the power to score it (z 3 reached ~60% at that size) | T418e, T422a | lead, underpowered |
| Each word two letters (or short words one letter, long words two)? The solver cannot read even known text coded either way (pairs 7–12%; mixed lengths 6–17% in 16 languages, T361); a 4-letter model ranks the true key higher, but 640 brute-force starts never find it (max 13.5%). A crib of the 100 commonest words' meanings opens it (80%); with no known Voynich word, that crib is out of reach | T352, T353, T354, T361 | the square-table form of it is refuted (T362); religious cribs at the openings and ends, which also cover Latin where the free search fails: T363 |
| Is the vertical echo from glancing up, or from copying an exemplar line for line? The echo does not bend spellings (lower-word bend z 2.2 / 0.1, ZL / IT2a, controls 8.6–18), so a direction test can't tell. Exploratory: it sits in whole words: the word above is repeated exactly (O/E 1.51 in B) or at one edit (1.25) more than its first glyph alone (1.06) | T358, T371 | undecided |
| Is the junction made from both ends? Word ends change before any pen jump: at line ends (z 40) and before a stem inside a line (z 8.7 ZL, 7.9 IT2a), less than at line ends at that sample size (16.8). Descriptive: in A, ends before a stem look like line ends; in B less so. Partly a joined stroke, partly a line-end habit | T374 | undecided |
| B one-off words carry an insertion signature (bridge z 2.9–4.3, page halves disagree). They don't lengthen their lines (T338) and don't sit at transcription trouble (T339): if inserted, then while writing. Are they nulls written on the fly, or ordinary rare words? The high scorers cluster on pages outside first lines too (T622) | T337, T340, T622 | open; T341 dropped |
| Does the scribe prefix a `ch`/`sh` stroke where a line begins? Deleting the first `sh` of a line-initial word leaves an ordinary word 78% of the time, against 56% mid-line (z 5.6; IT2a 7.9); matched for length (exploratory) +.13/+.23 (ZL / IT2a), and `ch` +.13. The glyphs that rise at line starts (`y`, `s`, `d`, `t`) show no such lead-in | T379 (F392) | supported by its rule, length-confounded in part |
| Are the f116v marginal phrases (`michiton oladabas`, `six marix morix vix`, `so nim geismich`) enciphered in the text under a homophonic key? T382's German control failed (plant −2.363 vs shuffled best −2.346 at E 2), so the Voynich was not scored; the Latin control passed. The Latin-only rerun (exploratory, control passed) finds nothing: every crib's best window reads worse than in word-shuffled copies (p .19–.99) | T382, T393 | control-failed; exploratory refuted |
| Are the star labels astrolabe star names (Aldebaran, Altair, Vega as engraved ca. 1400) under one key? ZL fits 41 name letters vs 29 for other labels (p .0125), IT2a only 35 vs 30 (p .16); the bar was .0025 in both. Forced matches ride on the `al-` of Arabic names meeting `o`-initial labels | T390 | undecided |
| Which language do the commonest words' vowel/consonant patterns point to? Without a cipher the patterns name a language 99% of the time; under a homophonic key Sukhotin's split moves and own-language hits fall to 62–77%, so no reading. Exploratory nearest: A French/Spanish, B Lithuanian/Italian. With vowels one glyph each (T394) the test works (controls 92–100%), but A's French lead is thin and past the control range's q95, and B sits farther from every language than a homophonic-consonant cipher ever does | T392, T394 | undecided |
| Where does a word carry its page's topic? No slot dominates (page specificity .01–.07 of each slot's entropy). Exploratory: in A the last two glyphs are more page-specific than the first two (.061 vs .044), the reverse of Latin, Italian and German stems; B's gallows choice is nearly page-neutral. Timm's text is twice as page-bound as the Voynich in every slot. A word's start set by the previous word would carry less of the page's own content | T397 | undecided |
| Is it an a priori class code (Friedman, Tiltman; words that share a first symbol share a subject)? Both topic tests failed their controls; the rigid slots fit, but the generators have them too. In A, local word reuse exceeds what a synonym-merging class code makes (exploratory) | T441b, T441b2, T441b3; F526, F527 | untested by topic |
| Why do `q`, `t` and `k` vanish after a plant stem when the other line-start forms return? Not tall strokes kept off the drawing (post-stem words hold more gallows early, .37 vs .30); 70% of post-stem `o`-words go on `ok-`/`ot-` (59% mid-line). Ring starts and a dropped-`q` test failed their controls | T434c, T434f, T434o; F496, F499, F507 | open |
| Is there a curve-first rule after stems? Exploratory: given the restart's mix of forms, non-curve first glyphs should be .27 of post-stem words but are .05 (gallows .03x, q .27x); bench gallows stay; the second word is ordinary | T439c3, F516 | lead; needs gap kinds coded from the images |
| How do B paragraph ends avoid a lone last word? Not by squeezing, carrying words down, longer spellings, one-off words or short fillers (T434l–p). Padding vs planning undecided (T439b); running text to the margin excluded. Exploratory: B last lines peak near half a line (.4–.7 band .56 vs .32 in pours and Timm); GC2a repeats it (H +.22), but on mostly the same paragraphs (T442, F524) | T434l–p, T439b, T439b2; F504–F506, F508, F512, F517 | open; padding with ordinary words not excluded |
| Is the junction a pen-stroke rule (the last stroke's exit sets the next word's first stroke)? Exit and entry classes from the EVA font's glyph shapes hold 30–34% of it vs 6–7% for random classes (p .02–.03, bar .005); a pure stroke rule would hold 100%. Exploratory: the class part sits on the entry side: keep the end glyph and class only the next word's first stroke, and three classes hold 58% (random 18%, p .002–.004); classing the end glyph adds nothing. After y the next word opens straight or tall (q, l, r, gallows); after n, r, s with a curve; after o, l, e with a gallows | T430, T437, F485, F492 | undecided at the bar; the end glyph seems to pick the next word's first stroke class (exploratory), the rest is glyph by glyph; with the rest of the next word fixed p is .008 / .013 (ZL / IT2a, bar .01, T439a, F511, undecided). On Glen Claston's independent transcription (GC2a) the entry side repeats (p .004) but T430 (p .041) and T439a (p .050) stay short; T439a depends partly on where each transcriber puts spaces (T442, F521–F523) |
| Do zodiac ring labels count their place? They get longer in the transcriber's order along the ring (15 of 20 rings, signed rho +.22), not by clock angle (T559, refuted), and carry no stroke tally. The rise looks mostly like room (exploratory): a label is longer where its figure's neighbours stand farther apart (rho +.27, p .0002; +.58 with figure positions read from the images alone), because the scribe adds a short second word (`ar`, `am`, `al`, `dy`) in wide spots; order adds little once room is fixed (+.13 / +.11, p .03 / .07, ZL / IT2a) | T432, T435, T559, T569; F488, F491, F638, F651 | probably room; whose order it is cannot be tested with these transcriptions |

## Changelog

- 2026-12-19: first version, through T337.
- 2026-12-19: T336 refuted (near-variant key columns don't make near-repeats); T328: the junction resets across drawing gaps.
- 2026-12-19: T330: the margin rule is about the first glyph only, not an eye-skip guard on words.
- 2026-12-19: T345: stacked shifted tables stepped per letter can't make the Voynich's word frequencies.
- 2026-12-19: T342: near-repeats are not copy-and-adapt edits.
- 2026-12-20: T346: decoding is feasible only if the scribe reused spellings; controls added to the open list.
- 2026-12-20: T343 control-failed (ZL); IT2a lead on glyph avoidance after a stem, follow-up T348.
- 2026-12-20: T347 refuted one-word-one-letter decoding for the 31 readable design x language pairs (best 0.21 of the control's gain).
- 2026-12-20: T350 undecided: glyph-chunk ciphers look Voynich-like only with large position-bound chunk sets.
- 2026-12-20: Rust solver (-99% time). T349: one-word-one-letter still no decode (best 0.25). T352: letter-pair codes unreadable by the solver even on known text; brute force T353 running.
- 2026-12-20: T353 brute force fails on letter-pair codes; T354 shows a 100-word crib opens them.
- 2026-12-20: T348: glyph avoidance after a stem gap is a block-start rule; body words lean the other way (T355).
- 2026-12-20: T357 corrected T343/T348/T355/T356: their nulls let a word match itself. No block-start rule after stems; body words echo the glyph above (O/E 1.10).
- 2026-12-20: T358: the vertical echo is a writing trait (structure item 6).
- 2026-12-20: T332: no junction hidden under the margin glyph (pooled test with power). T322: lines beside drawings keep the opening rule (undecided, 65 pairs).
- 2026-12-20: T338/T339: B hapax insertion candidates are not post-hoc additions or transcription trouble.
- 2026-12-20: T351/T359/T360: glyph-group ciphers ruled out in 16 languages; the Arabic flag was not a decode.
- 2026-12-20: T361: mixed-length words (short = one letter, long = two) unreadable even on known text. T237: novelty bursts in A sit at section changes. T323, T324 closed.
- 2026-12-20: T340: B null-word screen passes with a verbose-cipher Latin control (post hoc).
- 2026-12-20: T362 premise: square table over running text excluded; word-aligned pairing open. Solver now holds letter shares per side (Latin square-table control 86%). T363: no fixed-code invocation heads the pages.
- 2026-12-20: T362: the Voynich is not a square-table code in any of 12 readable languages.
- 2026-12-20: T363: religious cribs at openings and ends refuted; T365: no formula word at paragraph edges; T367: Voynich words couple to neighbours like whole natural words (beginning + ending), not letter pairs; T369: no agreement beyond page drift.
- 2026-12-20: T366, T370: square table refuted in Greek and Latin too (14 languages).
- 2026-12-20: T373: herbal pages don't open with a recurring name word (no page-head crib position).
- 2026-12-20: T371: the vertical echo reuses whole words (exact or one edit), not bent spellings; direction undecided.
- 2026-12-20: T374: word ends also change before plant stems, not only at line ends (undecided between a joined stroke and a line-end habit).
- 2026-12-20: T375: m is r's line-end form (structure item 8); r is avoided before any pen jump.
- 2026-12-20: T376: p and f stand for the gallows class (k or t), not one letter.
- 2026-12-20: T377: paragraph ends use the same terminal m as line ends.
- 2026-12-20: T372: square table refuted in Polish and Turkish too (16 languages).
- 2026-12-20: F388 corrects item 8: the swap test does not single out r (l 75%, iin 71%); m = r rests on the deficits and was proposed by Smith (2016).
- 2026-12-20: T380: the line-break reset is not an artifact of the positional forms.
- 2026-12-20: F390 corrects T376: the p/f swap lift is the same in body lines; the k/t-class reading is withdrawn.
- 2026-12-20: F391 corrects T375 after a code review: m does not clearly recur before stems; deficits centered (r -.118, l -.049).
- 2026-12-20: T379: line-initial sh (and ch) delete into ordinary words more than mid-line; open lead.
- 2026-12-20: T381: decode on cleaned text refuted; the positional forms do not hide a glyph-group cipher.
- 2026-12-20: T387: run-on medical verse (Regimen sanitatis) can't be tested by ending periodicity: list-like Latin prose (Pliny) bumps nearly as much; control-failed, Voynich not scored.
- 2026-12-20: T384: common words bend to the junction like rare ones (no whole-word code); the junction holds around circles; line-final m does not follow the fold side.
- 2026-12-21: T383: the sh plume and the k/t loop behave like letters that tell words apart, not free variants, ornaments, hand habits or abbreviations; item 9 added.
- 2026-12-21: T391: vowel-like and consonant-like glyphs are placed inside words like a natural alphabet's, not like a verbose cipher's.
- 2026-12-21: T385: no pharmacist's list rhythm and no jar labels named in recipes; two rows added to Ruled out. Item 9 moved into the structure list.
- 2026-12-21: T382 control-failed (German plant), Latin-only rerun T393 running; T390 star names undecided; T392 vowel patterns can't name a language under homophones. Three Open rows added.
- 2026-12-21: T388 methods audit: prior-work line added under the items; junction strength restated in bits (F411); within-page null halves A's core link (F410).
- 2026-12-21: T394: merged consonants can't lower entropy to the Voynich's; with vowels fixed the language test works but names no language.
- 2026-12-21: T386: the vertical echo is not from copying a draft; no Galen-degree head words, no two-key A/B, no planet-day cycle.
- 2026-12-21: T395: slot columns are chosen together, not independently; prefix tied to core, the two ends nearly independent.
- 2026-12-21: T396 control-failed (no odometer step, exploratory; only the crust ends carry to the next word); T397 undecided (topic not in one slot; A's ends more topical than its starts).
- 2026-12-21: T393 (exploratory): f116v cribs under the Latin model fit no better than in shuffled text. T398: no language read backwards matches the vowel lean (exploratory; control failed).
- 2026-12-21: T399, T400: backwards and mirrored words don't read either; forward stays the best direction.
- 2026-12-21: item 10 (closing units; T402). T402, T403: no language, gibberish or dyslexic writer locks word ends; no dyslexic swaps.
- 2026-12-21: T404–T411: whole words at line ends, labels close, lines not vocabulary units, no closing register, no language as sounds.
- 2026-12-21: T415: the chunk solver is blind to the Naibbe verbose cipher; its negatives leave that family open.
- 2026-12-21: T413 (agent): page head is a display line beyond paragraph heads; no page-long drift; no ink-dip rhythm.
- 2026-12-21: T412 (agent): neighbors set q, a/o, l/r, ch/sh; e and i stroke counts are free like a tally; bench gallows carry the k/t choice.
- 2026-12-21: T418 (agent): recto lead not in later heads; A recto/verso undecided; column echo of last glyphs and margin squeeze as leads.
- 2026-12-21: T389 calibration panel: seven of nine items are the Voynich's own; items 6 and 8 also appear in Timm's copying generator.
- 2026-12-21: T419 (agent): the body barely fixes its closer; longer bodies take shorter closers; g as a line-end glyph lead.
- 2026-12-21: T414 method fixes: items 1, 2, 5, 7 hold on IT2a; quire intervals weaken item 1 and 7 in B and item 6's peak size; item 8's stem rise holds at a tenth.
- 2026-12-21: T420: the solver reads Naibbe given its true units (.886); T351's blindness is a segmentation failure.
- 2026-12-21: T421 (agent): g is not m's line-end variant; g, c, h are not slips; ZL's b is IT2a's -en.
- 2026-12-21: T424 (agent): castled words ruled out beyond about a tenth of tokens; castling can't make the sorted glyph order.
- 2026-12-21: T422 (agent): squeezed last space at the margin holds on held-out lines; recto lead undecidable; chess-move cipher ruled out (T426, exploratory).
- 2026-12-21: T423, T425: a blind word-halves solver reads Naibbe (.79) but finds no language in the Voynich (best share .31); no false alarm on Timm's text (.37).
- 2026-12-21: T427: an order-5 model reads Naibbe better (.90) but its search fails half the Bible controls, so it can't decide the Voynich; rerun with more restarts (T429).
- 2026-12-21: T430–T433: the junction is only partly a pen-stroke rule; the closer trade-off is shared with generators; zodiac labels lengthen along their rings; Hebrew stays untestable.
- 2026-12-21: T435: zodiac labels lengthen where there is room; the scribe adds a short second word in wide spots.
- 2026-12-21: T437: the end glyph picks the class of the next word's first stroke; classing the end glyph itself adds nothing.
- 2026-12-21: T438: the e and i runs are not long and short vowels written by doubling.
- 2026-12-21: T434 (agent round 4): lines are composed at the pen; after a stem the scribe restarts as at a line start; paragraphs never end on a lone word.
- 2026-12-21: T439 (agent round 5): four tests undecided at their bars, one control-failed; exploratory: a curve-first rule after stems, B paragraphs end near half a line, the word before a stem starts like a line end.
- 2026-12-21: T443: words are not written to a fixed spoken length; their evenness matches Hebrew, Arabic and the generators.
- 2026-12-21: T442 (agent round 6): GC2a is the only independent third transcription; the entry-side link repeats on it, the at-bar tests stay undecided.
- 2026-12-21: T441 (agent): not a new script for a spoken language, nor invented roots in a natural grammar; Friedman's a priori class code stays untested; F055 corrected (B's local reuse is inside the natural spread).
- 2026-12-21: T444: two starts per solve make 10 of 16 controls readable at order 5 (held out, still 6 of 10); the Voynich reads as none of the 10 (best share .05).
- 2026-12-21: T446: longer restarts read Portuguese, Polish and Croatian; the Voynich reads as none of them (best .26), so 13 of 16 languages are excluded at order 5.
- 2026-12-21: T448: standard scribal abbreviation moves Latin only a third of the way to the Voynich's end lock (.47-.51 vs .78-.81); undecided, and Timm still fits better.
- 2026-12-21: T459: whether hand rather than topic drives vocabulary is untestable by quire blocks: only the herbal section mixes hands, where hand 1 is Currier A and hands 2/3/5 are B; the planted-change control failed (F539). `$H` in ZL3b is Davis's hand.
- 2026-12-21: T461: choosing each word's Naibbe table by the last glyph written (fresh draw at line starts) creates the edge coupling and the line reset, and misses 5 of 12 traits in both A and B (Timm 7/4); it passes all gates on A but not B, its chart was fitted to Voynich A, and no setting raises the singleton share (F540).
- 2026-12-21: T455: a sheet of word parts read with a sticky finger misses 6 of 12 on B and overshoots near-repeats; the sheet, not the finger, earns its matches (F541). Every generator so far stays at 40-59% singleton types against the Voynich's 68-69%: new word types are the hardest trait to make.
- 2026-12-21: T456/T460: edge MI is the gate that separates; every text and generator so far fails it except T461 on A (F542). The h2 gate works within EVA only (F543).
- 2026-12-21: T449: copying recent words with one sign changed overshoots near-repeats and leaves the end lock, line reset and vocabulary untouched (F545). T450: Lull's table cells are far from the Voynich (F546). T451: label-name test not scored, control failed (F547). T452: A and B are not two Latin-vernacular mixes; B's stronger junction coupling is unmatched by any text (F548).
- 2026-12-21: prompt audit: F001's repeat exclusion holds only for habit-free schemes (F544); 16 follow-ups filed (T468-T483).
- 2026-12-21: T466: the junction coupling does not need a chart fitted to the Voynich: charts drawn up in advance reach A's coupling and the best misses 4 of 12 traits on A, 5 on B; B's doubled coupling and the 68% singleton types remain unmatched (F550).
- 2026-12-21: T468: a Latin spell book (Heptameron, Ars notoria, Agrippa, an exorcism manual) fits little better than Pliny (7/8 vs 8/8 traits missed); litanies repeat whole words and do not make the Voynich's near-variant net (F551).
- 2026-12-21: T467: a sheet of word parts read with a junction habit (start the next word at a prefix row suiting the last glyph, fresh at each line) misses only 3 of 12 traits on A and 4 on B, the closest of any mechanism; its chart is fitted, it overshoots near-repeats, and it lacks drift (F552).
- 2026-12-21: T484: following the chart more strictly (q .70 vs .50) gives B its doubled coupling, but not its singletons or lower h2 (F554). T485: stroke-count variants are not where new word types come from; cutting every e/i run to one stroke barely lowers the Voynich's own singletons (F555).
- 2026-12-21: T453: no full cipher-disk turn at lines opened by rare glyphs (F556). T454: the common-word-sign matcher failed its control (F557). T471: the habit repeat screen failed its control (F553). Bible samples in all these tests are the first 60,000 words (Genesis to early Exodus).
- 2026-12-21: T489: running two cipher words together now and then (6% of pairs) brings the cipher's one-off words to 66% (A) and 61% (B) and matches word-length spread, but too few joined words split into two common words (10%/21% vs 33%/41%) (F558).
- 2026-12-21: T486: T467's sheet walk needs its fitted chart at the fixed setting; an unfitted chart at low j fits A as well (2 misses, exploratory) but not B (F564). T487 (sheet per quire), T470 (long and short signs), T472 (tables in turn) and T465 (hand by bifolio) failed their controls (F559, F563, F560, F562).
- 2026-12-21: T482: zodiac label rings of exactly ten are commoner than chance, as decans of a 30-label sign predict; no Pythagorean 1-2-3-4 grouping (F561).
- 2026-12-21: T500: one chart drawn up in advance serves both sections if the B scribe follows it more often (j .35 vs .15); B then passes the four gates narrowly but misses 5 of 12 (F565).
- 2026-12-21: T498: copying each quire's sheet from the previous one with one-glyph changes gives vocabulary drift (restocking did not), at half the Voynich's size and with a swollen word stock (F566).
- 2026-12-21: T490: a B scribe who favors a few cards brings the cipher's glyph entropy to B's (2.002 vs 1.996) with the coupling kept, but loses one-off words (F567). T497: fusion on that deck nearly matches B's one-off words and their splits, but its reader fell just under 99%, so no verdict (F568).
- 2026-12-21: T501: the sheet walk's excess of near-identical neighbors comes from fingers that keep their row; a scribe who almost always moves (stay .05) matches near-repeats in A and B, but then the walk loses its word-to-word information (word-pair MI +.010 vs +.060) (F569).
- 2026-12-21: T503 (supported by its rule): a sheet copied quire to quire with a fifth of its rows revised toward parts already common gives vocabulary drift at the Voynich's size without swelling the word stock; misses 3 of 12 on A and 1 on held-out B, the best match yet. Still fails one-off words (B .393 vs .679), uses a fitted chart, and part of its drift is the sheet narrowing (F570).
- 2026-12-21: T504: a cipher scribe who favors a few cards and runs 12% of words together reaches the Voynich's share of one-off words in held-out B (68.6% vs 67.9%), with coupling kept and a reader at 99.3%+; too few of the one-off words split into two common words, and h2 rises out of B's band (F572).
- 2026-12-21: T509 (supported by its rule, post hoc): a real, decryptable cipher of Latin (Naibbe tables picked by the last glyph through a chart drawn up in advance, a few cards heavily favored, 6% of words run together) reproduces Currier B's one-off words, their splits into common words and its coupling, missing 3 of 12 traits (word-pair MI too high, near-repeats, drift). A mechanism, not a reading (F575).
- 2026-12-21: T511: fitted on A alone, the same cipher gives held-out B its one-off words (64.7%) with 3 misses, but not its splits into common words, its low h2 or its smaller word stock; B needs its own deck, so one shared cipher scribe is not shown (F579).
- 2026-12-21: T514: pen slips that change one glyph mostly land on existing words, so they add too few one-off words (F580). T480: no simple abugida: the Voynich's best 'vowel mark' class starts 6-8% of words, which marks never do (F581).
- 2026-12-21: T463: Zattera's slot grammar holds on token shares in single transcriptions (82-84% regular) but word-type shares move up to 9 points; B is more regular than A in every file (F582). T477: no new glyph key per sheet (F583).
- 2026-12-21: T495: the ten-label zodiac rings do not start at decan boundaries; every ring on the 12 zodiac pages starts at the upper left (exploratory), a drawing habit (F584). T496: hands within B untestable at page level (F585).
- 2026-12-21: T512: revising the cipher's tables quire by quire breaks decodability under the registered rule; strict tables (exploratory) give drift in A and B at 99.6% read-back but cost coupling; near-repeats stay negative in every cipher (F586).
- 2026-12-21: T515: with a heavily favored deck (s 2) and 15% of words run together, the cipher reaches A's share of one-off words that split into common words (28.7% vs 33.2%) and B's (38.1% vs 41.2%) with the same deck, only the chart-following differing; a registered confirmation is T524 (F588). T491: the Tironian word-sign matcher fails specificity (F587).
- 2026-12-21: T521: a cipher scribe who, one time in ten, picks the spelling nearest a word he just wrote gives the first positive near-repeat excess in a readable cipher (A +25.1% vs +24.9%, B +11.0% vs +29.4%), at the cost of junction coupling; T525 keeps the habit inside the chart's table (F589).
- 2026-12-21: T518: Zattera's slot grammar is a new discriminating trait: the Voynich is ~81-85% slot-regular by tokens but only ~50% by word types; sheet walks and plain ciphers are 22-32 points too regular in types, the word-joining cipher settings come close (F590).
- 2026-12-21: T524 (registered): one cipher scribe for A and B, one deck and joining habit, only the chart-following differing, matches the A/B gates closely but misses 6/5 of 12 traits, always word-pair MI, near-repeats and drift (F591).
- 2026-12-21: T517: every ring of labels, zodiac and other wheels alike, starts at 09:15-10:30 and runs clockwise with a short gap before its start (held-out p .00009, under an amendment; the registered control failed by noise) (F592). T519 one key per quire untestable (F593). T520 hands in B undetectable below 9-10% (F594). T493 no whole-word table cycle (F595).
- 2026-12-21: T526: running words together is what gives the cipher the Voynich's irregular word types (slot-regular types fall 37-42 points from f 0 to .15; the deck moves them 1-2) (F596). T522 (registered): strict per-quire table revisions give drift 5/5 in A and B, readable, at a cost in coupling (F597). T525: picking the card nearest a recent word keeps coupling and makes near-repeats positive, overshooting at h .5 (F598).
- 2026-12-21: T523: the word-sign matcher cannot separate sign words from Timm-style copying even against meaningless generators; the Tironian line is closed for this measure (F599).
- 2026-12-21: T530 (registered): revising tables per quire only inside each spelling keeps the junction coupling and still gives drift in A and B; B now misses only 2-3 of 12 traits (word-pair MI, near-repeats, halves), the closest model in B (F600).
- 2026-12-21: T531: the combined cipher scribe (deck s 2, strict revisions, nearest-card habit, run-together words) matches word-pair MI and drift on every text for the first time, near-repeats on most; coupling is lost to the revisions and B has too many types: B misses 3, A 4 (F601).
- 2026-12-21: **T533 (registered): a Latin cipher scribe who revises his tables per quire only inside each spelling and often picks the table whose spelling echoes a word he just wrote matches 11 of 12 traits in B (median) and 10 in held-out A, readable at 99.4%: the best model so far. Still off: word types per 10k, A's near-repeats, split share and h2 (F602).** Next: other plaintexts (T536), blind-read control (T537).
- 2026-12-21: **T535 (registered, nothing fitted): the combined scribe with edge-keeping revisions replicates T533's level on new seeds: B misses 1 of 12, A 2; still too many word types in B, split share and h2 off (F606).**
- 2026-12-22: **T543 (registered): the T533 scribe fits the Italian Bible (B 1, A 3 misses) and Pliny's plant books (B 2, A 3) as well as the Latin Bible, so the fit belongs to the mechanism, not the plaintext; split share, A's near-repeats and the type count fail the same way on all three (F614).**
- 2026-12-22: T541: joins allowed only into well-formed words are too rare to matter (F613, corrects F608's reading). T545: a weaker echo habit for A alone leaves A at 4 misses (F615). T544: pen lifts between half-word units match split share and singletons in both sections but miss 4 traits (F616).
- 2026-12-22: T548 review of all graphs: T544 was not the first to fit split share and singletons (T524 was, with run-together words); A in T533, T543 and T545 used the unconcentrated deck, so its excess types may be a deck effect; one-off words always arrive with new word types, and the drift and echo repairs raise h2 (F617).
- 2026-12-22: **T546: lifting the pen after a unit that ends in a word-final glyph keeps T544's split share and singletons and brings word types into range (2,640/2,722 per 10k vs 2,307/2,966), the first model to hold all three; edge, R, word-pair MI and word-length spread still miss (F620).** T513: a link acting on prefix-less words supplies A's word-to-word information but drives edge coupling far out of range (F618); T502: the sheet-walk chart on shared heads is no better (F622). T540: split one-off words do not split at one fixed slot boundary (F621). T492 and T542 failed their controls (F619, F623); T534 counts the spellings each quire revision changes (F624).
- 2026-12-22: T547: capping a written word at two half-units fixes word types and word-length spread but loses the one-off words, so T544's singletons came from its long chains (F625).
- 2026-12-22: T561: a soft cap on T546's lifts overshoots split share at every setting; word types match, but R, word-pair MI and the halves trait miss on every text (F626). Across the pen-lift line (T544, T546, T547, T561), edge, R and word-pair MI never come into range.
- 2026-12-22: T557: neither boundary alone fixes coupling; exploratory: lifting the pen between a prefix half and its suffix half is what raises coupling and R, and the same lifts supply the split share (F627).
- 2026-12-22: T551: on B's deck, Currier A's word types, edge and R come into range, so A's earlier misses came from its deck setup; the echo habit fitted on Latin overshoots on Italian, so the registered rule refutes it (F628).
- 2026-12-22: T562 (control failed by one text's reader at 98.93%; exploratory): on the same seeds, edge coupling, R and split share all rise together with the pen lift between prefix and suffix halves; split share reaches the Voynich only where coupling is far too high, so the split one-off words need another source (F629).
- 2026-12-22: T553: drawing revised glyphs by the pairs the tables favor lowers B's h2 only from 2.246 to 2.208; the scribe without revisions is already at 2.157 against the Voynich's 1.996, so the h2 gap lies mostly in the base scribe (F630). T550: a heavier deck cannot shrink the stock of spellings (above s 2 the deck saturates), and on T535's scribe the join rate drives word types while split share levels off near 25% (F634). T558: B's preferred split boundary replicates on IT2a but is no more than random joins of common words give (F631). T552: bands from the Voynich's quire spread are too narrow to admit a book's own other half (control failed, F632). T560: non-ring labels lack the power to test label order (F633).
- 2026-12-22: **T565: keeping only 4 of the 6 tables in use is the first card-stock lever that lowers word types and raises split share together (B 2,699 per 10k, split 36.4%); coupling halves, likely because the chart still names the tables put away (F635).**
- 2026-12-22: T566: redrawing the chart over the kept tables recovers part of the coupling (B edge 60-70% of the Voynich) but misses 4 in each section. **Caveat for this whole line: the junction chart r2 is one seeded random draw chosen in T466 among six by gate measures on Voynich A, so A has not been fully held out since T489** (F639). T554: revising the tables per sheet moves the partner-leaf likeness only a tenth of the way (F636). T564: the card habit, joins and revisions each carry about 0.07 bit of B's excess h2; no single habit sets it (F637). T559: ring labels follow the transcriber's locus order, not clock angle (F638).
- 2026-12-22: T570: a chart by rule (common endings to the least-dealt tables) couples less than the redraw with fewer tables (B edge about half the Voynich), so a table's rarity is not what carries the coupling; r2 sends y to a table that opens half its spellings with q, the lead T571 tests (F640).
- 2026-12-22: **T563: the inner pen lift raises edge coupling, R and split share together, replicated under a registered rule on fresh seeds (rho .969 for all three in both sections); no dose matches edge and split share at once (F641).** T568: the cipher's excess B h2 is spread over frequent glyphs, led by word-closing y, d, s and r; T535 lets y be followed by something other than a space far more than the Voynich (23% against 9%) (F643). T476: the sign lists on f57v, f49v and f66r do not order word openings (F642). T556: no sign change at A's paragraph starts; a small jump in B, sign change or topic open (F644).
- 2026-12-22: T571: the coupling hangs on where the chart sends y-final words: only gamma1 (r2's choice) reaches the Voynich's B edge; q openings explain part of it (rho .64), and gamma2, which opens with o, couples as much as q-heavy alpha (F645).
- 2026-12-22: T567: a card habit that remembers the whole open sheet does not make partner leaves alike (-0.75 against -12.12) and removes near-repeats; changing only the cipher scribe's spelling choice or tables has not moved partner likeness past about -2, while whole-word reuse (T303) reaches -10.9 (F646).
- 2026-12-22: **T572: four tables plus an inner pen lift one time in ten reaches B's coupling (+.248 against +.250), R, split share (37.5%) and near-repeats (+29.1%) together for the first time; word types are 51% high and word lengths too variable (F647).** T578: restoring run-together words makes types worse (3,975), since each join packs more entries into a word; T565's lower count came from having no lift joins, so the vocabulary needs fewer joins, not more (F648, correcting F647's reading).
- 2026-12-22: T579: capping the same scribe at one prefix-suffix pair per written word brings B's word types (2,113) and length spread (CV .344) into range and A's coupling into band, but loses one-off words (B singletons 47.6%) and some B coupling; cap 3 keeps one-off words but overshoots coupling (F649).
- 2026-12-22: **T580: letting the scribe run on to a third unit one time in four brings B's coupling, R, word types (2,357), length spread (CV .360) and split share into range together; one-off words stay short (55.7% against 67.9%), and A again overshoots coupling at the setting chosen on B, the third time (F650).**
- 2026-12-22: **T581: with more run-on and less lifting inside entries the four-table scribe comes closest to B yet (coupling +.256, split share 41.9%, types +8%, length CV .357), missing only one-off words (-11%) and word-pair MI; A misses coupling at B's setting a fourth time, so one setting does not serve both sections (F658).**
- 2026-12-22: T577: copying the cipher of a word already on the open sheet makes partner leaves more alike than any spelling habit (-5.1 against about -1; Voynich -12.1), but repeats whole runs of cipher words, raising word-pair MI and lowering coupling and near-repeats (F659).
- 2026-12-22: T588: a quire-parity split of section B compares quire 13 with quire 20 (each about 77% of its half), which differ beyond band on word-pair MI, near-repeats and types; any held-out split must alternate leaves within quires (F660).
- 2026-12-22: **T585: coupling is only partly predictable from the desk (rho +.55 on new arms); exploratory, the six-table scribe with r named for gamma2 is the first setting to put coupling in band in both sections (B +.250, A +.134), but writes 41% too many word types (F661).**
- 2026-12-22: T590: on held-out alternate leaves B holds (edge and R in band 5/5, types within 1%, 1 miss), but A's cell overshoots coupling again; what fails in A is coupling and split share together, and split share shrinks with sample size faster for the scribe than for the manuscript (F662).
- 2026-12-22: T591: keeping gamma2 on the four-table scribe does not carry T585's two-section fit over; A's coupling stays at +.20 to +.23 in every arm, so the A gap sits in the lift, cap and run-on habits or in how often A follows the chart, not in which tables are kept (F663).
- 2026-12-22: **T592: split share depends on how much text is measured; the scribe matches it only at full size, and in 4,000 words the manuscript has about three times as many one-off words made of two common words (A 263 against 92) (F664).**
- 2026-12-22: T593: following the chart less closes only half of A's coupling gap; along the model line, run-on is what lifts A's coupling out of band (x 0 +.141, x .25 +.192), while the six-table scribe without pen habits keeps A in band: A and B may be two scribes with different desks (F665).
- 2026-12-22: **T587: our own best cipher cannot be read blind: given the true word splits the solver reads T580's text at 99% of letters, but blind only 13%, though 69% of words are split right; a 100-word crib gives 36%. Decoding a cipher of this kind turns on finding the splits (F666).**
- 2026-12-22: T597: letting the letter model re-choose the splits reads Naibbe (.903 to .974) but not our own cipher (.132 to .122, splits get worse): our scribe's written words are not always one or two table units, and that is what a blind solver relies on (F675, exploratory).
- 2026-12-22: T602: fewer tables with dropped spaces lift the joined one-offs only to about half the manuscript's share before types break, and A loses its coupling at four tables (F676).
- 2026-12-22: T603: reusing the sheet's last spelling per letter overrides the chart and collapses coupling and near-repeats; partner leaves stay no more alike than under copying (-4.3 against -12.1), so neither copying nor reuse explains the partner-leaf sharing (F677).
- 2026-12-22: T583: interior y in the cipher model's words comes from run-together joins (51.5%), and its y-words open lines at half the general rate where the manuscript's do at 3.4x (F678, F679).
- 2026-12-22: T584: Davis hands 2 and 3 in B are alike in coupling; the gap is between languages A and B, not B's hands (F680, control failed as registered).
- 2026-12-22: T608: joining only after a few short frequent words drops under one space in ten and cannot make the joined one-offs (F681).
- 2026-12-22: T555: a two-way chart brings A's word-pair MI into band, but four fifths of the lift comes from squeezing cores per first glyph (F682).
- 2026-12-22: T600: the practice test's control could not pass with 10 blocks, a rule error; redo filed as T614 (F683).
- 2026-12-22: T604: label one-offs are longer than running-text one-offs, half begin with o, and few occur in running text (F684, exploratory).
- 2026-12-22: T586: the line-opening tie sits in a few directed pairs plus class-wide gallows avoidance, inside paragraphs (F685).
- 2026-12-22: T609: even identical plaintext on both leaves gives partner excess -3.8 against -12.1, because the spellings differ; no plaintext read straight closes the gap (F686, control failed).
- 2026-12-22: T606: the best two-scribe pair meets 2 of 27 traits it was never fitted to, both null bands (F687).
- 2026-12-22: T481: the Sworn Book control cleaned; the junction with same-glyph avoidance is now in 0/14 panel texts (F688).
- 2026-12-22: T619: the sh plume's pull on the next word's q is a word-pair link, not a line register (F689).
- 2026-12-22: T620: hand 2's k/t change peaks at f75v/f76r but cannot be tied to a boundary (F690).
- 2026-12-22: T621: m is the only line-end form; @175; and sh-to-ch fail the screen; F401 corrected (F691).
- 2026-12-22: T611: y-words and t-words open later lines of a paragraph; the excess is spread over many words (F692).
- 2026-12-22: T615: split share cannot show a local vocabulary, since a page-local plant moves one-offs and splits together (F693, control failed).
- 2026-12-22: T613: the label o-mark test cannot see an o put on an ordinary word, which lands at the token baseline (F694, control failed).
- 2026-12-22: T622: B's high-scoring one-offs (code-name candidates) cluster on pages outside first lines too (F695).
- 2026-12-22: T623: the labels' herbal-B lean is only partly spelling style (F696, undecided).
- 2026-12-22: T624: A and B rank near-variants of a core the same way, fewer reversals than chance (F697).
- 2026-12-22: T625: no seven-paragraph cycle of openings in the star section (F698).
- 2026-12-22: T612: alternation of openers not scored; the plant was too small for B (F699, control failed).
- 2026-12-22: T616: spelling the line's first word without the junction is what the model already does; the y line-start excess needs a habit that writes y (F700).
- 2026-12-22: T479: a word as the sum of its sign values gives no decode in any language (F701).
- 2026-12-22: T617: even the same plaintext on both leaves, at any number of tables, gives partner excess -1 to -2 because each copy is spelled anew; plain Latin poured in gives -12.25, the Voynich's level, so partner likeness needs words written the same way each time (F702).
- 2026-12-22: T627, T628: the label o-mark and local-vocabulary tests lack the power to see a plant at the manuscript's size; both lines are closed (F703, F704).
- 2026-12-22: T635: correction to T586: B's gallows avoidance sits across paragraph breaks, not inside paragraphs; the opening tie itself replicates in IT2a (F710). T632: the y, t and ch line-start shares replicate in IT2a (F708). T629: partner leaves share rare words slightly more than common ones, but no more partner-only words than distance predicts (18 against 13.3), so what they share stays open (F706). T626 and T631 failed their controls (F705, F707); T633 had too few pairs to decide (F709).
- 2026-12-22: T610: keeping doubtful word splits out of the key does not help the solver read our own cipher (.111-.149 against .132 blind); even a key fitted on rightly split words alone is found on 3 of 6 seeds (F711).
- 2026-12-22: T636: B's gallows shortage is the lines' places in their paragraphs, A's inside paragraphs is not (F714). T637: line-start shares hold in GC2a, a third and independent reading (F715). T630: no alternation of openers beyond the one-line tie (F713). T614 failed its control (F712).
- 2026-12-22: T639: too few q-over-ch lines to tell an ordered tie from clustering by ratios (F716, control failed); T643 asks it inside each paragraph.
- 2026-12-22: T638: the editor's paragraph marks may or may not lean on gallows (undecided), but the line-start and gallows results barely depend on the doubtful ones (F717).
- 2026-12-22: T643: q above ch is a matter of order inside the paragraph, not of clustering (F718). T607: removing any one habit of the T580 scribe leaves his text unreadable to the solver (.08-.14), though true splits read .98-.99 (F719).
- 2026-12-22: T644: q above ch is a tie between neighboring lines only (F727). T641: ordinary scribes' line starts could not be measured on 400-600 lines (F721). T457: the topic test failed its own controls (F720). T642: on wrongly split text the letter model prefers a wrong key on T580, open on T535 (F722). T483: 203 record cells repaired (F726).
- 2026-12-22: T651: q above ch replicates in GC2a (F729). T645: the solver reads our cipher only once about 88% of word tokens are split right; mdl gets 69-72% (F728).
- 2026-12-22: T648: 111 statements reworded to match their findings (F730).
- 2026-12-22: T647: every line pattern we measured had been reported before, with a measure, except any gallows below any gallows; credits added (F733).
- 2026-12-22: T652: no ordinary prose scribe of 21 has Voynich-sized line-start preferences (F736). T653, T654: line openings are read as consistently as other words (F732, F734). T508: the repeat spectrum cannot separate schemes either (F735).
- 2026-12-22: T660: A's shortage of gallows lines below gallows lines returns in GC2a (F739). T659: line-final m is read alike by all three readings, and its excess holds on unanimous line ends (F738). T657: the end-to-start rate test failed its control (F737).
- 2026-12-22: T658: the opening tie sits in seven directed pairs in all three readings (F740).
- 2026-12-22: T649: a cipher scribe free to choose his line openers reaches the line-start shares but none of the opening tie (F742). T458: neither published gibberish test separates the Voynich from self-citation text (F741).
- 2026-12-22: T662: whether the opening tie crosses a page turn cannot be tested (F743). T663: the last-word test's shuffle check was set too tight and failed (F744), redone as T667.
- 2026-12-22: T655: 47 empty control cells filled, five unlogged STRUCTURE numbers traced and logged (F746-F748), and six early ideas logged as tasks T671-T676 (F749-F756). T656: the hand-or-topic vocabulary test failed its shuffle control (F745).
- 2026-12-22: T661: the seven opening pairs do not join into longer runs (F757).
- 2026-12-22: T667: B's continuing lines end on a shorter word, beyond 20 of 21 ordinary scribes; A does not (F758). T618: a moving split lattice does not let the solver read our own cipher text (F759).
- 2026-12-22: T668: the seven opening pairs hold in Davis's hands 1, 2 and 3 alike (F760).
- 2026-12-22: T669: within one hand, pages of a section share words beyond chance; whether a hand has its own word stock cannot be seen (F761).
- 2026-12-22: T670: the same-page check of B's short last word is underpowered (F762).
- 2026-12-22: T679: the opening pairs are carried by many different words, not a formula (F763).
- 2026-12-22: T666: a cipher scribe who glances at the opener above still makes almost none of the opening tie (F764).
- 2026-12-22: T680, T681: the space before a line's last word is marked uncertain more often in GC2a too (OR 1.33, p .0001) and the readers disagree about it a little more (1.48, p .05), both short of their bars (F765, F766).
- 2026-12-22: T664: most word-level items were reported before us; Prior work credits Tiltman 1951, Smith & Ponzi 2018, Zhang & Sheng 2026 and others (F769). T677: the opening pairs appear in none of 15 panel texts (F767). T678: line-final m is shared by hands 1-3 (pending).
- 2026-12-22: T594: testing dropped spaces by whether a joined word's parts recur side by side cannot work (planted joins score 1.06); T596 uses the coupling at the cut instead (F667).
- 2026-12-22: **T595: two scribes fit best: hand 1 writing A at a six-table desk without pen habits and hands 2-3 writing B with the lift, cap and run-on put coupling in band in both sections and types within 8%; they still build too few one-off words from two common words (split share at 4,000 words 7% against about 20%) (F668).**
- 2026-12-22: T596: the coupling at a joined word's cut cannot detect planted dropped spaces either (1.7 SE against 2); the generative test T598 decides (F669).
- 2026-12-22: T598: random dropped spaces add a new word type per join and break types long before the joined one-offs reach the manuscript's share; its joined one-offs must replace other rare words, not add to them (F670).
- 2026-12-22: T589: slips on copied cipher words undo the sharing between partner leaves and cost coupling; copying runs is not the partner-leaf habit (F671).
- 2026-12-22: T599: labels' one-off words are no more often two common words joined than running text's at the same size, so rare names were not spelled out of syllable codes; 96.6% of herbal first words begin with a gallows (F674).
- 2026-12-22: T582: B's paragraphs do not change vocabulary like new chapters (drop +.006 against +.03 to +.06), so its paragraph-start glyph jump is not a change of subject (F672). T516: with marks read as glyph groups the Voynich still starts words with marks too often for an abugida (2.3% A, 4.2% B against 2%) (F673).
- 2026-12-22: T575: B's small jump in glyph mix at paragraph starts is the size a change of topic alone gives (Latin with a new chapter per paragraph: +.0116 against the Voynich's +.0132), so no sign change is needed there (F653). T573: the cipher puts y inside words 6 to 8 times as often as the Voynich, which keeps non-final y mostly at word starts (F654). T574: the sign lists on the key-like pages do not order the junction step; any order passes the null the junction gives (F652). T569: every EVA transcription shares one ring-label numbering, so transcriber against page cannot be tested here (F651).
- 2026-12-22: T576: coupling does not follow how concentrated a table's openings are, and sending a second common ending to a q-heavy table lowers it; the chart seems to couple best when its targets differ from one another (F655).
- 2026-12-22: T549: the best cipher model has none of the Voynich's ties to the line above (no echo, no avoidance of the opening above, no tie between line openings: MI z about 0 against 15.3 in A and 11.6 in B) and writes the same word twice in a row less often than chance (O/E .65 against .94; corrected from 'a word from the line above', F659); glance habits fix only the echo (F656).
- 2026-12-22: T539: without run-together words the combined scribe matches B's type count but loses the one-off words (F607). T529: in the Voynich, one-off words split into two common words regardless of slot regularity (ratio .95/1.09), while the cipher's run-together words split only when irregular (ratio 4-9) (F608, corrected by F613). T541: joins allowed only into well-formed words are too rare to matter (1.2% of cipher pairs vs 6.8-8.2% of Voynich pairs) (F613).
- 2026-12-22: T527: ring labels lengthen clockwise (rho +.165, p .003) (F609). T528: hands in herbal B differ by no o-to-a habit of 10% or more (F610). T537 (blind read of a T533 cipher) is blocked.
- 2026-12-21: T532: several spellings per letter make near-repeats but cost coupling and split share; one spelling per table with the card habit (T525, T533) stays better (F602 caveat, F605). T447: shorter, more restarts solve more order-5 cases, all three Naibbe seeds at .90 (F603). T499 step 1: long-and-short signs read at .97-.99 in Latin and Italian at order 3 (F604); the 16-language Voynich run is under way.
- 2026-12-21: T506/T507: T503's drift comes with the sheet narrowing quire by quire, which the Voynich does not show (F577); coining new forms on the sheet buys one-off words only by swelling the stock (F578). T510: an ending-to-core chart gives A too little word-to-word information (F576).
- 2026-12-21: T505: a random row-to-row chart from suffix to next core adds too little word-to-word information to the walk (F573). T488: the banded repeat screen failed its control, so F001 still covers habit-free schemes only (F571).
