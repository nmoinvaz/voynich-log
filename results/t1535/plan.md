# T1535 plan (issue #1138): independent recount of T074

Written and pushed before any T074 count. Runner: surface-laptop-4, Python 3.10.0 (system), standard
library only, one process at below-normal priority.

## What is being recomputed

results/t074.md: Latin, Italian and German words split into syllables, consecutive syllables grouped in
pairs within a word (an odd one alone), one pair per unit, scored on the eight shared measures.
Logged values: 2/8 for each language; order 65-71%, place info 5-8%, next word repeats 0.06-0.09,
symbols per unit 3.49-4.15; call: refuted (match needs >= 7/8).

## Inputs read before this plan

- Read in full: the issue, AGENTS.md of voynich-research, results/t074.md, results/t042.md, the T074 and
  T042 rows of tasks.csv, rows F070 and F042 of findings.csv.
- Shared measure code and data (allowed): scripts/compare8.py, scripts/slot_types.py (the loader `bible`,
  `CAP`, `measures`), scripts/numeral_tables.py (`all_measures`, `near_ratio`), scripts/repeat_screen.py
  (`ratios`), and results/compare8_cache.json (cached Voynich A/B and reference values; tolerances come
  from it). I used the shared measure library as is; I did not rebuild the eight measures.
- NOT opened: scripts/t074_two_syll.py, scripts/t042_syllables.py, any t1534 file. They stay closed until
  my counts are pushed.
- Prior exposure named by the coordinator (t184_192, t156_161, t162_169, t051_uniformity, t044 spectrum,
  T110/T116, T421d, T055 code): none is imported.

## Fixed pipeline

1. Words: `slot_types.bible(L)` for Latin, Italian, German, the same loader and the same 60,000-word
   cut compare8 uses for its references (NFC, lower case, letters and marks).
2. Syllabify each word with my own rule (below). Hyphens are not symbols; a unit is a list of letters.
3. Unit = syllables 1+2, 3+4, ...; an odd last syllable alone. Order of units follows word order.
4. `compare8.score(units)` keeps the first 20,000 units (`CAP`), computes the eight measures, and
   returns the agreeing measures against the A-B range widened by the tolerance.

## Syllabification rule (mine, frozen; the report gives only one Latin example)

Report example: `prin-ci-pio crea-vit ter-ram spi-ri-tus`. My rule reproduces all four words.

- Nucleus = maximal run of vowels (no hiatus split). Latin vowels aeiouy; Italian aeiouy and
  accented vowels; German aeiouy and umlauts. `qu` counts as one consonant (u after q is not a vowel).
- A word without a nucleus is one syllable. Consonants before the first nucleus go to syllable 1,
  after the last to the last syllable.
- Between two nuclei, a cluster of one consonant goes to the next syllable. A longer cluster is cut
  so the next syllable takes the longest legal onset at the end of the cluster; the rest stays behind.
- Legal onsets, Latin: one consonant; [bcdfgpt]+[lr]; ph, th, ch, rh as one consonant. An `s`+consonant
  cluster splits after s (pas-tor).
- Legal onsets, Italian: one consonant; ch gh gn sc as one consonant; [bcdfgpt]+[lr]; s+[bcdfgmnpqtv];
  s+[bcdfgpt]+[lr].
- Legal onsets, German: one consonant; ch sch ph th ck qu as one consonant; [bcdfgkpt]+[lr].
- Letters other than vowels are consonants (including j, v, ß, h, y as vowel only in the vowel lists).

These are unstated by the report. After the first pass I will read the reviewed code and list each
convention it differs on as fitted, not as independent confirmation.

## Tolerances (set before any count)

Tolerance per measure and Voynich range come from results/compare8_cache.json through compare8.setup.

| measure | lo | hi | printed as |
|---|---:|---:|---|
| pair order | 0.788501 | 0.946503 | integer % |
| place info | 0.153405 | 0.236119 | integer % |
| two-way pairs | 0.002198 | 0.333614 | integer % |
| next-symbol bits | 1.710736 | 2.586600 | 2 decimals |
| symbols per unit | 3.477798 | 5.222157 | 2 decimals |
| top-5 share | 0.431573 | 0.623098 | integer % |
| next word repeats | 0.893591 | 1.595285 | 2 decimals |
| next word one-off | 1.000107 | 1.698445 | 2 decimals |

- Exactness: each value must equal the report's printed value to its last digit (integer percent for
  the four share measures, two decimals for the rest), and each agree flag and each score must match.
  No value is compared as a rounded range ("65 to 71%" means the three printed values).
- Draws: the only draw is `near_ratio` (`random.Random(0)`, fixed). If my units equal the reviewed
  units, it is bit-identical. Otherwise it is judged by 4 standard errors of the difference
  (SE = sd over seeds 1-20 of the same measure on my units, times sqrt(2)) plus 0.005.
- Rows that decide: all 24 measure values (3 languages x 8), the three scores, the five prose claims of
  F070 (length 3.5-4.2, order 65-71%, place info 5-8%, no next word repeats, 2/8 each), and the call.
  The Voynich rows are cached values and do not decide.
- supported: every deciding value matches and the call (refuted, below 7/8) follows. refuted: one fails,
  with a concrete case (the unit list differs at file:line). undecided: a check cannot run.
- Unit check first: unit counts and the first 20 units per language are written to checks.csv before
  the measures, so a mismatch can be located.

## Files

scripts/t1535_recount.py (blind pass, my rule), results/t1535/{plan.md,checks.csv,unstated.csv,README.md}.
Two runs must be byte-identical.
