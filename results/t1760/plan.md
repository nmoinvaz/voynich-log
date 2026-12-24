# T1760 plan: does a scribe pick a word's abbreviated or full form by how the previous word ended?

Issue #1366. A new test, not a recount. It is the entry-side counterpart of T1758 and of the Voynich
junction (T437). Only real manuscripts are counted. Nothing is decoded and nothing is read from the
Voynich.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1616: abbreviation by place in the line. T1736 and T1752: page leans between the two forms.
  T1747's per-page counts.
* T1756: a word's form against the previous word's form (refuted). A previous word that ends in a mark
  is an abbreviated word, so that count overlaps the "consonant" class here.
* T1758: a word's form against the next word's first letter (refuted), with its cell counts.
* No count of either form against the previous word's last letter, on any manuscript.

## Data

As T1758: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the loader
on every run that reads the corpus. No IVTFF file is read, though the assignment message names them: the
corpus is T1752's medieval manuscripts, as the issue says.

`scripts/t1760.py` imports `scripts/t1758.py` and replaces only the unit builder, the counts record and
the seeds. T1758's cells, statistic, null, gates, planting and readings run unchanged. It stops unless
these hold, besides the pins of `t1752_pool.py`:

| Reused file | SHA-256 |
|---|---|
| `scripts/t1758.py` | `b1049ac1345466b0bb79aae9fc98554fbc677d50dfe89ea4ff62ce7918c42df4` |
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

The solver was built and is not used (its last commit is 73d38a1c).

## Units

* Manuscripts: T1752's 11 (D1, D4, H1, H3, H4, H5, H7, H9, H11, H12, H13).
* Twins: T1752's, a word with at least 5 mid-line tokens of each form in lines of 4 or more words.
* Unit: a twin token with a preceding word on the same line. Line-first tokens are left out. The label
  is 1 for the abbreviated form.
* **Choice**, as T1758: every line with 2 or more words gives units. Lines of 4 or more words only are
  reported beside the verdict.
* Place: line-final, or mid-line.
* Cell: manuscript, page, twin, place. No page floor.

## Previous-word class

The class depends on the previous word alone, as written.

* **Choice**: "ends in an abbreviation mark" means that the last character after Unicode NFD is one the
  corpus counts as a mark (`t1616_marks.is_mark`): a combining mark, a superscript or private-use
  character, or one of the listed abbreviation signs. Such a word is a consonant, whatever its
  expansion ends in. So a bar over a final `e` counts as consonant.
* **Choice**: the German vowel signs that the corpus does not count as abbreviation (umlaut, ring,
  superscript `e` and `o`, accents) are taken off first, in German manuscripts only. Other combining
  marks that are not abbreviation marks are passed over.
* Otherwise the last letter: vowel if it is one of `a e i o u y`, else consonant. So a final `j` is a
  consonant, also in `ij`. The other reading is reported.
* A unit is left out if the previous word cannot be read (German lines with unequal word counts) or
  ends in a digit.

## Statistic and null

* Per cell: `a` abbreviated after a vowel, `b` full after a vowel, `c` abbreviated after a consonant,
  `d` full after a consonant, `n` their sum.
* Statistic: the Mantel-Haenszel log odds ratio, `log(sum(ad/n) / sum(bc/n))`. A positive value means
  the abbreviated form is commoner after a vowel.
* Only a cell with both forms and both classes adds to either sum.
* Null: 10,000 permutations of the forms within each cell, `random.Random(1760)`, drawn as T1758 draws
  them (the exact distribution of `a` under such permutations).
* Two-sided `p = (1 + permutations with |log OR| at or above the observed |log OR|) / 10,001`, slack
  1e-9.

## Gates, in order

1. **Counts**: per manuscript the units, the units left out, and the cells with `n`, vowel count and
   abbreviated count. These are margins. No form is set against a previous word.
2. **Size check** (negative control), from counts: 1,000 copies with no effect
   (`random.Random(17603)`), each cell's abbreviated total kept. At most 20 may have `p` below .01.
   This copies the null's own model, so it checks the code and cannot catch a dependence the model
   leaves out (see readings 3 and 4).
3. **Power forecast**, from counts (`random.Random(17601)`): 1,000 copies in which each cell's `a`
   follows Fisher's noncentral hypergeometric with log odds ratio .3. At least 970 must have `p` below
   .01. If fewer, the log odds ratio that would give 97% is found by bisection.
4. **Positive control** (`random.Random(17602)`): 20 copies planted on the tokens themselves at log
   odds ratio .3, each going through the score's own counting. At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and the manuscripts are not scored.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: the choice follows the previous word's end |
| above .05 | refuted |
| .01 to .05 | mixed |

The issue fixes no direction, so either sign can support. A hash mismatch, a bug, or a difference
between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

1. **The last letter in full**: the same cells, a chi-square of the abbreviated count over the previous
   word's last letter (10,000 permutations, `random.Random(17605)`), letters with variance under 2
   pooled. **Choice**: all words ending in a mark form one group, `*`.
2. **Mark as a third class.** A chi-square over vowel, consonant and mark in the same cells
   (`random.Random(17607)`), and the vowel against consonant ratio with mark-ending words left out.
3. **The previous word's type held** (`random.Random(17604)`): the vowel mark is shuffled among the
   previous-word types of each manuscript, each token staying beside its word.
4. **How far repeated phrases alone could reach** (`random.Random(17606)`): 200 copies in which each
   pair of twin and previous word draws its own lean, SD .6 log-odds, whatever its last letter.
5. Each manuscript alone, the pool without H1, German and Middle Dutch apart.
6. Mid-line units only, line-final only, lines of 4 or more words only, the previous word read as
   expanded where an expansion is recorded, and a final `ij` read as ending in a vowel.

Each odds ratio here has its own 10,000 permutations, `random.Random(1760)`.

## What the statistic cannot tell apart

* A choice by the previous word's last sound from a choice after particular words. Readings 3 and 4
  bear on this.
* The end of the previous word from its form: a mark-ending word is abbreviated. Reading 2 bears on
  this.
* A scribe from a transcription: most Herne pages are machine readings.
* The Herne expansions are not hand-checked. Latin scribes are not tested.
* Line-first tokens are left out, so nothing is said about a choice made across the line break.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, one process. No value depends on set order.

```
python3.14 -B -s scripts/t1760.py check
PYTHONHASHSEED=0 sh scripts/t1760_run.sh counts <dl> results/t1760
PYTHONHASHSEED=0 sh scripts/t1760_run.sh size <dl> results/t1760
PYTHONHASHSEED=0 sh scripts/t1760_run.sh forecast <dl> results/t1760
PYTHONHASHSEED=0 sh scripts/t1760_run.sh control <dl> results/t1760
PYTHONHASHSEED=0 sh scripts/t1760_run.sh score <dl> results/t1760
PYTHONHASHSEED=0 sh scripts/t1760_run.sh sides <dl> results/t1760
```

Counts, size and forecast are committed before the control, the control before the score. All steps are
then made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
