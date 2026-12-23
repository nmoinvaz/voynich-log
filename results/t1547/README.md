# T1547: independent recount of T103's stream rho

Verdict: **supported**, judged under the reviewed code's conventions (the loader as it ran when T103 was
logged: letters inside `{...}` deleted). Every deciding value reproduces to its last printed digit, the
gate (re-cut Latin >= +0.40) is met in all 40 draws, and the call follows.

Two limits on that verdict:

* Built only from the reports and task rows, my first recount reproduced words and blocks but not
  syllables or the Voynich values. Those rules are underspecified (table below).
* The syllables value (+0.14) depends on an arbitrary tie-break in the reviewed Spearman. With ties
  averaged it is +0.25. The call does not change.

Plan: `results/t1547/plan.md` (written before any count; includes the independence breach).
Data path argument: `DL`. Scripts: `scripts/t1547_recount.py` (first recount, my conventions),
`scripts/t1547_calib.py` (Voynich token-count calibration), `scripts/t1547_reviewed.py` (own port of the
reviewed conventions, written after the first counts were saved).

## Results

| Row | T103 / T097 | First recount (rule as stated) | Under reviewed conventions | Decides |
|---|---:|---:|---:|---|
| Latin words | +0.09, 193 cells | +0.09, 193 | +0.09, 193 | match |
| Latin 4-letter blocks | +0.99, 289 | +0.99, 289 | +0.99, 289 | match |
| Latin re-cut at random | +0.99, 266 | 0.984 mean (sd 0.002) of 40, cells 262.3 (sd 2.3, max 266) | seed 1: 0.9859, 266 (exact draw); 40 draws: 0.9847, cells 262.7 (259 to 266) | match |
| Latin syllables | +0.14, 252 | +0.27/+0.36/+0.29, cells 254/269/250 (3 syllabifiers) | +0.14, 252 | match only under reviewed code |
| Voynich A | +0.46 (11,232 words) | +0.49 (11,593 words) | +0.46 (11,232 words); committed loader +0.45 (11,194) | match only under logged loader |
| Voynich B | +0.62 (23,039 words) | +0.59 (23,522 words) | +0.62 (23,039); committed loader +0.62 (22,996) | match only under logged loader |
| Gate re-cut >= +0.40 | met | met (40/40) | met (40/40, min 0.9804) | match |
| Call: rho is not a sign of melody | supported | follows | follows | match |

Deciding rows: all of the above. Tolerances are in `plan.md`; each row is in `checks.csv`.
Hash seeds 0 to 4 and two runs: byte-identical output for both scripts (no set or dict order
dependence; keys are sorted, or the Counter insertion order is deterministic).
Hashes: `results/t1547/counts.sha256`.

Under the committed loader (brace letters kept, `scripts/vx.py:37`): A +0.45 on 11,194 words, B +0.62 on
22,996 words. The logged values need the brace-deleting loader.

## Unstated steps (plan defects, not failing checks)

| Step | Reports and rows say | Reviewed code does | My first recount | Effect on the numbers |
|---|---|---|---|---|
| Spearman ties | nothing | ordinal ranks, ties broken by Counter insertion order (`scripts/t063_two_processes.py:10-13`) | average ranks | syllables +0.14 vs +0.25 (109 repeated within-word values among 252 cells); Voynich A +0.46 vs +0.47; words 0.0893 vs 0.0936 (same print) |
| Syllabifier | "T042 syllabifier", one example | regex vowel runs `aeiouy` plus an onset table (`scripts/t042_syllables.py:9-25`) | three own rules, all consistent with the example | +0.27/+0.36/+0.29 vs +0.14 |
| Syllable units | "one syllable per unit" | all syllables of the first 30,000 words, 61,815 units, cut in 8s | same | none |
| Re-cut | "at random" | word lengths drawn with replacement, seed 1, one draw (29,976 units) (`scripts/t071_stream_cut.py:12-17`) | permuted lengths, 40 draws | 0.9859 vs mean 0.9843; both print +0.98 or +0.99 |
| 4-letter blocks | "4-letter blocks" | short last block kept (39,751 units) | dropped (39,750) | none |
| Latin words | "Latin words", 30,000 units | NFC, lower case, unescaped, letter and mark categories | ASCII letters | none |
| Line cut | T104 row: 8-word cuts | lines of 8 units, across pairs inside a line | same (taken from a file I printed in full by mistake; see plan) | none |
| Cell rule | "expected >= 20" | across expected from end and start marginals, within expected from within-pair marginals | same (same source) | none |
| Voynich loader | nothing | paragraph loci only (`[@+*=~&]?P\w?`), page `$L` A or B, `[a:b]` takes `a`, `<->` is a break, other tags removed, `{..}` deleted (logged) or unwrapped (committed), `,` is a break, words kept only if `[a-z]+` (`scripts/vx.py:30-38`) | all loci, `?` words kept | words 11,593 vs 11,232; rho +0.49 vs +0.46; B +0.59 vs +0.62 |
| Glyph units | task note lists cth ckh cph cfh ch sh | same six units, other glyphs single (`scripts/song_check.py:22`) | same | none |
| Voynich unit groups | nothing | one locus line is one group; no 8-cut | same | none |

Not reconciled: T104's line counts (A 1,514, B 2,439) differ from the 1,557 and 2,467 lines of the rho
loader. T104 is not under review here.

## Exploratory

* The Voynich token-count calibration (`results/t1547/calib.txt`, plus a second quick pass on minimum
  words per line, tail-line drops and `?` drops that was not saved) found no variant of mine that hits
  11,232 and 23,039; only the reviewed loader does. Counts only; rho was not used to pick a loader.
* The three syllabifiers and the Bernoulli re-cut (`counts.md`) were fixed in `plan.md` before running. In the script S3 is S1 without the medial s+stop onset; the plan's wording for S3 was loose.
