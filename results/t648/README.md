# T648: does STRUCTURE.md say more than its findings support?

Issue #257. Audited: STRUCTURE.md at fc35a60, everything above the changelog. Plan: `plan.md`, committed before the results.

**Answer.** In places, yes. 141 of 236 statements stand as written. The other 95 need a change, and 13 of those would change what a reader takes away. Most numbers are right; the usual fault is wording stronger than the verdict, or a missing caveat.

## Counts

| Section (lines) | Supported | Overstated | Outdated | Number differs | No source | All |
|---|---:|---:|---:|---:|---:|---:|
| Header and diagram (5-37) | 2 | 3 | 0 | 1 | 0 | 6 |
| Structure items (39-55) | 46 | 29 | 2 | 4 | 5 | 86 |
| Calibration, prior work (57-73) | 10 | 6 | 0 | 0 | 1 | 17 |
| Measurements, page facts (75-110) | 22 | 2 | 0 | 0 | 1 | 25 |
| How a scribe (112-149) | 3 | 4 | 0 | 0 | 0 | 7 |
| Models (151-192) | 11 | 6 | 3 | 3 | 0 | 23 |
| Ruled out (194-249) | 36 | 12 | 3 | 0 | 1 | 52 |
| Open (251-274) | 11 | 6 | 2 | 1 | 0 | 20 |
| **All** | **141** | **68** | **10** | **9** | **8** | **236** |

Weight of the 95, given at the start of each evidence cell:

| Major | Medium | Minor |
|---:|---:|---:|
| 13 | 51 | 31 |

## Ten corrections that matter most

1. **Item 3 (L41, also L118 and the diagram).** "Only through the first glyph" is contradicted by the table's own 3.03 / 5.12 and by F467. The order of choice is exploratory; all three models behind it failed their rules.
2. **Model section (L153).** It stops at T546. Missing: the chart was picked on Voynich A (F639), the best pair of scribes meets 2 of 27 traits it was not fitted to (F687), and none makes partner leaves alike (F702).
3. **"A reader recovers the plaintext at 99%" (L155).** That reader holds the tables. Without them our solver reads 7-13% (F666).
4. **Naibbe row under Ruled out (L239).** The solver that excludes 13 of 16 languages cannot read our own best cipher either (F666, F675). The row does not test the current model.
5. **Item 11 (L55).** The tests exclude a running text poured into new lines, not a draft copied line for line.
6. **Line starts (L51).** "On later lines of a paragraph only" is true of `y`. `t` is strongest on first lines, 60 / 56% against 31 / 34% (F708).
7. **Item 5 (L43).** The test covers a key that swaps glyphs, not one that changes word choice (F324). In A, lines that open alike are more alike (F299, exploratory).
8. **Item 8 (L47).** That `m` is a line-end form is firm. That it stands for `r` is not confirmed (F388 exploratory, F391 undecided).
9. **Header (L7).** About 20 pairs are ZL / IT2a, not A / B as the header says.
10. **Zodiac rings (L274).** The rise follows the transcriber's numbering, not the clock angle (F638, refuted), and the room reading is exploratory (F491).

## Control

`scripts/t648_control.py` (seed 257648) wrote a copy with ten made-up errors, drawn from 707 places. The flags in `control/flags.csv` were committed before `control/key.csv` was opened.

| Kind | Made | Caught |
|---|---:|---:|
| Number changed | 3 | 3 |
| Verdict strengthened | 2 | 2 |
| Correction or reason removed | 2 | 1 |
| Citation changed | 3 | 3 |
| **All** | **10** | **9** |

No other statement of the copy was flagged beyond what the first pass had already flagged. The bar was 8.

The miss: L240 lost "so the failure was in finding units". I noticed the gap from memory, not by a check, so it does not count.

**What this does not show**
- The same person wrote the script, had read the original and checked the copy. It measures the procedure, not an independent reader. Memory of the original may have helped with any of the nine.
- The made-up errors are blunt. One removed clause left a broken sentence, which gave it away. The control says little about fine overstatement, the largest class here.
- `scripts/t648_numbers.py` alone points at four of the nine (L39, L89, L222, L257). The other five needed reading.
- The errors were drawn outside text the first pass had already rewritten.
- Reading the copy showed that the first pass had let six missing exploratory or descriptive labels through (L106, L218, L261, L262, L264, L268). They are now in the audit, so others may remain.

## How statements were classed

- One class each, the first that applies: no source, number differs, outdated, overstated. Rounding is not a difference.
- A statement without a citation is "no source" only if no finding or result file holds it. Otherwise it is classed on its content, and the evidence cell says it is uncited.
- "No source" means not logged. It does not mean wrong.
- Unlabeled ZL / IT2a pairs count once, at L7.
- How the text is cut into statements affects the counts. The table rows count one each.

## Files

| File | Content |
|---|---|
| `audit.csv` | 236 statements: location, statement, class, finding, evidence |
| `corrections.csv` | 111 replacements. Each old text occurs once in STRUCTURE.md and none overlap |
| `control/` | altered copy, flags, key, and the corrections the draw avoided |
| `scripts/t648_numbers.py` | lists numbers and citations that the cited findings do not hold |
| `scripts/t648_control.py` | writes the altered copy and its key |

The corrections fit fc35a60. If STRUCTURE.md changes first, check again that each old text occurs once.

## findings.csv rows to look at (for T483, not changed here)

| Finding | Problem |
|---|---|
| F396 | says "commonest words", but the test is on what is left of a word after its first glyph |
| F402 | caveat puts 3-runs "at the top of the natural range"; B's .136 / .140 is above the highest language, .116 |
| F346 | gives 7-10%; `results/t352_notes.md` has a run at .119 |
| F656 | text says "a word from the line above"; its own caveat (F659) corrects this to the same word twice in a row |
| F086, F196 | F086 (supported) reads `-m` as saving space, F196 (refuted) says it does not; neither names the other |

## Open doubts

- Item 10's 92-96%, 99% and 35% / 6.5%, the 1,391 / 2,220 word cores and the acrostic's 3 bits and 3.97 are in no finding or result file. They need a logged count or should go.
- Whether "Outdated" fits L153 is a judgment: the T535 numbers are right, but the section no longer gives the current state.
- The four linked charts and the outside literature were not checked, beyond what `results/t388/methods_review.md` says.
