# T837: do STRUCTURE.md's numbers match the findings they cite?

Verdict: **refuted** under the fixed rule. Matches are 93.9% by the parser and 93.1% after hand
adjudication (bar 95%). No confirmed conflict. Nothing was edited.

## Rule (from plan.md, fixed before the run)
Unit: a number in a STRUCTURE.md sentence that names at least one F-id. Several ids: matched
against all their rows (fields `finding`, `key_numbers`, `controls`, `caveats`). Classes: match,
absent, conflict. Supported needs matches >= 95% and no conflict.

## Results
| Measure | Value |
|---|---|
| STRUCTURE.md numbers, all | 1,205 |
| Numbers in sentences naming an F-id (the unit) | 652 in 201 sentences |
| Numbers in sentences naming only T-ids or no id (not audited by the rule) | 553 |
| Parser: match / absent / conflict candidate | 612 / 32 / 8 |
| Parser match rate | 93.9% |
| Hand adjudication of all 40 non-matches and 15 non-exact matches | 6 false matches, 1 artifact, 0 conflicts |
| Hand-adjusted match rate | 606 / 651 = 93.1% |
| Adding 3 range paraphrases ("near 25%" vs 23-27%), exploratory | 93.6% |
| Hand check, 30 numbers, Random(837) | 29 agree; 1 label (`quire-13`) counted as a number |
| Controls (20 random rows): copy / one digit coarser / shifted number | 32/32 match; 20/20 not matched |

Control: passed before scoring. Output in `controls.txt`.

## Conflicts
None confirmed. The parser flagged 8 candidates; all read by hand (`adjudication.csv`):
- L402 F634 "near 25%" (row 23-27%), L414 F660 "about 77%" (78%, 76%), L476 F668 "about 20%" (23.7%, 19.3%): paraphrases inside the row's range, class absent.
- L49 F689 z 7.4 / 7.3: the values are in F398 (T383a); F689's z are matched variants. Absent.
- L51 F708 t on first lines "A 60%, B 56%": ZL values (results/t632); F708 gives IT2a 65% / 60%. STRUCTURE.md names no transcription. Near-conflict by transcription, class absent. The A 60% had matched F708's B 60% by chance (false match, fixed in adjudication).
- L51 F708 later lines 31% / 34%, L406 F641/F643 "23% against 9%": absent.

## Absent cases
All listed with STRUCTURE.md line and finding id in `adjudication.csv` (columns line, f_ids, token, reason).
Pattern: numbers sit next to an F-id the sentence cites for a neighboring clause, while the number
comes from another task's result. Largest groups:

| Line | Finding id | Numbers | Source of the numbers |
|---|---|---|---|
| 266 | F392 | .75 .43 .65 .42 .03 -.65 .48 .77 | T776-T779, not in F392 |
| 205 | F322 | 3.04 3.11 9-10 3.97 | T655 |
| 272 | F496 F499 F507 | .37 .30 70% 59% | T439 |
| 47 | F467 | 77% 76% 71% -7 | F388 / F391 |
| 214 | F333 | 4, 3%, 40 | plant-list results |
| 49 | F689 F401 | z 7.4 7.3, +10%, .94, .70 | F398 and result files |
| 51 | F708 | 56% 34% (and 60%) | ZL values; row gives IT2a |
| 63, 105, 161, 216, 363, 455, 464 | F467 F478 F668 F544 F001/F544 F721 F746-F756 | 14, 1.33, .08, 108, 16, 400-600, 47 | other tasks or panel counts |

Finding ids with most absent numbers: F392 (8), F467 (5), F322 (5), F496/F499/F507 (4 each).

## Exploratory (not in the verdict)
- Widening the rows to every finding of a T-id named in the same sentence lifts the match rate to 97.2%. Most of the gap is T-id versus F-id citing.
- Dropping the 110 trivial numbers (integers 0-10, no percent): 93.4% of 542.
- By section (parser): The structure 82.9% (58/70), Open 83.6% (46/55), Measurements 90.9%, Ruled out 94.2%, Changelog 97.7% (333/341), Current model 95.2%.
- Lead outside the rule: item 8 (line 47) says `l` 76%; F388 corrected F391's 76% to 75%, and the changelog (line 310) says 75%.
- 553 numbers (46% of all) are in sentences with no F-id, so the rule does not test them. Item 1-8 paragraphs cite T-ids far more than F-ids.

## Parser limits
Spelled-out numbers, derived values (a rate computed from two counts) and numbers in code spans
are not tested. Small integers can match by chance (110 numbers flagged `trivial`). Exact matches
were not checked one by one; the hand check found 0 false exact matches in 29. Fixed after the
first run: dates, years and percent ranges (see plan.md amendments); first run 689/926.

## Files
- `plan.md`, `controls.txt`, `numbers.csv` (one row per audited number), `numbers_all.csv` (also numbers outside scope), `sentences.csv`
- `handcheck_sample.md`, `handcheck_manual.csv`, `handcheck.csv`
- `adjudication.csv`, `summary.json`, `summary_raw.json`
- Scripts: `scripts/t837_audit.py`, `scripts/t837_handcheck.py`, `scripts/t837_summary.py`

Run: `python3 -I -B scripts/t837_audit.py ~/w440 results/t837`, then `t837_handcheck.py ~/w440 results/t837 sample|merge`, then `t837_summary.py results/t837`.
