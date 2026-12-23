# T1535 (#1138): independent recount of T074

**Verdict: supported, under the reviewed code's syllable-cut table.** All 27 deciding values (3 languages x
8 measures, plus 3 scores) match results/t074.md to the last printed digit, and the call follows: every
language scores 2/8, below the 7/8 needed for a match, so two-syllable units are not Voynich words
(F070 stands). My blind syllabifier, written from the report alone, matched 25 of 27 and missed two
cells; the missing step is where a consonant cluster is cut, which the report does not state.

## Result

| Language | pair order | place info | two-way pairs | next-symbol bits | symbols per unit | top-5 share | next word repeats | next word one-off | score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich A (cached) | 85% | 19% | 20% | 2.28 | 4.11 | 51% | 1.25 | 1.51 | |
| Voynich B (cached) | 89% | 20% | 13% | 2.01 | 4.59 | 54% | 1.24 | 1.19 | |
| Latin | 65% | 5% | 59% | 3.13 | 4.02 | 50% | 0.06 | 0.43 | 2/8 |
| Italian | 69% | 8% | 54% | 3.02 | 3.49 | 50% | 0.09 | 0.52 | 2/8 |
| German | 71% | 6% | 41% | 2.85 | 4.15 | 48% | 0.07 | 0.42 | 2/8 |

Judged run (reviewed conventions), `results/t1535/run/table.md`; identical to results/t074.md in every cell
and every agree mark. Agreeing measures for all three: symbols per unit and top-5 share.

| Acceptance criterion | Verdict |
|---|---|
| plan.md committed before any check | yes, commit 87d4d165; blind counts committed in 3748d9e6 |
| 24 measure values and 3 scores match to the last printed digit | 27 of 27 under reviewed conventions; 25 of 27 blind |
| Draws | one draw (`near_ratio`, seed 0): bit-identical because the units are identical to the reviewed units (0 of 20,000 unit lines differ in each language) |
| F070 prose: order 65-71%, place info 5-8%, no next-word repeats (0.06-0.09 vs 1.24-1.25), 2/8 each | holds |
| Call: refuted (< 7/8) | follows |
| checks.csv with failing cases as file:line | `results/t1535/checks.csv` (54 rows; the 2 blind failures carry file:line) |
| Two runs byte-identical | yes: `diff -r` of run/, blind/ and toggles.csv against a second run |

## Blind pass vs reviewed conventions

| Switch moved to the reviewed convention | Failing of 27 |
|---|---:|
| none (blind) | 2 |
| vowel list (explicit letters, not NFD base) | 2 |
| qu as q + vowel u | 2 |
| first 40,000 words only | 2 |
| onset table and no atomic digraphs | 0 |
| all four | 0 |

The two blind failures:

| Cell | Blind | T074 | Case |
|---|---:|---:|---|
| Latin next word one-off | 0.4224 (0.42) | 0.43 | results/t1535/blind/units_latin.txt:1517, unit `dedis` vs `dedi`; results/t074.md:5 |
| Italian two-way pairs | 0.534849 (53%) | 54% | results/t1535/blind/units_italian.txt:899, unit `campe` vs `campes`; results/t074.md:6 |

Cause: the reviewed table cuts `st`, `sp`, `sc`, `gn`, `gl` as onsets in all three languages (Latin
`ve-spe-re`, `li-gnum`; Italian `mos-tri`; German `fe-ste`), while mine split Latin after s, kept s+stop
onsets only in Italian and treated `ch`, `ck`, `sc` as indivisible letters. Differing words in the first
40,000: Latin 1482, Italian 378, German 548 (`diff_blind.csv`). The Latin one-off cell is a drawn value; its
difference (0.0036 before rounding) is inside 4 standard errors of the seed spread (4 x sqrt 2 x 0.0107 =
0.061), so it would pass the plan's draw rule. The Italian cell has no draw and fails exactly. The
reviewed Italian value 0.535318 is 0.0003 above the rounding line that decides 53% vs 54%.

## Unstated steps

`unstated.csv` lists each step, my blind convention, the reviewed convention, and the effect measured.
The one that matters is the onset table. The vowel set, `qu` and the 40,000-word cut do not move any of the
27 values. Every reviewed convention was adopted after the blind pass and is fitted, not an independent
confirmation. The only logged-era question, the loader, does not arise: the input is the bible text through
the shared `slot_types.bible`, and committed code reproduces the report.

## One wording note on F070

F070 says length "3.5 to 4.2". The exact symbols per unit are 3.4917 (Italian), 4.0194 (Latin) and 4.1487
(German); 4.1487 rounds to 4.1, and the 4.2 comes from rounding the printed 4.15 again. All three lie inside
the compare8 tolerance range 3.48 to 5.22. No call changes.

## How independent

- Read before the plan: the issue, AGENTS.md, results/t074.md, results/t042.md, the T074 and T042 task
  rows, F070 and F042, and the shared measure code (compare8, slot_types, numeral_tables, repeat_screen,
  the cache).
- Not opened until the blind counts were pushed (3748d9e6): scripts/t074_two_syll.py,
  scripts/t042_syllables.py, any t1534 file. I printed no header of them; I read both in full afterwards.
- T074 imports compare8, slot_types and t042_syllables. None of the exposure files named by the
  coordinator (t184_192, t156_161, t162_169, t051_uniformity, the t044 spectrum, the T110/T116, T421d and
  T055 code) is imported by T074 or by my scripts.
- The recount reimplements the reviewed conventions as switches in `scripts/t1535_recount.py`; it does not
  import the reviewed scripts. `scripts/t1535_compare.py` imports `t042_syllables` once, as a diagnostic
  after the fact, to diff syllables word by word (`diff_reviewed.csv`: 0 of 40,000 words differ in each
  language; `diff_blind.csv`: the blind differences).
- Shared library used as is, not rebuilt: compare8, slot_types, numeral_tables, repeat_screen and the
  cached Voynich and reference values. Python 3.10.0, standard library only, one process at below-normal
  priority.

## What ran

| Command | Exit | Time |
|---|---:|---:|
| `t1535_recount.py DL results/t1535/blind --reader blind` | 0 | about 25 s |
| `t1535_recount.py DL results/t1535/run --reader reviewed` | 0 | about 25 s |
| `t1535_recount.py DL results/t1535 --toggles` | 0 | 61 s |
| `t1535_compare.py DL results/t1535/{blind,run} results/t1535/diff_{blind,reviewed}.csv` | 0 | seconds |

`DL` is the checkout's `dl` folder. Run with `python3 -X utf8 -I -B`.

## Files

```
results/t1535/
  plan.md            frozen before any count
  README.md
  checks.csv         54 rows, both readers, file:line for failures
  unstated.csv       unstated steps and effects
  toggles.csv        failing cells per switch combination
  diff_blind.csv     blind vs reviewed syllables, words and unit lines
  diff_reviewed.csv  reviewed switches vs reviewed syllabifier (0 differences)
  run/               judged run: table.md, counts.csv, checks.csv, units_*.txt, syllables_*.txt
  blind/             same for the blind syllabifier
scripts/t1535_recount.py, t1535_compare.py
```
