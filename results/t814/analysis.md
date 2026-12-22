# T814 analysis: can this text be decoded?

Nathan's request, beside the plan. Analysis only; no Voynich decoding has been run. Sources: STRUCTURE.md, findings.csv (F001–F897), and the archive's `docs/BILAN.md`, `DECOUVERTES.md`, `docs/PISTES.md` (studies S1–S161).

## 1. Judgment: is it language under a cipher, a constructed/verbose system, or meaningless?

**I think the text is a constructed writing system — either a verbose cipher or a no-message generator — and I do not think the present evidence shows it carries a recoverable message.** In plain terms: I would not bet on it being readable today, and I say why below.

For a message under a cipher:
- Item 7 (STRUCTURE) is the one measured fact that groups the Voynich with natural words, not ciphers or generators: blind split into a beginning and an ending, a word links to its neighbors the way Latin/Italian/German words do (`ending → next-start` at .18 of the within-word link, natural .08–.24), and Sukhotin's vowel-like glyphs sit where ten languages put vowels (T367, T391). This is the strongest cipher-side evidence.
- A real, decryptable cipher of the claimed kind *can* reproduce the text's statistics: the T533/T535 scribe of Latin matches 11 of 12 trait bands in B and 10 in A, read back at 99.4% (F602, F606), and the fit survives on the Italian Bible and Pliny (F614). So "a Latin table cipher" is not excluded by the surface.
- Designers of the Voynich's only unrivaled trait — the word-end lock, .78/.81, beyond 79 languages and every gibberish sample (F525, F426) — built the closest match from the Voynich's own word tables (Naibbe .74, Timm .71). A cipher that reused the text's own spelling habits is the cleanest mechanism for that number.

Against a message, and I find these heavier:
- **Every direct reading attempt has come back negative, with controls that passed.** The solver reads every planted cipher of the family at 88–100% (one-word-one-letter T347, square tables T362/T370, word-halves Naibbe .907 F772, order-5 in 10–16 languages T444/T446), yet on the Voynich ten languages reach at most **.10–.26 of a control's gain** (F482, F772; T347 best .25, T350 best .20, T444 best share .05). A real cipher of the tested class would sit near its control; the Voynich sits near shuffled text and near Timm's generator (.05–.37, not a false alarm distinguishable from the manuscript). This is the single most damning result, and it is reproduced against three independently generated control families.
- **The one structure a cipher requires — language structure under a fixed key — is exactly what is absent.** Item 5: a line's opening glyph carries no key to its line (T326, F324); item 2: the junction holds only 2–4% of a first glyph's freedom (F396), which is pen movement, not a letter. The main model *assumes* the letter lives in the word core, but the core's word-to-word information is what every decoder has failed to turn into language.
- **The habits the text shows are scribal, not cryptologic.** The junction resets at line breaks and at plant stems inside a line (item 4), follows the moving pen around circles (F397); line starts pair with the opening above through seven directed pairs that no plain-text scribe of 21 and no modeled cipher scribe produces (F687, F765–F777, F791–F792). These are behaviors of a hand writing, not of a key. STRUCTURE.md is explicit: the same habits would arise with no plaintext at all.
- **The archive's no-message fabrication process is nearly as good as the cipher model, sometimes better.** The six-gesture copyist reproduces 12 of 13 B measures (S79), reproducing word order but not vocabulary; Timm's self-citation generator matches the word structure at the same or better level, and the 2026-12-21 word-formation study reaches 12/13 too. The cipher model's edge is small and rests on fitted knobs (F639: the junction chart was picked on Voynich A, so A is not fully held out; F687: 2 of 27 never-fitted trait rows).

Net: the text is word-like and slot-regular (F518/F590), consistent with a verbose/card-based cipher *or* a card-based generator. The decisive discriminator — a frozen key that reads held-out text — has been looked for repeatedly and never found. Until one is found, the honest reading of all 897 findings is: **structure explained by writing habits; no language established.** I lean, weakly, to "carries no message" over "carries a message we cannot read," and I would not claim more than that.

## 2. The most promising route, and why earlier attempts failed

The nearest miss is T587/F666, not any earlier decode. The current-model cipher reads at **.990** given the true word splits and **.132** blind; the barrier is **finding where words split, not reading letters**. F728 shows why it is a wall, not a slope: the solver reads only once ~88% of word tokens are split right, and the best blind splitter (MDL) manages 69–72%. Every failed line failed at that wall:

- Word-halves (T423/T538, F482/F772): read Naibbe at .907, nothing on the Voynich — Naibbe's words are always one or two table units, the current model's are not.
- Joint re-splitting via the letter model (T597, F675): does not help; makes the cipher worse, while the same loop lifts Naibbe. The letters alone do not contain the split.
- Lattice anneal over split points (T618, F759): no better than MDL; with true letters pinned the *same* search reaches .80–.84, so the search fails, not the objective.
- Cribs (T354, T587): 100 commonest-word letters lift the read to .36–.45; 88% splits plus a crib would do far better. The Voynich offers no known crib word, so this is out of reach without an independent anchor.

So the promising route is **recover the splits and the key together from the text's own structure** (the issue's "tables and plaintext recovered from the text itself"), not from the letters. The model's pen-lift rule (T557: the lift sits between a prefix half and a suffix half) and the closing-unit structure (item 10) give a prior over split points that no prior segmenter used. I expect this to fail — F675/F759 suggest splits are not recoverable by search — but it is the only door left ajar, and it is cheap to test under the plan's controls.

## 3. What a reading would have to explain

A real reading is not a key that fits some pages; it must make these measured habits *consequences of the key or harmless to it*, on held-out text, or collapse them:

- **The junction (item 2) and its resets (item 4).** A word's first glyph is biased by the previous word's last glyph, and this stops at every pen jump. A reading must say where the letters are given that the first glyph is steered by the pen, and must not dissolve the clause that in-line pairs still read as language.
- **The seven directed opening pairs and the margin rule.** Line starts pair with the opening above (`q` above `ch`, etc.), shared by every hand and every transcription, absent from all 21 ordinary scribes and all modeled cipher scribes. A key must either produce these as a byproduct or leave them as pure scribal habit without hiding the plaintext.
- **The closing unit and end lock (item 10).** ~94% of words end in `y n r l m s g`, and `a`/`i` live only inside the closing cluster — a lock no natural alphabet reaches. A reading must show the letters are carried by the core while this closure is a spelling habit, as the current model assumes.
- **The three-part word, the vertical echo, the display first lines, B's short last word, and the line fitting (items 1, 6, 11, page facts).** A reading must be consistent with these, and ideally derive them from the enciphering process.

Short form: the first glyph and the closing glyph are spoken for by the writing system; the message, if any, lives in a word's core, and a reading has to extract running Latin from the cores alone while all these habits keep holding. That is a much tighter signal than any decoder yet demanded, and it is why "reads as running language" is the right bar rather than a word-recognition rate (PISTES.md states the same condition).

## 4. What I would try that we have not, and what would prove me wrong

The single genuinely untried thing is the one the issue registers: **a frozen-key, held-out read of the Voynich**, which no task has run (T538 fitted and scored each layout whole; T587 deliberately never touched the Voynich). Concretely — fit the key and segmentation on training pages only, freeze and commit them, then score the held-out pages against both negative controls. Add the structure-informed splitter as the one new piece of method.

What would prove me wrong: a frozen key that reads held-out Voynich pages as running Latin better than (a) the same pages with words exchanged and (b) Timm's text, at a meaningful margin, on a measure fixed in advance. That would end "no message." Anything short — including a positive control that itself fails, which F666 makes likely for the full model — keeps my judgment, and the verdict would be control-failed or refuted, not a reading.

My honest prior, stated for the record: the plan will most likely return **Claim A refuted on the Voynich and Claim B control-failed** — i.e., the same conclusion as T538, tightened and registered. I do not expect a reading. I expect the value of T814 to be registering the one test that could have produced it, so the "no message" side has a clean, falsifiable claim instead of a pile of near-misses.

## 5. Outcome (added after stage 1)

Stage 1 came back exactly as predicted: **control-failed**. seg_lift matched .77–.84 of true splits (below F728's ~88% cliff) and the solver read .07–.21 against the .60 bar, while the same solver read the ciphers at .97–.99 given the true splits. The Italian cells failed even with true splits because the Latin letter model cannot read Italian — a design flaw of the control, not of the method. This does not change the judgment above; it confirms the segmentation wall is the barrier and that no stage 2 or Voynich decode is warranted. See `report.md` for the full table.