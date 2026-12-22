# T458 plan: two published tests against copied-and-modified text

Written before any scoring. Only the papers, the code, the sample lengths and the published output
files were read first.

## Question and process

A scribe has his unfinished page in front of him. He looks up a few lines, picks a word, changes a
sign or two, writes it and goes on. Timm and Schinner's self-citation generator is that habit. Do two
published tests separate the Voynich from it?

- **Classifier** (Gaskell & Bowern 2022): random forest on 42 text measures, trained on volunteers'
  invented gibberish against meaningful texts, at 200 words.
- **Signatures** (Parisel 2026, v2): (1) share of word boundaries going from an end-type to a start-type
  grapheme, (2) graphemes over 100:1 at both word ends, (3) information across the boundary, (4) shape
  of the word-initial frequency curve.

Falsified if either test puts the Voynich and self-citation text on opposite sides. The tests are of
no use for this question if both give the same answer. Both outcomes are reachable.

## Rule from the issue, unchanged

Run self-citation text through both tests at 200 and 1,000 words. Positive control: the classifier
must call it gibberish at 200 words. Report the generator's signature count. The tests can
discriminate only if the generator scores <= 2 of 4 while the Voynich scores more.

## Premises checked

- Gaskell and Bowern publish **no held-out accuracy**. Their R script prints accuracy on the training
  rows, which is near 100% for any forest of full trees, and the paper gives no number. Controls C1-C3
  replace the comparison.
- **No gibberish sample reaches 1,000 words**: 0 of 38, longest 482, median about 280. The classifier
  cannot be trained at 1,000 words. It **abstains** there.
- Their sampler takes random runs of lines and starts again at a random line when the document ends.
  A 280-word sample therefore repeats lines inside most 200-word draws; a long text almost never does.
  Control C4 asks whether the classifier detects short documents instead of gibberish.
- Parisel's code is public and defines each signature exactly. The generators in the paper are
  scored on 37,000 words in one piece, but the Voynich reference is the mean of 10 pieces of about 1,000
  (A) or 2,000 (B) words. Information counted from few boundaries is too high, so signature 3 depends on
  size. Everything here is compared at equal size.

No downloaded code is run. Both tests and the generator are rewritten from reading the sources.

## Texts

| Text | Units |
|---|---|
| Self-citation | Timm's program ported to Python, his default settings, 10 seeds (19 and 1-9). Port check: seed 19 must equal the archive text word for word |
| Voynich, classifier | ZL3b paragraph lines, A and B, EVA letters as in the authors' "EVA Basic" |
| Voynich, signatures | RF1b-e with Parisel's parser and folio map |
| Languages, signatures | Latin, Italian and German Bible, one verse per line |

If the port check fails, only the archive text (seed 19) is used and the seed spread is reported missing.

## Classifier

**P, the published form, decides.** Text measures are means over 100 random 200-word draws. The forest is
trained on the authors' published rows (74 meaningful, 38 gibberish): 10,000 trees, 6 measures per split,
full depth. Score = share of trees voting "meaningful". Below .5 = called gibberish.

**W, the clean form, is the check.** One contiguous run of lines of at least 200 words from each
document, never wrapping: gibberish samples of 200 words or more (31) and meaningful texts in Latin script.
20 random draws of one run per document, 500 trees each. Voynich and generator are scored on every
non-overlapping run.

Held-out scoring keeps one language (all its texts) or one writer on one side. The authors' own three
samples count as one writer, as do the DA samples. 10 folds, 5 repeats, 2,000 trees for P.

| Control | Pass |
|---|---|
| C1 published outcome | forest on the published rows calls all 5 published Voynich rows gibberish, and DC_18 is the gibberish sample with the highest score |
| C2 measures | against the published rows (gibberish, Voynich, Latin-script texts), at least 38 of 42 measures have r >= .95, or an error no more than 1.5 times that between the authors' own two runs (`metrics_paperv1.csv`, `metrics_enciphered.csv`) |
| C3 held-out accuracy | R = balanced held-out accuracy with the published rows, R >= .75; with my measures on the same texts within .05 of R |
| C4 document length | each Latin-script meaningful text cut to the length of a random gibberish sample, scored held out: balanced accuracy still >= .75 |
| C5 issue's control | self-citation text called gibberish at 200 words: median score of the 10 seeds < .5, and at least 8 of 10 seeds < .5 |
| C6 W's own accuracy | balanced held-out accuracy >= .75, else W abstains |

C1, C2, C3 or C5 failing makes the classifier half control-failed, and the Voynich is not scored with
it. C4 failing means P partly measures document length: its calls are reported, and W decides if C6
and C5 (on W's runs: at least half of all runs in at least 8 of 10 seeds called gibberish) pass.

**Tells apart** if the self-citation text is called gibberish and Voynich A and B are both called
meaningful. **Does not** if A and B are both called gibberish. Otherwise mixed.

Spread: P also on contiguous blocks of about 2,000 words (each manuscript section and seed), W on all
runs. Blocks of one manuscript or one seed are not independent; ranges are given by section and by seed.

## Signatures

Parisel's checks as in his `verifier.py`: (1) within 15 points of the reference and inside 50-98%;
(2) present if the reference has it, absent if not; (3) .5 to 2 times the reference and at least .10;
(4) not "Plateau" when the reference is not. Words of one letter are dropped from every text, as his
parser does for the manuscript.

S0. Reproduce his calibration from RF1b-e: A 71.0%, .5856 bits, 3 and 3 extremes, R2 .863, CV 1.45, 9,892
words; B 64.3%, .4980, 3 and 7, .805, 1.53, 19,640 words. Tolerance: one unit in the last digit. Also
his English control (31.4%, 1.2594 bits, 2/4). Failure stops this half.

| Size | Generator and Voynich units | Reference |
|---|---|---|
| native | corpus of the dialect's length in 10 pieces, signature 2 on the whole | published |
| 1,000 words | whole-line runs of 1,000 words, all signatures on the run | Voynich runs of the same size |
| 200 words | whole-line runs of 200 words | Voynich runs of the same size |

Runs are combined as he combines pieces: mean for 1 and 3, most common shape for 4, signature 2 present
if at least half of the runs have it. The generator's count is the median over seeds, with the range.
The Voynich is scored on leaves its reference did not use: odd leaves against even and even against
odd; its count is the lower of the two. At native size it is 4/4 by construction, and is not evidence.

Power check at each size: the three Bibles. If two or more score above 2, the count does not separate
even plain language from the Voynich at that size, and the size is untestable. Signature 3 is marked
uninformative at a size if the Voynich with words shuffled inside lines (his own null) still passes it.

**Tells apart** at 200 or 1,000 words if the generator's median count is <= 2 against both dialects and the
Voynich's count is higher in both. **Does not** if the generator's median is >= 3 against both. Else mixed.

## Verdict

- Favored (the tests can discriminate): either half tells them apart with its controls passed.
- Refuted: both halves run with controls passed and neither does.
- Control-failed or untestable by half as above. Anything else undecided.

Exploratory, outside the rule: separation of scores (AUC) between generator and Voynich blocks;
signature 3 minus its shuffled value; the Voynich scored in one piece as Parisel scored his generators;
which measures drive the calls.
