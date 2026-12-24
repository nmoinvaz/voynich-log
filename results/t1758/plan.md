# T1758 plan: does a scribe pick a word's abbreviated or full form by how the next word begins?

Issue #1364. A new test, not a recount. It is the ordinary-scribe version of the Voynich junction
(T374). Only real manuscripts are counted. Nothing is decoded and nothing is read from the Voynich.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1616: abbreviation by place in the line. T1736 and T1752: page leans between the two forms, and
  their carry-over from page to page. T1747's per-page counts and variances.
* No count of either form against the next word, on any manuscript.

## Data

As T1752: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the
loader on every run that reads the corpus. No IVTFF file is read, though the assignment message names
them: the corpus is T1752's medieval manuscripts.

`scripts/t1758.py` imports `scripts/t1752_pool.py`, which checks the hashes of the scripts and results
it reuses. It stops unless these two also hold, and unless each manuscript's counts equal T1747's.

| Reused file | SHA-256 |
|---|---|
| `scripts/t1752_pool.py` | `95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c` |
| `results/t1752/manuscripts.json` | `a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3` |

The solver is not used (its last commit is 73d38a1c).

## Units

* Manuscripts: T1752's 11 (D1, D4, H1, H3, H4, H5, H7, H9, H11, H12, H13).
* Twins: T1752's, a word with at least 5 mid-line tokens of each form in lines of 4 or more words.
* Unit: a twin token with a following word on the same line. The label is 1 for the abbreviated form.
* **Choice**: every line with 2 or more words gives units. T1752's floor of 4 words belonged to its
  token, which the issue's unit replaces. The 4-word floor is reported beside the verdict.
* Place: line-first, or mid-line (any later word that has a follower).
* Cell: manuscript, page, twin, place. No page floor: a thin cell just weighs little.

## Next-word class

The class depends on the next word alone.

* The next word's first letter after Unicode NFD: vowel if it is one of `a e i o u y`, else consonant.
* **Choice**: if the next word is abbreviated and its expansion is recorded, the letter is the
  expansion's. That is how the word begins, whatever sign it was written with. The reading by the
  written word is reported.
* **Choice**: a unit is left out if the next word cannot be read (German lines with unequal word
  counts) or begins with an abbreviation sign or a digit.
* `j` and `v` are consonants, as the rule's list says, although scribes often write them for initial
  `i` and `u`. The other spelling is reported.

## Statistic and null

* Per cell: `a` abbreviated before a vowel, `b` full before a vowel, `c` abbreviated before a
  consonant, `d` full before a consonant, `n` their sum.
* Statistic: the Mantel-Haenszel log odds ratio, `log(sum(ad/n) / sum(bc/n))`. A positive value means
  the abbreviated form is commoner before a vowel.
* Only a cell with both forms and both classes adds to either sum.
* Null: 10,000 permutations of the forms within each cell, `random.Random(1758)`. **Choice**: they are
  drawn as the exact distribution of `a` under such permutations (hypergeometric in each cell, cells
  with equal margins drawn together as a multinomial). The self-test compares this with shuffled labels.
* Two-sided `p = (1 + permutations with |log OR| at or above the observed |log OR|) / 10,001`, slack
  1e-9.

## Gates, in order

1. **Counts**: per manuscript the units, the units left out, and the cells with `n`, vowel count and
   abbreviated count. These are margins. No form is set against a next word.
2. **Size check**, from counts: 1,000 copies with no effect (`random.Random(17583)`), each cell's
   abbreviated total kept. At most 20 may have `p` below .01. This copies the null's own model, so it
   checks the code and cannot catch a dependence the model leaves out (see the last reading below).
3. **Power forecast**, from counts (`random.Random(17581)`): 1,000 copies in which each cell's `a`
   follows Fisher's noncentral hypergeometric with log odds ratio .3. At least 970 must have `p` below
   .01. If fewer, the log odds ratio that would give 97% is found by bisection.
4. **Positive control** (`random.Random(17582)`): 20 copies planted on the tokens themselves. In each
   cell the same number of tokens stays abbreviated, drawn so that the log odds ratio is .3, and the
   copy goes through the score's own counting. At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and the manuscripts are not scored. There is no separate
negative control: the size check is it.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: the choice follows the next word |
| above .05 | refuted |
| .01 to .05 | mixed |

The issue fixes no direction, so either sign can support. A hash mismatch, a bug, or a difference
between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

1. **The first letter in full**: the same cells, the next word's first letter (10,000 permutations,
   `random.Random(17585)`). Statistic: sum over letters of `(O - E)^2 / V` of the abbreviated count,
   letters with `V` under 2 pooled.
2. **The next word's type held.** Adding the next word to the cell leaves no contrast, since a word has
   one first letter. **Choice**: instead each token keeps its next word and the vowel or consonant mark
   is shuffled among the next-word types of its manuscript (10,000 times, `random.Random(17584)`). The
   statistic is `a` minus its expectation, summed over cells. This asks whether vowel-initial words
   differ from an equally large set of words picked at random.
3. **How far repeated phrases alone could reach** (`random.Random(17586)`): 200 copies in which each
   pair of twin and next-word type draws its own lean, SD .6 log-odds, whatever its first letter. Each
   cell keeps its abbreviated total. Counted: copies with the Mantel-Haenszel normal test below .01.
4. Each manuscript alone, the pool without H1, German and Middle Dutch apart.
5. Line-first units only, mid-line only, lines of 4 or more words only, the next word read as written,
   and initial `j` before a consonant and `v` before a consonant read as `i` and `u`.

Each odds ratio here has its own 10,000 permutations, `random.Random(1758)`.

## What the statistic cannot tell apart

* A choice by the next word's first sound from a choice by particular phrases. Reading 2 and 3 bear on
  this.
* A scribe from a transcription: most Herne pages are machine readings, whose language model may read an
  abbreviation by its context.
* The Herne expansions are not hand-checked. Latin scribes are not tested.
* A line-end unit is left out, so nothing is said about a choice made across the line break.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, one process. No value depends on set order.

```
python3.14 -B -s scripts/t1758.py check
PYTHONHASHSEED=0 sh scripts/t1758_run.sh counts <dl> results/t1758
PYTHONHASHSEED=0 sh scripts/t1758_run.sh size <dl> results/t1758
PYTHONHASHSEED=0 sh scripts/t1758_run.sh forecast <dl> results/t1758
PYTHONHASHSEED=0 sh scripts/t1758_run.sh control <dl> results/t1758
PYTHONHASHSEED=0 sh scripts/t1758_run.sh score <dl> results/t1758
PYTHONHASHSEED=0 sh scripts/t1758_run.sh sides <dl> results/t1758
```

Counts, size and forecast are committed before the control, the control before the score. All steps are
then made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
