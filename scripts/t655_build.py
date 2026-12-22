"""T655: write the record repairs as CSV files, with old values read from the ledger so they match it exactly.

Usage: t655_build.py LEDGER_DIR OUT_DIR
Writes corrections.csv and corrections_beyond.csv (T483 format: file, id, column, old, new, evidence),
new_tasks.csv, new_findings.csv and structure_wording.csv (T648 format: old text, new text, evidence)."""
import csv, io, sys
from pathlib import Path

NONE = "none recorded"
RENDER = "none recorded; a rendering, not a test"

# Part 1: empty control cells. (id, new cell, evidence)
CONTROLS = [
    ("F008", "Latin with 15% of words copied nearby (positive): meets the repeat bar, lag 1 1.82, near-repeat .51; "
             "Latin and English Bibles, as comparisons: miss it, near-repeat .36 and .40",
     "scripts/magic_test_result.md:8-10; scripts/magic_test.py:9"),
    ("F009", "chant pitch letters A-G with the octave dropped: balance .91, above the .7 it needed: pass",
     "scripts/tablature_test_result.md:5; scripts/tablature_test.py:5"),
    ("F010", "Cantus chant phrases: marked share 90%, runs S1 1.00, edges S2 1.04, so chant shows no clustering of "
             "unmarked words, and the bar computed from it is S1 >= 1.00",
     "scripts/absence_test_result.md:1-2; scripts/absence_test.py:15"),
    ("F011", NONE + "; chant was scored under both versions against Voynich A and B",
     "scripts/normalize_test_result.md:3; scripts/normalize_test_result.md:10-13"),
    ("F012", NONE, "scripts/syllable_test_result.md:1-8; scripts/syllable_test.py:1-3"),
    ("F014", RENDER, "results/t483/recovered/f014.txt:1-11"),
    ("F018", RENDER, "results/t483/recovered/f018.txt:1-3"),
    ("F019", NONE, "scripts/glyph_dist.py:1-2"),
    ("F022", RENDER, "results/t483/recovered/f022.txt:1-7"),
    ("F025", RENDER, "results/t483/recovered/f025_f026.txt:1-5"),
    ("F026", "the same page with its glyphs shuffled: .21, identical to the page; Macer's herbal through the same map: .23",
     "results/t483/recovered/f025_f026.txt:9-11; scripts/b_control.py:1-3"),
    ("F030", RENDER, "results/t483/recovered/f030.txt:1-4"),
    ("F031", RENDER, "results/t483/recovered/f031.txt:1"),
    ("F034", "none recorded; a rendering beside the antiphon it matches, not a test", "results/t483/recovered/f034.txt:1-5"),
    ("F038", "Macer set to music by Guido's method (positive): 11% of vowels recovered, score -1.540, against the 80% "
             "the rule needed: fail",
     "results/t483/recovered/f038.txt:1; scripts/soggetto.py:4-6"),
    ("F061", NONE, "results/t057.md:2-32; scripts/t057_edge_cells.py:1"),
    ("F084", NONE + "; other line starts and mid-line words of the same text are the comparison", "results/t086_087.md:1-4"),
    ("F090", NONE, "results/t083.md:1-18; scripts/t083_ab_bimodal.py:1"),
    ("F099", NONE, "results/t101_104.md:12-17"),
    ("F109", NONE, "results/t109_112.md:33-50"),
    ("F110", NONE, "results/t113_116.md:1-10"),
    ("F111", NONE, "results/t113_116.md:12-19"),
    ("F113", NONE, "results/t113_116.md:30-37"),
    ("F114", NONE + "; staff breaks in the same chants are the comparison (lyrics 83%, melody 82%)", "results/t117_122.md:5-8"),
    ("F117", "none recorded; nothing was scored", "tasks.csv:121"),
    ("F118", "Latin hymns, 30 lines a page (positive): 22 pairs against 1.7 shuffled, 13.17x, p .010, the floor of "
             "100 shuffles: pass",
     "results/t117_122.md:31; scripts/t117_122.py:48; scripts/t117_122.py:82"),
    ("F119", NONE, "results/t117_122.md:35-40"),
    ("F120", NONE, "results/t123_126.md:1-7"),
    ("F122", "Macer hexameters (positive): lowest bin 71% of the line mean, above the 60% or less it needed: fail",
     "results/t123_126.md:26"),
    ("F123", "Latin hymns (positive): 2.1% against 1.4% shuffled, 1.48x, p .159, short of 1.5x with p < .01: fail; "
             "Dante .62x",
     "results/t123_126.md:33-34"),
    ("F124", NONE, "results/t127_129_092.md:1-6"),
    ("F125", NONE, "results/t127_129_092.md:8-15"),
    ("F127", NONE, "results/t127_129_092.md:32-37"),
    ("F128", NONE, "results/t130_133.md:1-6"),
    ("F129", NONE, "results/t130_133.md:8-14"),
    ("F130", NONE, "results/t130_133.md:16-22"),
    ("F131", NONE + "; the follow-up T135 added a block split and verse controls (F133)", "results/t130_133.md:16-23"),
    ("F132", RENDER, "scripts/t134_verse_piano.py:1-4"),
    ("F133", "block split (gradient control): A 1.70, B 2.33, both above parity; Latin Bible verses: parity 1.20 at "
             "the 74th percentile, below the rule's 95th: pass; Dante verse: 3.29 at the 100th: fail",
     "results/t135_137.md:3-8"),
    ("F134", NONE, "results/t135_137.md:10-16"),
    ("F135", NONE, "results/t135_137.md:18-29"),
    ("F136", NONE, "results/t138_141.md:1-12"),
    ("F137", "none beyond the texts tested, which the result file calls controls", "results/t138_141.md:14-21"),
    ("F138", "same words in 8-word cuts: Latin 164%, Hebrew 71% kept", "results/t138_141.md:25-30"),
    ("F140", NONE, "results/t142_143.md:1-14"),
    ("F141", NONE, "results/t142_143.md:16-30"),
    ("F142", RENDER, "scripts/t144_b_piano.py:1-2"),
]

# Part 3: rows T648 flagged. (id, column, kind, text, evidence); kind append adds "; text", replace swaps a substring.
FLAGGED = [
    ("F396", "caveats", "append",
     "the classes are rests (a word minus its first glyph), so 'the commonest words' means words whose rest is among "
     "the commonest, such as aiin or edy after any first glyph (T648)",
     "results/t384/memorized.md:6; results/t384/memorized.md:14-17"),
    ("F402", "caveats", ("replace", "3-runs sit at the top of the natural range (Polish .116, Turkish .113)"),
     "3-runs: A (.094 / .095) sits inside the natural range, B (.136 / .140) above its top (Polish .116, Turkish .113) (T648)",
     "results/t391/t391.md:30; results/t391/t391.md:33; results/t391/t391.md:43-46"),
    ("F346", "key_numbers", "append",
     "order 4 / 5 models, 2 restarts: word2 Latin .069 / .098, core2 Italian .078 / .119, ak_rest Latin .122 / .097; "
     "word German, .94 at order 3, gives .153 / .168",
     "results/t352_notes.md:10-13"),
    ("F346", "caveats", ("replace", "Trigram model only"),
     "The 7-10% is the trigram model. The result file also has order 4 and 5 runs, at .069-.122 on the pair and "
     "shifted-table controls, "
     "but they read word German, which order 3 reads at .94, at only .153 / .168, so those runs failed their own "
     "control (T648)",
     "results/t352_notes.md:5-7; results/t352_notes.md:10-13"),
    ("F086", "caveats", "append",
     "Correction (F196): lines ending in -m are not fuller than the other lines of their paragraph (glyphs before the "
     "last word: A +2.4%, p .065; B -0.5%, p .37), against the space-saving reading here; the rise of -m with words "
     "per line stands",
     "results/t193_200.md:15-20; results/t089.md:1-9"),
    ("F196", "caveats", "append",
     "F086 (T089) found B's line-final -m rising from 7.7% in lines of 3-6 words to 23.5% in lines of 10+; it bins "
     "lines by words, this test counts glyphs against the same paragraph, so the two measure crowding differently",
     "results/t089.md:1-9; results/t193_200.md:15-20"),
]

# Found beyond the four parts.
BEYOND = [
    ("tasks.csv", "T006", "script", ("replace", "codebook_fit2.py"), "codebook_fit.py, codebook_fit2.py",
     "scripts/codebook_fit_result.md:6-7; scripts/codebook_fit2_result.md:8-10"),
    ("findings.csv", "F006", "result_file", ("replace", "scripts/codebook_fit2_result.md"),
     "scripts/codebook_fit2_result.md, scripts/codebook_fit_result.md",
     "scripts/codebook_fit_result.md:6-7; scripts/codebook_fit2_result.md:8-10"),
]

TASK_COLS = ["key", "created", "origin", "parent", "title", "hypothesis", "rule", "status", "script", "completed", "evidence"]
NEW_TASKS = [
    ("new:coords", "2026-12-17", "backfill", "", "Coordinate list: word rhythm, reused types and line drift",
     "The text is a list of coordinates or numbers, like a gazetteer",
     "T1: some lag 2-10 has a same-word ratio over the page shuffle >= 2 and >= 1.5x both neighboring lags. T2: types "
     "seen >= 5 times in 12,000 tokens and their token share closer to the gazetteer than to Latin on both. T3: word-set "
     "overlap of lines 1 apart over 6+ apart closer to the gazetteer. The gazetteer must pass all three and Latin fail "
     "them, or the test is void",
     "done", "coords.py", "2026-12-17", "scripts/coords.py:1-10"),
    ("new:fold", "2026-12-17", "backfill", "", "Folded text: mirror positions in words, lines and pages",
     "If a unit was written folded in half, the positions that touch when it is folded hold related symbols",
     "Four folds (glyphs within words, words within lines, glyphs within lines, lines within pages), each against a "
     "distance null and a position null. Pattern if the 1st percentile of a 1,000-resample page bootstrap of mirror "
     "minus the larger null is above 0. Latin with 15% planted mirrors must pass and plain Latin must not, or the fold "
     "is uninformative",
     "done", "fold.py", "2026-12-17", "scripts/fold.py:1-15"),
    ("new:base60", "2026-12-17", "backfill", "", "Sexagesimal tables: word statistics of base-60 astronomical tables",
     "The text is a numeric table in base 60 (mean motions, sines) written in a medieval style",
     "Voynich is table-like only if its top-10 word share and H2 sit inside the range of the table controls and outside "
     "the Latin control",
     "done", "early/2026-12-18-scratchpad/base60.py", "2026-12-17", "early/2026-12-18-scratchpad/base60.py:1-3"),
    ("new:marks_bound", "2026-12-17", "backfill", "", "Base sign plus marks as one letter: the lookup-table bound",
     "Any rule that turns a base sign and its marks into one fixed letter is a lookup table, which keeps next-unit "
     "predictability, so read that way the Voynich would match alphabetic texts",
     "Exploratory; no decision rule was recorded",
     "done", "marks_bound.py", "2026-12-17", "scripts/marks_bound.py:1-3"),
    ("new:word_numbers", "2026-12-17", "backfill", "", "Word as number: alphabet positions written as one number",
     "Each word is a number whose digits split into alphabet positions (a=1 ... z=26), written in some base",
     "Exploratory; no decision rule was recorded",
     "done", "word_numbers.py", "2026-12-17", "scripts/word_numbers.py:1-3"),
    ("new:fingerprint", "2026-12-17", "backfill", "", "Running key, autokey and per-word hash: their word statistics",
     "A running-key cipher, an autokey or a per-word hash code applied to Latin gives word statistics like the Voynich's",
     "Exploratory; no decision rule was recorded",
     "done", "fingerprint.py", "2026-12-17", "scripts/fingerprint.py:1"),
]

FIND_COLS = ["task_id", "date", "verdict", "finding", "key_numbers", "controls", "caveats", "result_file", "evidence"]
LATE = "logged late (T655)"
NEW_FINDINGS = [
    # Part 2: STRUCTURE.md numbers, from reruns of the scripts that made them.
    ("T655", "2026-12-22", "exploratory",
     "Closing-unit counts behind STRUCTURE item 10: of words of two glyphs or more, 91.8% (A) and 95.5% (B) end in y, n, "
     "r, l, m, s or g in ZL, 92.2% and 95.8% in IT2a; what follows i is n, i, r or m in the shares shown for A (48, 44, 5 "
     "and 1%, summing to 98%) and n, i, r or l for B (54, 38, 6 and 1%, 99%); an uncertain space follows a word ending in "
     "o 34.7% of the time against 6.5% after a closer",
     "closers ZL A 91.8%, B 95.5%; IT2a 92.2%, 95.8%; after i A n 48% i 44% r 5% m 1%, B n 54% i 38% r 6% l 1%; "
     "uncertain space after o 375 / 1,080, after a closer 1,869 / 28,540, other 179 / 859",
     NONE,
     LATE + "; counted when item 10 was written (commit 7424acb) and never logged; rerun 2026-12-22 with today's loaders, "
     "the same numbers STRUCTURE.md gave; after-i shares are ZL only and rounded, so their sums are approximate; descriptive",
     "results/t655/rerun/yn_facts.txt",
     "results/t655/rerun/yn_facts.txt:2; results/t655/rerun/yn_facts.txt:8; results/t655/rerun/yn_facts.txt:15; "
     "results/t655/rerun/yn_facts.txt:21; results/t655/rerun/yn_facts.txt:29; results/t655/rerun/yn_facts.txt:37; "
     "results/t655/rerun/yn_facts.txt:43-46"),
    ("T655", "2026-12-22", "exploratory",
     "Word cores (first and last glyph removed) have 1,391 types in A and 2,220 in B, against 3,198 and 4,757 word types; "
     "the 25 commonest cores cover 58% (A) and 51% (B) of tokens",
     "A 11,194 tokens, 3,198 word types, 1,391 core types; B 22,996, 4,757, 2,220; 3+ glyph words only 1,390 / 2,219",
     NONE,
     LATE + "; in STRUCTURE.md's measurements table since commit c37ffe5 and never logged; rerun 2026-12-22 of the scratch "
     "script that made it; words of one or two glyphs give an empty core, counted as one type; descriptive",
     "results/t655/rerun/cores.txt",
     "results/t655/rerun/cores.txt:3-8"),
    ("T655", "2026-12-22", "exploratory",
     "Acrostic capacity premise: the first glyphs of lines carry 3.04 bits (A, 9 symbols at 1% or more) and 3.11 bits "
     "(B, 10 symbols), where Pliny's Latin letters need 3.97",
     "A 1,321 lines, H 3.035, H(next | prev) 2.764; B 1,928 lines, 3.114, 2.956; Pliny NH 20-27, 22 letters, 3.969, 3.497",
     "none recorded; no null or planted acrostic was run for this comparison",
     LATE + "; the premise check after T316-T319 that STRUCTURE.md cites since commit c37ffe5; rerun 2026-12-22 of the "
     "scratch script that made it; an entropy comparison only",
     "results/t655/rerun/margin_premise.txt",
     "results/t655/rerun/margin_premise.txt:1-5"),
    # Part 4: early ideas from stored output.
    ("new:coords", "2026-12-17", "refuted",
     "Not a coordinate list: no lag shows a same-word peak (highest ratio 1.41 at lag 2, against a bar of 2), and on "
     "reused types and line-to-line drift the Voynich sits nearer Latin than the gazetteer",
     "highest lag ratio 1.41 (lag 2); types seen 5+ times 391 covering 66.8% (Macer 474, 60.9%; gazetteer 168, 78.8%); "
     "line overlap 1 apart over 6+ apart 1.22x (Macer 1.18x; gazetteer 1.57x)",
     "gazetteer passes T1 (lag 5, 4.72) and Macer fails it; T2 and T3 measure distance to these two, so they pass by "
     "construction",
     LATE + "; one Latin text (Macer) and one synthetic gazetteer; 12,000 tokens each",
     "scripts/coords_result.md",
     "scripts/coords_result.md:1-16"),
    ("new:fold", "2026-12-17", "refuted",
     "No fold pattern in words or lines: glyphs mirrored within a word, words mirrored within a line and glyphs mirrored "
     "within a line are no more alike than their nulls, while the planted mirrors are found in all three",
     "1st percentile of mirror minus null: word -.0053, line words -.0021, line glyphs -.0002; planted +.0276, +.0436, "
     "+.0034; plain Latin -.0139, -.0023, -.0080",
     "Latin with 15% planted mirrors found and plain Latin not, in all three folds: pass",
     LATE + "; one Latin text (Macer); the page fold is a separate row",
     "scripts/fold_result.md",
     "scripts/fold_result.md:1-11"),
    ("new:fold", "2026-12-17", "control-failed",
     "Page fold uninformative: the test does not find lines planted as mirrors of the line at the same distance from the "
     "other end of the page, so the Voynich's page fold cannot be read",
     "1st percentile of mirror minus null: planted -.0035, plain Latin -.0044, Voynich -.0035",
     "Latin with 15% planted mirrors: not found: fail",
     LATE + "; Voynich value printed in the same run",
     "scripts/fold_result.md",
     "scripts/fold_result.md:12-14; scripts/fold.py:14-15"),
    ("new:base60", "2026-12-17", "undecided",
     "Base-60 tables: the Voynich's top-10 word share (12.2%) and H2 (1.86) sit inside the range of the table controls, "
     "but so do Latin's (10.2%, 3.25), so the rule's necessary condition is met without separating prose from tables",
     "Voynich 8,247 types, top 10 12.2%, H2 1.86, same word twice .79%; Latin (Apuleius) 14,541, 10.2%, 3.25, .02%; "
     "tables top 10 .2-38.5%, H2 0-5.90; digit = word 60-91 types; whole number = word 8,621-22,579 types, 84-100% seen once",
     "sun, moon and sine tables, each in three medieval styles with a digit or a whole number as the word (18 versions); "
     "Latin prose (Apuleius) as the negative",
     LATE + "; the rule gives only a necessary condition, so the screen cannot support the idea; equal samples of 37,958 "
     "words (sine tables 27,000 and 10,800)",
     "early/2026-12-18-scratchpad/base60_result.md",
     "early/2026-12-18-scratchpad/base60_result.md:1-24; early/2026-12-18-scratchpad/base60.py:2-3"),
    ("new:marks_bound", "2026-12-17", "exploratory",
     "Read as a base sign plus i- or e-run marks, in five layouts, the Voynich's next-unit entropy stays below that of "
     "Latin, Greek and Hebrew letters, as it is in plain EVA",
     "next-unit bits, low and high estimates: plain EVA 2.52 / 2.34; marks layouts 2.66-2.95 / 2.52-3.08 (64-123 unit "
     "types); Latin (Macer) 3.44 / 3.45; Greek (Dioscorides) 3.46 / 3.48; Hebrew (Psalms) 3.90 / 3.90",
     "none recorded; Latin, labeled the control plaintext, Greek and Hebrew are comparisons, and no text written as "
     "base plus marks was scored",
     LATE + "; 80,000 units each",
     "scripts/marks_bound_result.md",
     "scripts/marks_bound_result.md:1-11; scripts/marks_bound.py:1-3"),
    ("new:word_numbers", "2026-12-17", "exploratory",
     "Latin words written as numbers of alphabet positions give longer words in every base tried (6.8-11.6 signs against "
     "the Voynich's 4.4), and the bases whose next-sign bits come near the Voynich's 2.19 (decimal 2.37, base 6 2.58) "
     "give words of 9.2 and 11.6 signs",
     "Voynich 19 signs for 99%, next-sign bits 2.19, 4.4 +- 1.6 glyphs, first-sign bits 3.45; Latin as number in bases "
     "10, 6, 7, 9, 12, 16, 20, 24: bits 2.37-4.45, length 6.8-11.6",
     "none recorded; plain Latin words are the comparison",
     LATE + "; one Latin text; top-10 word share is fixed by construction (12.9%)",
     "scripts/word_numbers_result.md",
     "scripts/word_numbers_result.md:1-12; scripts/word_numbers.py:1-3"),
    ("new:fingerprint", "2026-12-17", "exploratory",
     "Running key and autokey ciphers on Latin raise word types (31,860 and 21,807 against plain Latin's 13,900) and "
     "one-off words, away from the Voynich (7,883), and raise H2 inside words to 4.2-4.4 bits against its 2.10; a per-word "
     "hash code keeps Latin's word counts but has H2 4.42; the Voynich sits with its no-message surrogate (7,837 types, "
     "H2 2.10)",
     "word types: Latin 13,900, running key 31,860, autokey 21,807, hash 13,896, Voynich 7,883, surrogate 7,837; seen once "
     "27.0, 86.1, 49.5, 27.0, 15.5, 16.0%; H2 3.22, 4.41, 4.17, 4.42, 2.10, 2.10",
     "none recorded; plain Latin and a surrogate with no message are comparisons",
     LATE + "; 35,793 words each; the surrogate's source is not described in the output",
     "scripts/fingerprint_result.md",
     "scripts/fingerprint_result.md:1-10; scripts/fingerprint.py:1"),
    # The rollover idea has a task (T002); this run of it was never logged.
    ("T002", "2026-12-17", "control-failed",
     "Mod idea, first rollover check (base sign plus a count of strokes): the rule's first test rejects the known "
     "control, since one of its base signs (m) takes one stroke fewer than 5 times, so the Voynich parsings cannot be "
     "judged by it",
     "control: 1 base sign with a missing middle count, 20 units for 99%, H2 3.48; Voynich i-runs 7 holes, 21 units, "
     "H2 2.70; e-runs 5, 32, 2.77; both 38 units, 2.95; Latin letters H2 3.48",
     "Latin written in the scheme (modulus 6): fails test 1 (base sign m has 0.0% at one stroke), passes tests 2 and 3",
     LATE + "; its own rule, fixed in the script, not T002's; on tests 2 and 3, which the control passes, every Voynich "
     "parsing fails test 3 (H2 below 3.1); a separate run from the stage 1 search of scripts/PROTOCOL.md (F723)",
     "early/2026-12-18-scratchpad/modroll_result.md",
     "early/2026-12-18-scratchpad/modroll_result.md:5-14; early/2026-12-18-scratchpad/modroll_result.md:35; "
     "early/2026-12-18-scratchpad/modroll_result.md:56-68; early/2026-12-18-scratchpad/modroll.py:1-3"),
]

WORDING = [
    ("About 94% of words end in `y`, `n`, `r`, `l`, `m`, `s` or `g` (T409).",
     "About 94% of words end in `y`, `n`, `r`, `l`, `m`, `s` or `g` (T409; 92–96% for A and B in ZL and IT2a, words of "
     "two glyphs or more, T655).",
     "results/t655/rerun/yn_facts.txt:8; results/t655/rerun/yn_facts.txt:21; results/t655/rerun/yn_facts.txt:29; "
     "results/t655/rerun/yn_facts.txt:37"),
    ("about 99% of what follows `i` is `i`, `n`, `r`, `m` or `l`, so `n` is not the final shape of a free letter `i` "
     "(counted once, not logged)",
     "about 98% (A) and 99% (B) of what follows `i` is `i`, `n`, `r`, `m` or `l` in ZL, so `n` is not the final shape of a free "
     "letter `i` (T655, descriptive)",
     "results/t655/rerun/yn_facts.txt:2; results/t655/rerun/yn_facts.txt:15"),
    ("(35% vs 6.5%, counted once, not logged)", "(35% vs 6.5% in ZL; T655, descriptive)",
     "results/t655/rerun/yn_facts.txt:43-45"),
    ("| Word cores (first and last glyph removed): types (not logged) | 1,391 | 2,220 | — |",
     "| Word cores (first and last glyph removed): types (T655) | 1,391 | 2,220 | — |",
     "results/t655/rerun/cores.txt:4; results/t655/rerun/cores.txt:7"),
    ("not tested: a premise check, never logged, put the margin column at ~3 bits a line over 9–10 symbols where Latin "
     "letters need 3.97",
     "not tested: a premise check with no null (T655) put the margin column at ~3 bits a line (A 3.04, B 3.11) over 9–10 "
     "symbols where Pliny's Latin letters need 3.97",
     "results/t655/rerun/margin_premise.txt:1-5"),
]


def ledger(folder):
    out = {}
    for name in ("tasks.csv", "findings.csv"):
        out[name] = {r["id"]: r for r in csv.DictReader(open(folder / name, newline="", encoding="utf-8"))}
    return out


def change(L, name, rid, col, kind, text):
    old = L[name][rid][col]
    if kind == "set":
        if old: sys.exit(f"{name} {rid} {col} is not empty")
        return old, text
    if kind == "append":
        return old, f"{old}; {text}" if old else text
    _, sub = kind
    if old.count(sub) != 1: sys.exit(f"{name} {rid} {col}: {sub!r} occurs {old.count(sub)} times")
    return old, old.replace(sub, text)


def write(path, cols, rows):
    out = io.StringIO(newline=""); w = csv.writer(out); w.writerow(cols); w.writerows(rows)
    path.write_text(out.getvalue(), encoding="utf-8", newline="")


def main(argv):
    if len(argv) != 2: sys.exit(__doc__)
    folder, out = Path(argv[0]), Path(argv[1]); L = ledger(folder); out.mkdir(parents=True, exist_ok=True)
    cols = ["file", "id", "column", "old", "new", "evidence"]
    rows = []
    for rid, new, ev in CONTROLS:
        old, new = change(L, "findings.csv", rid, "controls", "set", new); rows.append(["findings.csv", rid, "controls", old, new, ev])
    for rid, col, kind, text, ev in FLAGGED:
        old, new = change(L, "findings.csv", rid, col, kind, text); rows.append(["findings.csv", rid, col, old, new, ev])
    write(out / "corrections.csv", cols, rows)
    extra = []
    for name, rid, col, kind, text, ev in BEYOND:
        old, new = change(L, name, rid, col, kind, text); extra.append([name, rid, col, old, new, ev])
    write(out / "corrections_beyond.csv", cols, extra)
    write(out / "new_tasks.csv", TASK_COLS, NEW_TASKS)
    keys = {t[0] for t in NEW_TASKS}
    for f in NEW_FINDINGS:
        if f[0] not in keys and f[0] not in L["tasks.csv"]: sys.exit(f"unknown task {f[0]}")
    write(out / "new_findings.csv", FIND_COLS, NEW_FINDINGS)
    s = (folder / "STRUCTURE.md").read_text(encoding="utf-8")
    for old, _, _ in WORDING:
        if s.count(old) != 1: sys.exit(f"STRUCTURE.md: {old[:60]!r} occurs {s.count(old)} times")
    write(out / "structure_wording.csv", ["old text", "new text", "evidence"], WORDING)
    print(f"corrections {len(rows)}, beyond {len(extra)}, new tasks {len(NEW_TASKS)}, new findings {len(NEW_FINDINGS)}, "
          f"wording {len(WORDING)}")


if __name__ == "__main__":
    main(sys.argv[1:])
