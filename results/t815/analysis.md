# T815 analysis: is a reading within reach?

## Judgment

**The present evidence does not justify a claim that the manuscript can be decoded.** It establishes a highly regular writing system. It does not establish that the system carries a recoverable natural-language message.

The strongest structural description is a **constructed, probably verbose scribal mechanism**. That description is neutral about meaning. A table-driven scribe can encipher Latin, Italian, or no plaintext at all. The archive has demonstrated the first two possibilities in generators, not in the manuscript. The third remains a live explanation.

My ordering of the hypotheses is therefore:

1. **Constructed or verbose system:** best supported as a description of how the glyphs were produced.
2. **Natural language under a nontrivial cipher:** still possible, but no key, aligned plaintext, or reliable semantic crib supports it. Ordinary period ciphers are poor candidates.
3. **Meaningless generated text:** also possible and sufficient for many measured traits, but no existing generator explains the whole manuscript. “Meaningless” must not be confused with “random” or “unstructured.”

This is not a vote that the text is meaningless. It is a refusal to infer semantics from a good statistical fit. `BILAN.md`, `DECOUVERTES.md`, and `PISTES.md` reach the same methodological limit after many calibrated failures: stop broad decipherment on the present evidence unless an independent alignment, gloss, or validated discriminating method appears.

### Evidence for natural language under a cipher

- Some word-level behavior is language-like. Words link to their neighbors more like whole natural words than like independently spelled letter pairs, although the panel calls this trait generic rather than Voynich-specific (F454). Vowel-like glyphs occupy natural-looking positions, unlike the one verbose glyph-group design tested (F402). That comparison omitted meaningless generators and does not identify a language.
- Labels and running words share the closing-unit habit (F433). This is compatible with names and prose using one writing system, though it supplies no name or key.
- A small excess of recurring three-word strings across B pages exceeds what their word pairs predict (F884). Timm's generator does not reproduce that particular excess (F886). This could be phrase memory, local copying, or another shared process. It is about 28 excess slots in 17,512, and its quire distribution is underpowered (F893). It is not a readable phrase.
- A verbose cipher can generate much of the observed word structure while remaining exactly reversible with its tables. The best early combined scribe missed a median of 1 of 12 fitted traits in B and 2 in A (F606). T580's third-unit mechanism brought several further B properties into range together (F650). These are existence proofs for a possible mechanism, not decryptions.

### Evidence against the simple cipher versions

Ordinary substitution, homophones, nulls, nomenclators, and tested abbreviation systems move in the wrong direction on conditional entropy and other distributional properties. Voynich A/B conditional entropy is 2.32/2.09 bits; the tested period systems range from 3.33 to 4.32 (F229). This excludes those tested mechanisms under their settings, not every possible cipher of a natural language.

| Test | Reference result | Test result | Finding |
|---|---:|---:|---|
| T580 letter recovery | 0.990 with true units | 0.132 with blind MDL units on the same cipher | F666 |
| T580 with 100-word crib | 0.990 with true units | 0.359 letter recovery on the same cipher | F666 |
| Blind word-halves | Naibbe recovery 0.903–0.909 | best Voynich share 0.099 of a control's gain | F772 |
| Astrolabe-name crib fit | required both `p<=.0025` | ZL `p=.0125`; IT2a `p=.1646` | F407 |
| Latin f116v phrase search | planted Latin control passed | every real best window worse than shuffled copies | F422 |

The third row's Latin control recovered only 0.46, so that run cannot exclude a Latin verbose cipher (F772). It does show why another blind run is a weak use of effort.

The external anchors are also weak. Herbal page heads do not recur within their pages as plant-name controls do (F380). The star-name result fails its two-transcription threshold (F407). The f116v placement search is refuted (F422). Same-plant pages initially showed slight lexical sharing, but the excess falls from +.028 to +.015 after the unsupported Asarum pairing and arum group are removed, with `p=.20` (F874, F878, F880). Editorial stability does not make a botanical identification true (F878).

### Evidence for a constructed or verbose mechanism

- Conditional glyph entropy is unusually low, word endings are exceptionally locked, and table-built texts are the closest comparison in the end-lock panel (F229, F426). Ordinary alphabets, tested designed scripts, invented roots, and short human gibberish samples do not account for that combination (F426, F525).
- The text has local production rules rather than only global frequency regularities. The previous word's ending biases the next opening and same-glyph junctions are avoided (F325, F831). The junction stops at pen jumps. Line openings form seven directed pairs across transcriptions and hands (F740, F760). These are process evidence.
- Reversible verbose generators reproduce several difficult properties jointly: concentrated spellings, near-repeats, drift, coupling, word lengths, and some singleton behavior (F602, F606, F650, F658). Changing the plaintext from Latin to Italian or Pliny leaves the fit essentially unchanged (F614). Thus the fit supports the scribal mechanism, not Latin.
- Labels close like running text, and word forms change by position and available room. These facts favor a shared productive system over a collection of unrelated nonsense strings (F433, F494, F503).

The evidence does not make the current verbose model correct. T580 misses B singletons and overshoots A coupling at the B-selected setting (F650). The closer T581 variant still misses B singletons and word-pair information and again fails A at the same setting (F658). The junction chart was selected using Voynich A, so that side is not fully held out (F639). The best two-scribe pair met only 2 of 27 unfitted trait-section rows (F687). The model is a useful generator of hypotheses, not an established historical description.

### Evidence for meaningless generated text

- Timm's self-citation mechanism reproduces the vertical echo and line-final form, two traits that distinguish the manuscript from ordinary language panels (F455). It also composes lines rather than pouring a finished stream, as the manuscript does (F494, F504).
- Published gibberish tests do not separate the manuscript from Timm/Schinner text (F741). A mechanism without a message can therefore reproduce properties that look linguistic to those tests.
- The strongest verbose fit is nearly independent of plaintext (F614). If the observed scorecard mainly measures tables, pen habits, and spelling reuse, it cannot tell us whether a source text existed.
- The same production habits that explain the junction and line openings can operate without consulting plaintext. STRUCTURE explicitly makes this concession.

But no-message models do not explain everything. Timm does not produce the directed opening pairs in its own lines (F773). The current cipher scribes also fail the opening tie (F687, F742, F777). Timm does not reproduce the small B cross-page three-word excess (F886). These misses rule out particular generators, not meaningless production in general. Conversely, a new generator that fits more traits would still not prove absence of meaning.

## The single most promising route to a reading

**Use an external, independently motivated name alignment to fix verbose units, then require one frozen key to read untouched running text.** The label cribs must determine group-to-letter assignments and bootstrap segmentation. They must not merely add another flexible score to maximize.

This is the route in `plan.md`: T580-style groups and third-unit words, exact plant/star name candidates, both transcriptions, a folio holdout, planted Pliny controls, within-page shuffles, and all archived Timm texts. No part of that solve has run.

The holdout is clean of plaintext fitting, not of glyph-group structure. T580's group inventory and chart were built from the whole Voynich text, including holdout pages, and the chart was selected on A (F639). Every result must state this limitation.

It is the best remaining route because it attacks the measured bottleneck. True units make T580 readable at 0.990; blind units yield 0.132 (F666). Recovery falls off a cliff unless roughly 88% of word tokens are split correctly (F728). Allowing the letter model to rechoose splits made T580 worse, while improving clean Naibbe text (F675). Removing individual T580 habits did not rescue blind solving (F719). More annealing is not the missing ingredient.

Earlier attempts failed for distinct reasons:

1. **Wrong cipher family.** Ordinary period systems raise entropy where the manuscript lowers it (F229).
2. **Wrong units.** Blind segmentation fails on the more realistic verbose cipher even when the letter solver works with true units (F666, F728).
3. **Wrong or weak crib locations.** Herbal page heads lack the predicted recurrence, star fits do not replicate strongly enough, and f116v phrases lose to shuffled controls (F380, F407, F422).
4. **Circular evidence.** Wrongly split controls can make the objective prefer wrong letters; pinned-key checks assign the fault differently by cipher (F722, F731). Surface fits also transfer across plaintexts (F614).
5. **Insufficient discrimination.** Some negative controls generate the same apparent signals, and some published language/gibberish measures cannot separate them (F455, F741). Other runs were underpowered or had failed controls; those are not negative evidence about a plaintext.

This route is promising only relative to those alternatives. Its main weakness is the absence of a validated external name. Plant comments are later editorial guesses, and astrolabe names offer many flexible matches. Exact alignment and frozen candidates reduce researcher freedom but cannot make an uncertain identification independent. A null result may therefore mean wrong names, wrong cipher, or no message.

## What any reading must explain

A reading cannot consist of plausible isolated nouns. It must produce grammatical running text on pages untouched by fitting and account for the production facts below. A key that decodes letters but contradicts these facts is not a reading of this manuscript.

### Word and junction mechanics

- The low conditional entropy, restricted closing units, and rigid end lock must follow from the key and grouping rules (F229, F426).
- The previous ending must bias the next opening, including same-glyph avoidance, without imposing ordinary grammatical agreement between neighboring endings (F325, F831).
- The junction must stop at line breaks and drawing gaps, while word choice can continue across them. Whole written words must remain intact at line ends (F337, F428, F500).
- Labels and paragraph words must share the same closing mechanism rather than requiring an unrelated label code (F433).
- The explanation must survive reasonable transcription choices. Joining doubtful spaces weakens but does not erase the junction (F850). Bracket alternatives affect a small share of all words but a larger share of some label and B-window inputs (F897).

### Line openings and restarts

- Seven directed opening pairs must appear between adjacent running-text lines, across hands and transcriptions (F740, F760, F837). They do not form longer deterministic chains (F757).
- The habit belongs to the start of a run, not to the physical left margin. Restarts after plant stems pair with restarts above, not with the line opener or the word before the stem (F811, F814). IT2a used its own gap marks for these replications (F890).
- It is not a generic vertical relation. Mid-line words, second words, line-final words, and ring/circle starts do not show the same pattern (F796, F851, F862, F825).
- The reading must explain the y/t/ch line-start distribution and the ch/sh lead-in at running starts. Current cipher scribes do not produce the opening tie merely by choosing line openers or avoiding the glyph above (F742, F777, F868, F870).

### Lines, paragraphs, and page layout

- Lines were fitted during writing or copied line-for-line from such a layout, not filled greedily from a finished stream (F494, F503). Paragraphs almost never end on a lone word (F504).
- B continuing lines end on short words; a margin-respelling habit can reproduce this in a generator, but that habit is not independently established (F758, F775, F781, F782).
- Paragraph-final words are longer, display lines have their own register, and line-final `m` behaves as a positional form. These require mechanisms, not post hoc relabeling of whichever plaintext letters happen to occur there (F779, F805).
- A and B need not have one scribe setting. The current models repeatedly fit B better than A, and the best joint description uses different desks or habits (F650, F658, F668).
- Vocabulary drift, singleton structure, near-repeats, cross-page recurrence, and partner-leaf sharing must survive on held-out pages. Current cipher scribes still fail important parts of this list (F687, F702, F884).

The hardest requirement is joint explanation. Fitting a trait by adding a purpose-built habit is not enough. The same frozen key, segmentation, and pen rules must produce the language and the layout behavior together.

## What has not been tried, and what would prove this route wrong

The exact T815 combination has not been tried: **external name cribs, frozen T580 third-unit groups, exact group/name alignment, alternating constrained segmentation, and a committed running-language holdout test**. Earlier blind Naibbe tests did not cover this family or supply these anchors. Earlier star and phrase tests used different cipher systems (F407, F422, F650).

The meaningful comparison is not “best Voynich score versus zero.” It is **known-plaintext cipher, real manuscript, shuffled manuscript, and message-free generator under the same candidate generation, budget, and scoring**. The control must prove that the method can recover the claimed system and that meaningless text cannot obtain a reading-quality result.

The decision boundaries in `plan.md` give distinct failures:

- **System-incompatible:** Pliny enciphered by the claimed mechanism misses the predeclared entropy or word-length gates. The proposed cipher is wrong for the manuscript's statistics.
- **Control-failed method:** the pipeline cannot recover planted Pliny, or Timm/shuffled text produces a false reading. This invalidates the method, not every possible message hypothesis.
- **Insufficient evidence:** too few legal independent cribs align. No key or manuscript conclusion follows.
- **Refuted for this exact system and crib set:** the real holdout fails against the negative families under the frozen key. This does not exclude other languages, group inventories, or names.
- **Quantitative candidate only:** the output beats controls but lacks independent grammatical review. It is still not an established reading.
- **Reading:** both transcriptions yield coherent running language on untouched folios with the same frozen rules, outperform every negative family, and convince a blind independent reader.

Even a successful decode would then need to predict the line, junction, opening, and layout habits rather than merely coexist with them. Failure to explain those would be evidence that the supposed key is another overfit.

If T815 cannot obtain valid cribs, fails its compatibility gate, or cannot pass its planted control, I would not recommend another language sweep or a larger anneal. The defensible next evidence would be an independent aligned gloss or plaintext, direct image measurements that settle unit boundaries, or a new discriminating prediction. Without one of those, the archive supports continued study of the writing mechanism, not a claim that decoding is presently feasible.

## Sources and limits

This assessment uses the whole `STRUCTURE.md`, findings F748–F897, and older findings cited by STRUCTURE and quoted above. It also uses `voynich-research/docs/BILAN.md`, `voynich-research/DECOUVERTES.md`, and `voynich-research/docs/PISTES.md`. Their repeated stop recommendation is treated as a conclusion from prior calibrated failures, not as a prohibition on this analysis.

Many structural results are exploratory, transcription-dependent, or underpowered; the cited qualifications matter. Multiple transcriptions are not independent witnesses to the parchment, and a generator fitted to the manuscript is not an independent model of its origin. No Voynich decoding, control generation, or solver run was performed for this analysis.
