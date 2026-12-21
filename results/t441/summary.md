# T441 summary: a newly made writing system or language?

Branch `runs/i59-t441`, archive revision 816e49d8. Sources and download hashes are in [research.md](research.md).

None of the tests here favors a newly made language over a cipher. Two of the three ways one maker could have built the text are refuted as the source of the Voynich's word-end lock:

- A new script for a spoken language: no designed script reaches the lock with a word-sized vocabulary (T441a).
- Invented roots inside a natural grammar: Lingua Ignota roots in Latin or German keep the natural lock (T441c, T441c2). So does the one invented language of the period with running text, Dee and Kelley's Enochian (T441e).

The third way is Friedman's a priori class code. It could not be tested by topic: two topic measures failed their controls (T441b, T441b3). One exploratory measure goes against it in A only (T441b2).

## What the literature says

- Friedman's 1959 anagram resolves to "The Voynich MSS was an early attempt to construct an artificial or universal language of the a priori type" ([Hermes 2022](https://ceur-ws.org/Vol-3313/paper7.pdf), p. 3). In 1944 he told the First Study Group that Wilkins' language had word beginnings, endings, letter counts and word lengths "comparable" to the Voynich's. No tabulations survive ([D'Imperio 1978](https://archive.org/details/DTIC_ADA070618), §6.1).
- Tiltman wrote that the author might have been "driven to spell out the ends of words in order to express the accidence of an inflected language". He judged Wilkins' and Dalgarno's systems "much too systematic" and saw "a cumbersome mixture of different kinds of substitution". He pointed to Cave Beck's 1657 dictionary code: about 4,000 words numbered alphabetically, with R, Q and S as grammatical letters ([Tiltman 1967](https://web.archive.org/web/20111018025101/https://www.nsa.gov/public_info/_files/tech_journals/Voynich_Manuscript_Mysterious.pdf), pp. 8–10).
- D'Imperio's own best guess was a small Latin glossary code: roots of one to three symbols (a code-book place or a subject class), endings for grammatical forms, variants and nulls ([D'Imperio 1978](https://archive.org/details/DTIC_ADA070618), §7, §9.3).
- Bowern & Lindemann: the known pre-modern conlangs (Balaibalan, Lingua Ignota, Enochian) embed "made-up roots in the morphology and syntax of natural languages". A Voynich conlang should therefore be natural in morphology and odd in its roots ([Bowern & Lindemann 2021](https://alumniacademy.yale.edu/sites/default/files/2021-07/The%20Linguistics%20of%20the%20Voynich%20Manuscript.pdf), §1.2).
- Hermes shows that Trithemius' *Polygraphia* III (1506), a table cipher that looks like an artificial language, comes close to Voynich statistics ([Hermes 2022](https://ceur-ws.org/Vol-3313/paper7.pdf)). It writes one table word per letter, so this log's T345 and T347/T349 already cover it.

## Tests

| Test | Question | Controls | ZL | IT2a | Verdict | Commit |
|---|---|---|---|---|---|---|
| T441a | Does a designed script for a spoken language (Hangul, Cherokee, Vietnamese syllables, Esperanto, Coptic, Armenian) reach the end lock with a word-sized vocabulary? | pass: positional final jamo raise the lock +.192 (blocks) and +.072 (words), bar +.03 | V .774, T 2,537; none reaches | V .774, T 2,681; none reaches | **none reaches** | 6fab130, 7641931 |
| T441b | Do words sharing their first core symbols share pages, as in a class code (genus first)? | **FAIL**: Roget-coded KJV D −.003 to +.025, inside the natural −.026 to +.029 | not scored | not scored | **control-failed** | 6a2901c |
| T441b3 | Same, pooled: does the core's first symbol keep the word's page information? | **FAIL**: a Roget genus keeps .09–.17 of the page information, a final species digit .06–.11; natural D −.96 to +.49 (Naibbe up to +6.97) | not scored | not scored | **control-failed** | 0cefb73 |
| T441b2 (exploratory) | Can a synonym-merging class code make the Voynich's local word reuse? | pass: Timm 1.11 > natural max 1.05 at A | A 1.16, B 1.73 | A 1.21, B 1.43 | **beyond a class code** (code max A 1.00, B 1.26); B is inside the natural spread (up to 1.97) | f4d2117, dee3de5 |
| T441c | Do invented roots in a natural grammar split common and rare words apart? | **FAIL**: Lingua Ignota Latin and German S .022–.038, inside the natural .008–.064 | not scored | not scored | **control-failed** | fc2ba41 |
| T441c (second rule) | Can invented roots in a natural grammar make the end lock? | the same texts | V .777 (T402) | | **no**: MF .36–.42 | fc2ba41 |
| T441c2 (descriptive) | Does one medieval coiner's habit lock word ends? | pass: Hildegard's Latin and German glosses are within .10 of their Bible types | label types .547, text types .614 | label types .539, text types .614 | **falls short**: Lingua Ignota .344, its Latin glosses .334 | 52b7e1a, f59a3db |
| T441e | Does Enochian running text (Keys 1–19, 1,194 words) lock word ends? | pass: final-s lift +.088 at this size (bar +.03); English .462 vs .419 | V .777 (T402) | | **falls short**: MF .324, type level .243 (Voynich label types .539–.547) | 7a9f140, 9c0f409 |
| T441d | Do the content words ignore Zipf's law of abbreviation, as made vocabularies should? | **FAIL** at A: class code −.245 and Lingua Ignota Latin −.254 fall below the natural max −.180 | not scored | not scored | **control-failed** | b758f33 |

V is the end lock (T402's MF). T is the distinct units per 10,000 tokens. The graph is [t441a.svg](t441a.svg).

## What each mechanism predicts and whether the Voynich fits

| Mechanism | What it predicts that a cipher of a written language does not | Voynich | Evidence |
|---|---|---|---|
| 1. A priori class code (Wilkins, Dalgarno; Friedman) | Words sharing a first core symbol share a class, so they share subject matter. Synonyms merge into one code. Fixed slots. | **untestable by topic** at this size. In A, local reuse exceeds what a merging code gives (exploratory). Rigid slots fit, but they also fit Timm and Naibbe (T389, T402). | T441b, T441b3 control-failed; T441b2 |
| 1b. Dictionary code with grammatical letters (Beck; D'Imperio, Tiltman's lean) | Roots of 1–3 symbols; endings follow the source grammar, so the root fixes about half its ending, as in Latin | **does not fit**: the body fixes only a sixth to a fifth of its closer (natural .43–.50) | T419b (prior). Any root code that keeps the source's endings inherits the source's paradigms. This is my inference, not run here. |
| 2. New script for a spoken language (Mesrop, Sejong, Sequoyah, missionaries) | Natural-language word statistics in a regular script. Slot scripts may give final signs their own forms. | **does not fit**: the only text that reaches the end lock is Korean written as syllable blocks, with 510 units per 10k tokens (Voynich 2,537–3,026). Cherokee .537. | T441a; T402 (79 alphabets); F052 and T042 (syllables fail on repeats and length) |
| 3. Invented roots in a natural grammar (Lingua Ignota, Balaibalan) | Natural endings and function words, odd roots (Bowern & Lindemann) | **does not fit**: the Voynich's oddest traits are in its endings (end lock .78–.81 against at most .58 in 79 languages; free closers). Invented roots leave the lock natural (.36–.42), and Enochian running text sits at .324. | T441c second rule, T441c2, T441e; items 10 and T419b (prior) |

Against the two competing mechanisms: a cipher of a natural written language is already excluded for ordinary period methods (T229, T402). Timm's generator shares the rigid slots (end lock .710) and the local reuse (A 1.11). None of the T441 tests separates a made language from that generator.

## Corrections and caveats for the log

1. **F055 (T062) understated the natural spread.** It took one 30k-word stretch per language. Across five stretches, Bible ratios on 280-token pages reach 1.97 (Finnish) and 1.59 (Latin), so Voynich B (1.43–1.73) is inside the natural spread. Only A, on 100-token pages, stays above every natural stretch: 1.16 and 1.21 against a maximum of 1.05, and above Timm's 1.11 (T441b2).
2. **T402's panel held no non-alphabetic script.** T441a fills that gap, and the verdict is unchanged: nothing reaches the lock with a word-sized vocabulary. Korean blocks with Unicode's separate final jamo reach .831. That shows positional sign forms can make the lock, at the cost of a syllable-sized vocabulary.
3. **T395's "a number's digits" refutation was tested only against independent synthetic columns.** A real dictionary code of real text, such as Beck's, gets column ties from word frequency. T441 did not test this, so it is listed under open leads.
4. The GitHub Lingua Ignota JSON (713 entries) disagrees with the 1895 edition in places, for example entry 5. T441 parses the edition's OCR instead: 621–624 words of about 1,011.

## Open leads

- **Enochian beyond the end lock.** At 1,194 words its local reuse and junction are underpowered here. A longer Enochian text (Dee's 48 Claves with the Aethyr calls) would allow T062's ratio.
- **Wilkins' *Essay* (1668)** prints the Lord's Prayer and Creed in the philosophical language. That is too short for the token measures, but enough for type-level structure.
- **A Beck-style dictionary code against T395's slot ties** (caveat 3).
- **A powered class-code test** needs a larger topic contrast than pages. Voynich sections are confounded with hands and with A/B, or the test needs a crib.
- **The law of abbreviation** (T441d) would not separate a made vocabulary from Naibbe (−.11 to −.14) or Timm (−.17) even with passing controls. Look for a measure that splits them.

## Files

- Literature and downloads: `results/t441/research.md`
- T441a: `scripts/t441a_designed_scripts.py`, `results/t441/t441a_controls.md`, `results/t441/t441a.md`, graph `scripts/t441a_plot.py`, `results/t441/t441a.svg`
- T441b: `scripts/t441b_taxonomy.py`, `results/t441/t441b_controls.md`
- T441b2: `scripts/t441b2_code_bunching.py`, `results/t441/t441b2_controls.md`, `results/t441/t441b2.md`
- T441b3: `scripts/t441b3_class_pooled.py`, `results/t441/t441b3_controls.md`
- T441c: `scripts/t441c_invented_roots.py`, `results/t441/t441c_controls.md`
- T441c2: `scripts/t441c2_coiner_types.py`, `results/t441/t441c2_controls.md`, `results/t441/t441c2.md`
- T441d: `scripts/t441d_brevity.py`, `results/t441/t441d_controls.md`
- T441e: `scripts/t441e_enochian.py`, `results/t441/t441e_controls.md`, `results/t441/t441e.md`
