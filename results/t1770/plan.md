# T1770 plan: does the word cut at combining marks change an earlier call?

Issue #1376. A correction audit: measure only, no new bar, no power forecast. No decoding of the
manuscript.

## Hypothesis

`bible_u` (`scripts/t227_228.py`) cuts words at combining marks. Claim under test: with the cut
removed, at least one earlier call resting on the 14 affected alphabetic Bible texts changes. The 14
are Amuzgo, Arabic, Barasana, Cabecar, Camsa, Chinantec, Ewe, Farsi, Jakalteko, Kabyle, Lukpa,
Tachelhit, Tuareg and Zarma.

## Seen before this plan

Per text: combining-mark counts and word counts under both readers. No rerun value. That check found
one thing the issue does not list: the fixed reader also changes Turkish (458,136 to 450,929 words),
because lowercasing a capital dotted I leaves a combining dot, which the old reader cuts at. Burmese,
Gujarati, Hindi, Kannada, Malayalam, Marathi, Nepali, Telugu and Thai change too, but the rerun
scripts skip non-alphabetic texts.

## Fixed reader

`scripts/t1770_reader.py`. The same verse pattern as `bible_u`. The text is unescaped, NFC
normalized, then lowercased. A word is a run of letters and combining marks (category M). Choices
the issue leaves open:

- A run of marks with no letter is dropped.
- Zero-width joiners and non-joiners are not marks and still cut (Farsi).
- The reader is applied to every text, as a reader would be. Only `bible_u` is replaced. Scripts
  with their own readers keep them.

The wrapper replaces `t227_228.bible_u` and runs the committed script unchanged. It forces forked
workers so that solver jobs see the same reader.

## Stage 1 list

`stage1.md`, built by `scripts/t1770_list.py`: every finding whose task has a committed result file
naming one of the 14 texts, by finding id. 79 findings. Limits: the match is by name, and a replay
or audit is listed under its source.

## Rerun set

In this order, 11 findings: F426, F525, F408, F412, F413, F421, F435, F519, F364, F362, F363. These
are all the listed findings whose deciding value one of the 14 sets. The rest are not rerun, for the
reason `stage1.md` gives per class.

| Finding | Script | Note |
|---|---|---|
| F426 | `t402_end_lock.py` | |
| F525 | `t441a_designed_scripts.py` | None of its six panel texts changes; rerun because the issue orders it |
| F408 | `t392_cv_language.py` | |
| F412, F413 | `t394_vowels_fixed.py` | |
| F421 | `t398_backwards_vowels.py` | |
| F435 | `t411_phonetic.py` | |
| F519 | `t443_duration_budget.py` | |
| F364 | `t360_arabic_read.py` | Reads T351's committed decode and T359's committed starts |
| F362 | `t351_chunk_solve.py` | See below |
| F363 | `t359_arabic_check.py` | |

T351 skips jobs already in its output files. The files are seeded with the committed rows of every
language except Arabic and Turkish, then both phases run. The other languages' texts do not change.

Inputs: research checkout `~/Source/voynich-research` (816e49d), Bibles
`~/Source/voynich-log/dl/bible`, IVTFF files `~/Source/voynich-log/dl/ivtff` (byte-identical to the
research checkout's ZL3b and IT2a). Solver built from `solver/` at 73d38a1c. Python 3.14 standard
library only, `nice -n 10`, at most 2 processes.

## Seeds

- Scripts keep their own seeds.
- Old reader: one run at `PYTHONHASHSEED` 0.
- Fixed reader: `PYTHONHASHSEED` 0 to 4, then seed 0 again for the byte check.
- T351 and T359 seed their solver from strings, so they run at hash seed 0 only: old once, fixed
  twice.

## Controls

**Positive** (`scripts/t1770_control.py`, run and committed first). Combining marks are planted
between letters of the Latin Bible at 0.19 and 0.59 marks per word (about Camsa's and Barasana's
rates). Pass needs all of:

- unplanted Latin: the fixed reader returns `bible_u`'s word list exactly;
- each plant: the old reader returns at least 1.1 times the original word count;
- each plant: the fixed reader, after the scripts' mark-stripping step, returns the original word
  sequence exactly;
- the wrapper hands the chosen reader to the script and to a worker process.

A failure means control-failed, and nothing is rerun.

**Negative** (per finding). The old reader through the wrapper must reproduce the committed result
file. Byte-identical is expected. If it is not, but every deciding value matches at the printed
precision, the finding is scored and the difference reported. If a deciding value differs, abstain on
that finding.

## Calls

A call is what the script's own rule says, with the bar it set (`stage1.md`):

- F426: each group reaches or falls short; the positive control and the sanity check.
- F525: how many designed texts reach; the sanity check.
- F408: each mode's control passes or fails.
- F412: can reach, cannot reach, or neither.
- F413: each control passes or fails; each of the four cells.
- F421: the control, and the verdict that follows it.
- F435: the control; each key and layout.
- F519: the controls and the verdict.
- F364: each of the two tests and the verdict.
- F362: the candidate rule's outcome.
- F363: candidate stands or explained by control.

A call changes only if a fixed-reader value crosses its bar. A moved number on the same side of the
bar is reported, not counted.

## Decision rule

- **control-failed**: the positive control fails.
- **supported**: at least one call changes at all hash seeds it ran at.
- **mixed**: a call changes at some hash seeds only, and none changes at all of them.
- **refuted**: all 11 findings are rerun and scored and no call changes. The verdict covers these
  findings, not the listed ones.
- **undecided**: no call changes, but a finding could not be rerun or was abstained on.

Stop at 4 hours from the start (22:10 to 02:10) and list what is left.

## Descriptive checks (decide nothing)

- Arabic and Turkish as the solver reads them: whether the joined letter string is the same under
  both readers, and how many letters cross the 30,000-word head and tail split.
- T1767, T1768 and T1769 pick languages with `bible_u`: whether the picked set is the same.
- T646 and later scripts read T402's table: the fixed-reader top language value against each
  committed Voynich V.

## Outputs

`results/t1770/old/` and `results/t1770/fixed/` (hash seed 0), any other seed's file that differs,
`runs.tsv` (command, exit code, seconds, SHA-256), `score.md`, `README.md`.
