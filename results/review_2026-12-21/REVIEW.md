# Audit of the user's ideas, 2026-12-18 to 2026-12-21

Sources: the 278 prompts, tasks.csv (464 tasks), findings.csv (538), STRUCTURE.md, scripts and results at 389a051. Running and queued tasks (T440, T447, T449-T464) were not graded. Cost figures are estimates.

## Grades

| Grade | Ideas |
|---|---:|
| fair | 51 |
| weak | 26 |
| missed | 1 |
| dropped | 3 |
| total | 81 |

"Fair" means the version tested matches what was asked, within the design stated in the row. It does not mean the idea is closed.

## Ideas

| # | date | user's idea | what it meant | tasks / findings | grade | gap |
|---:|---|---|---|---|---|---|
| 1 | 12-18 | "is it latin" | The plaintext is Latin under some cipher | T001, T229, T347-T351, T423-T446 | fair | Latin excluded only per tested design. See the repeat-screen caveat (check 1) |
| 2 | 12-18 | "is it a hex code?" | 16 signs encode numbers or letters | scratchpad glyphs.py, no task | fair | Exploratory run with a hex control. Not logged; script only in /private/tmp |
| 3 | 12-18 | "connection to pyhtagoras?" | Number mysticism: tetractys in diagrams, letter values | none | dropped | Two tests were proposed, never run and never filed |
| 4 | 12-18 | "maybe base 60?" | Astronomers' sexagesimal tables | base60.py, no task; T040, T041 | fair | Three real tables as controls, exploratory. Not logged |
| 5 | 12-18 | "perhaps the spaces have no meaning" | The scribe ran text on and cut it arbitrarily | T066, T067, T071, T152, T367, T404 | fair |  |
| 6 | 12-18 | "mod of some number ... rolled over"; "i still like my mod idea" | Base sign = remainder, marks = rollovers; index = q*m+r | T002 | weak | Stage-1 and word-sum controls failed and are not logged. Improvements (marks read from images, medieval herbal plaintext, a row per word part, key per section) never run. Old solver, no rerun. Scripts not in the repo |
| 7 | 12-18 | "could it also be greek" | Greek letter numerals | T002, T040 | fair |  |
| 8 | 12-18 | "mod 6 ... or mod 7" | Modulus 6 or 7; later m 2-9 | T002 | fair | m-scan controls found m=5 blind |
| 9 | 12-18 | "combination of features of scripts" | Abugida: consonant sign plus vowel mark is one syllable | T002 variants only | dropped | The reply named the abugida as untested; no task followed |
| 10 | 12-18 | "running cypher or hash" | Running key or hash hides the text | scratchpad table, no task; T243 | fair | Fingerprint argument (H2 4.2-4.4 vs 2.1). Running total mod m was listed untested and stayed so |
| 11 | 12-18 | "fold the chracater" | Mirrored or folded layout reveals a pattern | fold.py, no task | weak | Page fold inconclusive (plant missed). Never strengthened |
| 12 | 12-18 | "marks are a multiplier" / "simple subtraction" | Arithmetic on marks | T002 (by argument), marks_bound.py | weak | Subtraction was never run as a key; only an entropy bound |
| 13 | 12-18 | "each group is a number ... split into alphabet" | One word = one number = letter index (sum of sign values) | word_numbers.py (positional digits), wordsum.py | weak | Positional digits tested. Sum-of-values control failed (search), never retried with the Rust solver, not logged |
| 14 | 12-18 | "coordinates on the earth" | Gazetteer: degrees per place | coords.py, T040, T041; archive S78 | fair |  |
| 15 | 12-18 | "brute foring it ... different data types" | Text is some other genre | T001, T003 | weak | Repeat screen assumes homophones can only lower repeats. A recent-spelling reuse habit breaks that (check 1) |
| 16 | 12-18 | "what if it is a song" / "melody is what i meant" | Glyphs or words are notes | T003-T006, T028-T042, T095-T146 | fair | Extensive. Glyph=note and word=unit both tested. Known-chant search covers Gregorian plainchant at note level only |
| 17 | 12-18 | "absense of marks means somehting" | Unmarked word is recited on one pitch | T010 | weak | Control failed; no second design |
| 18 | 12-18 | "pitch ... needs to be normalized" | Octave-normalized or sorted pitch | T011 | fair |  |
| 19 | 12-18 | "marks are time" | i/e lengthen a note | T013 (renderings) | weak | Marked done with a descriptive finding only: no rule, no control |
| 20 | 12-18 | "some letters could be modifiers" | Marks modify a base letter | T017, T018, T383 | fair | Descriptive for i and h; later test of plume and loop |
| 21 | 12-18 | "21 unique ... that's all they had" | One sign per letter of an alphabet | T019, T020, T229, T351 | fair |  |
| 22 | 12-18 | "musical groups of notes" | Glyph or word = neume or figure | T021, T022, T036 | fair |  |
| 23 | 12-18 | "the 15th century idea" (tablature, chords) | German organ tablature | T009, T023-T025, T105 | fair |  |
| 24 | 12-18 | "compare it to known medolies ... chants" | A known chant is in the text | T028, T033, T149 | fair | Positive control 78% |
| 25 | 12-18 | "combination of two hymns" | Motet: each word holds two voices | T035, T132-T135 | fair |  |
| 26 | 12-18 | "do u have any ideas" / "try them" | Numeral slots, tallies, A/B alignment | T040, T043, T044, T046 | fair |  |
| 27 | 12-18 | "pictures ... words in the chant?" | Chant words match the drawings | T039 | fair | Placebo topics added after the fact and then adopted |
| 28 | 12-18 | "most likely be the word for Lord"; "turn 4-12 decypher it" | Lyric crib on one word | T147-T151 | fair |  |
| 29 | 12-18 | "has anybody investigated if the spaces are off by 1?" | Word breaks sit one glyph off | T152 | fair |  |
| 30 | 12-18 | "odd spellings are key" | Rare spellings are names or markers that open the code | T153-T155, T190, T195, T252, T373, T385 | weak | Name test control failed; no replacement test treats clean odd words as cribs or codebook entries. T464 queued covers labels only |
| 31 | 12-18 | "tall letters ... words like the beginning of a midevil book" | Decorated initials on ordinary words | T154, T157-T162 | fair |  |
| 32 | 12-18 | "what can we do with our candidate ... hone it" | Junction plus stem code word | T215-T228 | fair |  |
| 33 | 12-19 | "cryptography methods of the time" | Period ciphers match the distributions | T229, T230 | fair | One glyph per cipher symbol assumed |
| 34 | 12-19 | "what human process"; "try your nibble idea" (Naibbe) | Verbose dice-and-table cipher | T230-T231, T234-T235, T415-T446 | fair |  |
| 35 | 12-19 | "window of alphabetic characters that shifts"; page offset | Table window slides as he writes | T233-T235, T254-T255, T264 | fair |  |
| 36 | 12-19 | "at the boundary where a new char is introduced" | New forms mark a key change | T236, T237 | fair | T236 controls failed; T237 passed |
| 37 | 12-19 | "shuffle filter ... next word is reversed" | Every other word reversed | T238 | fair | Control weak, but q never word-final excludes it |
| 38 | 12-19 | "numerical starting point for each word" | Previous word sets an offset (autokey) | T239, T347 ak designs | weak | T239 control failed; all 32 shifted-table controls failed (T347, T349). Never readable, never retried with the faster solver |
| 39 | 12-19 | "recreate our own based on any text" | Build a generator that matches | T209-T214, T241-T251, T272-T290, T335 | fair |  |
| 40 | 12-19 | "real word is the difference between each letter" | Running-sum code | T243 | fair | Statistic does not depend on glyph order |
| 41 | 12-19 | "sort all the words alphabetically" | Look for families | T245 | fair | Exploratory by design |
| 42 | 12-19 | "similar to a huffman tree" | Shared code beginnings | T247 | fair | Tests prefix-freeness and length vs frequency |
| 43 | 12-19 | "packing of rare words seems like normalization" | Model gap is reading noise | T251, T252 | fair |  |
| 44 | 12-19 | "patterns ... different on each page" | Per-page key or habit | T253, T279 | fair |  |
| 45 | 12-19 | "content based hash like a gear hash" | Content triggers a change | T256-T263 | fair | After control repairs (T262, T263) |
| 46 | 12-19 | "drift must be larger than we expect?" | Window moves more | T264-T265 | fair |  |
| 47 | 12-19 | "not thinking like a 15th century scribe"; "research scribes" | Sheets, copying, sittings | T282-T306 | fair |  |
| 48 | 12-19 | "words in the margins" | Catchwords, margin text, key columns as cribs | T294, T316-T319, T382, T393 | weak | Single-glyph columns (f49v, f66r, f76r) and f57v ring never used as a key by us. Archive S100 and phases 41-42 touch them |
| 49 | 12-19 | "toss around scribe ideas ... hide secret knowledge" | Twelve hiding practices | T295, T296, T316, T386, T441 | weak | Never run: a key per sheet, syllable table as a design, initials of a phrase, memory-crutch text |
| 50 | 12-19 | "cylinder cypher" | Disks with glyph groups | T307-T309, T395 | fair | Word-sized entries; controls repaired in T308 (exploratory) |
| 51 | 12-19 | "cross-shaped Jesus cypher" | Grid poem or cross-shaped key | T307b | weak | Only line-length evenness for a letter grid. The reply asked which cross was meant; no answer and no further test |
| 52 | 12-20 | "oddities ... last letter = next start; lines don't start the same" | Find more rules | T325, T327 | fair |  |
| 53 | 12-20 | "check if opening glpyh changes the line" | Line-first glyph selects an alphabet | T296-T298, T302, T326 | fair | Planted key z 39 |
| 54 | 12-20 | "use these oddities ... cryptographic structure" | Cipher built on the rules | T331-T336 | fair |  |
| 55 | 12-20 | "deliberate nulls" | Meaningless words or glyphs | T337-T340 | weak | Most formal verdicts control-failed; A lacks power; T341 dropped. T462 queued |
| 56 | 12-20 | "build a cipher table ... encoding with it" | Demonstration | T344 | fair |  |
| 57 | 12-20 | "multiple tables ... start at a different index" | Next table for each letter, shifted strips | T345 | weak | Strip was whole Voynich words, one per letter, premise check with no control. Glyph-group tables in turn never tested |
| 58 | 12-20 | "cypher tables for multiple languages" | Decode per language | T346-T349 | fair | One word = one letter |
| 59 | 12-20 | "ton of varying tables with the prev word idea" | Previous end picks the table; brute force | T347, T349 (ak) | weak | 0 of 32 controls readable, so the idea was never tested |
| 60 | 12-20 | "one letter per letter or per few letters" | Glyph or glyph-group = letter | T350, T351, T381, T399, T400 | weak | T415 later showed this segmenter cannot read a verbose cipher. T381, T399, T400 were not rerun with the T423 segmenter |
| 61 | 12-20 | "multiple letter code idea" (asked twice) | A word carries two or more letters | T352-T354, T361, T362-T372, T420-T446 | weak | Naibbe-like halves tested well. Free letter pairs and mixed length: controls failed (max 17%). More than two units per word only via the blind T351 segmenter |
| 62 | 12-20 | "minimum letters for a word" | Short words = one letter, long = two | T361 | weak | Control failed |
| 63 | 12-20 | "try religious words too" | Invocations as cribs | T363, T365 | weak | Crib placement only under the square table, already refuted in 12 languages by free search |
| 64 | 12-20 | "make that same structure another way" | Both word ends bend as one joined pair | T374 | dropped | The reply said this pointed to a joined-ends generator. None was built |
| 65 | 12-21 | "characters switched or swaped in the key ... multiple codes per key" | Variants, swaps, shared signs in the table | T378, T381 (k/t), T382 (f116v only) | weak | Swaps allowed only for f116v cribs, whose control failed. Homophones are solved; one sign with two values never |
| 66 | 12-21 | "marks above the characters" | Diacritic rules | T383 | fair | Hand and abbreviation parts control-failed |
| 67 | 12-21 | "other things a scribe might have done"; "inside the scribes' head" | Pharmacist, astrologer, verse, f116v, star names | T382, T385-T387, T390 | weak | Jar labels, code names, run-on verse, f116v: control failed. Star names undecided. Stars under ZL p .0125 not followed up |
| 68 | 12-21 | "vowel and constant placement"; match languages | Template match to common words | T391, T392, T394 | fair | Undecided; homophones break the test |
| 69 | 12-21 | "vowels 1-to-1 but consinants are not" | Fast reduced table | T394 | weak | Merged and homophonic consonants only. Consonants written as two glyphs (verbose) not tested |
| 70 | 12-21 | "advanced substitution ... historically?" | Period methods | T229, T007 | fair | Answered from earlier runs |
| 71 | 12-21 | "letters are backwards" / "order of steps" | Reverse then encipher, or encipher then mirror | T398-T400, T335 | weak | Uses the T351 segmenter (blind, T415); no direction-specific positive control |
| 72 | 12-21 | "vowel heavy, what could cause"; "all possible causes of y/n" | Cause of the word-end lock | T401, T402 | fair | T401 control failed, T402 decisive against natural spelling |
| 73 | 12-21 | "dyslexic person" | Swaps and mirrored letters | T403 | fair | Only adjacent swaps scored |
| 74 | 12-21 | "convert the glyphs to phonetic sounds" | Read aloud as some language | T411 | fair | One frequency key per language |
| 75 | 12-21 | "a group of mirrors" | Mirror writing or mirrored letter forms | T400 (by argument) | weak | No new test; mirrored pairs as interchangeable signs left open |
| 76 | 12-21 | "castled like in chess" | Vowels to the middle, consonants out | T424 | fair |  |
| 77 | 12-21 | "rules of chess" | Fixed in-word moves | T426 | fair | Exploratory; context-dependent moves open |
| 78 | 12-21 | "short and long pronunctations" / "you didnt try ... same length" | A sign has a long or short value | T438, T443 | weak | Doubling and two-beat rhythm tested (mild plant missed). The reading where a sign stands for one or two letters was never tried |
| 79 | 12-21 | "new writing lang / proto lang" | A priori or new script | T441 | weak | Class-code part control failed; untested |
| 80 | 12-21 | "a spell book of magic" (sent three times) | Plaintext is charms and conjurations | none (T008 earlier) | missed | The reply went to abbreviated Latin and never addressed it. No task in T449-T464. T008 tested only nonsense names |
| 81 | 12-21 | "any other ideas" / "try it all" | Stroke classes, padding, Hebrew, label counts | T430-T433, T435 | fair |  |

## Top 10 follow-ups

Ranked by plausibility as a 15th-century method times cheapness. The ranking is judgment, not measurement. followups.csv holds these and five more.

### 1. Test the spell-book plaintext

- Hypothesis: The scribe copies a Latin book of conjurations and charms, with name litanies and repeated formulas, and enciphers it.
- Rule: Score a real Latin conjuration text with the T448 trait harness plus lag1/lag2 repeat ratios and same-glyph junction z. Supported if it misses at least 2 fewer traits than Pliny in both A and B; refuted if not fewer. If supported, rerun the T423 solver with its letter model.
- Control: A second conjuration text must agree with the first within the harness floor; Pliny and the Bible are negatives.
- Data: Needs a public-domain Latin text (Clavicula, Latin Picatrix or charm collection; check license). dl/magic/juratus.htm is Middle English and unusable.
- Cost: 3-4 h, 1 process.

### 2. Rerun positional-form, backwards and mirrored decodes with the word-halves segmenter

- Hypothesis: The scribe changed letter shapes by position or wrote words backwards after a verbose table.
- Rule: T423 rule (share >= .5 with .2 lead, >= 8 solvable languages) on m->r, k/t merged, words reversed, glyphs mirrored. Refuted per variant if none.
- Control: Naibbe with the same transform planted must be read at >= .6 once undone, and not without undoing.
- Data: ZL3b, Naibbe tables, scripts t381, t423.
- Cost: about 2 h per variant on the 14-core mini (estimate).

### 3. Signs that stand for two letters (long and short values)

- Hypothesis: Some signs or units are said long: they stand for a letter pair or an ending, the rest for one letter, which would even out word lengths.
- Rule: Add the 20 commonest bigrams and endings to the letter model alphabet and solve the T423 units. Candidate if share >= .5 with .2 lead; refuted if none with >= 8 solvable languages.
- Control: Latin written with those 20 signs and then word-halves coded must be read at >= .6.
- Data: ZL3b, Bibles, Pliny, t423, Rust solver (larger alphabet).
- Cost: half a day including code (estimate).

### 4. Redo the repeat screen with a reuse-your-last-spelling habit

- Hypothesis: He has several signs for a unit and tends to write the one he used last.
- Rule: Fit k, p and window on Voynich A, score on B: lag 1-10 ratios within 15% and types per 10k within 25%. List surviving language x scheme pairs; refuted if none. Correct the STRUCTURE row either way.
- Control: A Latin text made with known k, p, window must survive and its wrong-scheme versions must not.
- Data: 108 Bibles, repeat_screen.py, results/review_2026-12-21/x1.
- Cost: under 1 h, 1 process.

### 5. Glyph-group tables used in turn

- Hypothesis: He has n tables of word halves, the same strip started at different places, and takes the next table for each unit, restarting at each line or paragraph.
- Rule: Index of coincidence of T423 units at i mod n for n 2-26, restart per line, paragraph and page, against within-paragraph shuffles. Supported if z > 4 at the same n in A and B.
- Control: Naibbe re-enciphered with n offset tables is detected at >= 90% for n 2, 3, 6, 13.
- Data: ZL3b, t423 segmenter, Naibbe tables.
- Cost: 1 h, 1 process.

### 6. Variant and shared signs in the key

- Hypothesis: The table allows two shapes for one letter, or one shape serves two letters.
- Rule: Merge the top free-variant pairs (k/t, l/r, ch/sh, a/o) singly and together, and add a solver mode with two values for up to 4 units chosen by context. T423 rule.
- Control: Naibbe with 4 units split into variants, and 4 pairs of letters sharing a unit, must be read at >= .6.
- Data: ZL3b, t378, t423, Rust solver change.
- Cost: half a day (estimate).

### 7. Make previous-word tables readable, then test them

- Hypothesis: The last glyph he wrote tells him which table to use next.
- Rule: Rerun the ak controls (0 of 32 passed) at 16M moves and two start types. Score the Voynich only if >= 8 languages pass; T347 rule. Fold into T462 if preferred.
- Control: T347 ak controls, >= 60% letters.
- Data: t347_design_sweep.py, Rust solver.
- Cost: several machine hours (estimate).

### 8. Religious and formula cribs under the word-halves model

- Hypothesis: He opens a book or section with In nomine Domini amen and closes with Deo gratias.
- Rule: T363 rule (crib z >= 3.5 over 30 decoy places) with T423 units in place of the square table.
- Control: Invocation planted in Naibbe-coded Latin found in >= 7 of 9, scrambled in <= 1.
- Data: ZL3b, t363, t423.
- Cost: 2-3 h on a runner (estimate).

### 9. Use the key-like pages as a table order

- Hypothesis: The f57v ring and the f49v, f66r, f76r columns list the order he steps through.
- Rule: Under that order, the offset between consecutive words' first glyphs has lower entropy than under 1,000 random orders (p < .001) in A and B. Read archive S100 and phases 41-42 first.
- Control: A chained offset planted on a random order is found among the 1,000.
- Data: ZL3b loci for those pages.
- Cost: 1 h, 1 process.

### 10. One key per sheet

- Hypothesis: Each loose sheet was written with its own setting of the table.
- Rule: Best glyph re-keying between sheets of the same hand and section (T386 method) recovers more overlap than between halves of one sheet by a margin fixed on the control; refuted if not.
- Control: Planted per-sheet re-keying recovered in >= 90% of sheets.
- Data: ZL3b page headers, t386.
- Cost: 1-2 h, 1 process.

## Checks of "fair" grades and verdicts

Twenty tasks were read against their script, and the result file or finding.

| # | Task | Checked | Result |
|---:|---|---|---|
| 1 | T001 repeat screen | script, result, new run x1 | **Defect.** The docstring says homophones can only lower repeats. Exploratory x1: with 4-16 spellings per unit and reuse of the recent one, Latin, Italian and German letter and 2-letter-chunk schemes pass the lag1/lag2 bar. "538 of 540 excluded" holds only for spellings chosen independently. Passing the bar is not a fit: lags 3-10 and other traits were not scored |
| 2 | T007 rotating tables | script, result | Matches. Controls found periods 2 and 3. Word level only |
| 3 | T028 known chant | script, result | Matches. Control 78%. One-to-one glyph=note only |
| 4 | T035 two hymns | script | Matches the title; word halves only (alternation is T133/T135) |
| 5 | T152 spaces off by one | script, result | Matches. Uniform shift only |
| 6 | T229 period ciphers | script, result | Matches. One cipher symbol = one glyph |
| 7 | T243 difference code | script, result | Sound; the successor entropy of a running sum does not depend on glyph order |
| 8 | T247 Huffman | script, result | Matches. Space-delimited codes need not be prefix-free, so the length-vs-frequency measure carries more of the verdict than P1 |
| 9 | T316 acrostic | script, result | Finding says the line-start link is "supported". It is later explained as glyph avoidance (T326, T330), not letters |
| 10 | T326 line key | script, result | Matches. Planted key z 39 |
| 11 | T345 tables | script, result | **Narrower than asked** (whole words as strip entries, no control). Regraded weak |
| 12 | T363 religious cribs | script, result | **Tested under a refuted design.** 72% of placements impossible. Regraded weak |
| 13 | T382 f116v | script | Matches its title. Only place swapped glyphs were allowed |
| 14 | T394 vowels fixed | script header, result | Matches for merged and homophonic consonants; verbose consonants absent |
| 15 | T403 dyslexic | script header, result | Scores adjacent swaps; the docstring also names mirrored letters, which are not scored |
| 16 | T411 sounds | script header, finding | Matches. One rank key per language |
| 17 | T424 castling | script header, results | Matches |
| 18 | T438 long vowels | script, finding | Matches its narrower question (doubling) |
| 19 | T443 spoken length | script, result | Matches. The mild plant (s=2, R .938) is missed, so only a strong budget is excluded |
| 20 | T239 chained offset | script | Control failed as logged |

## Basis changed without a rerun

- T415 (12-21) showed the T351 segmenter cannot read a verbose cipher. T381 (cleaned positional forms), T399 (backwards) and T400 (mirrored) rest on it. T423 built a segmenter that does read Naibbe; none of the three was rerun.
- The solver became far faster (T445) and T446 showed failures were search-limited. The 32 previous-word-table controls and the word-sum control were never retried.
- F534 (exploratory) says a solve at 32 restarts is close to luck. The "13 of 16 languages excluded" row rests on single pipeline runs per language on the Voynich, so a miss is weaker evidence than the row reads.

## Defects in the record

1. F001-F041 have an empty result_file. Several have result files in scripts/ (for example repeat_screen_result.md) that are not linked.
2. T002 has script "(earlier session)" and F002 has no numbers or controls. modroll.py, strict.py, scan.py, families.py, round2.py, stage1.py and wordsum.py exist only under /private/tmp and will be lost at a reboot. The same is true of base60.py, spaces.py, glyphs.py and parity.py.
3. The word-sum and stage-1 control failures of the mod idea are in session notes, not in findings.csv.
4. Early user ideas have no task at all: hex, base 60, fold, coordinates, marks arithmetic, word-as-number, running key.
5. T265 and T352 have no script field. T023 says "(inline)", T013 "(sonify timed modes)".
6. T013 is "done" with a descriptive finding and no rule or control.
7. Result paths that do not resolve in the repo: F117 (dl/bassedanse/brussels.html), F132 and F142 (audio/*.m4a), F221 (dl/pliny/SOURCE.md). The dl ones are by design; the audio files are not committed.
8. The T389 "Sworn Book" control is voces.words_of() on the whole web page: CSS, navigation and the editor's English introduction are in the text. It is the only panel text positive for the junction with same-glyph avoidance, and one of the positives for item 7. The panel summary notes it is Middle English but not the page chrome.
9. STRUCTURE.md says "Updated 2026-12-20, through task T361" but holds rows through T448.
10. STRUCTURE's ruled-out row for 108 languages needs the reuse-habit caveat (check 1).
11. F131 ("supported") was overturned by F133, and F319-F321 ("supported") were reinterpreted by later tasks; neither carries a correction note.

No task marked done lacks a finding, and every finding is linked from a task.
