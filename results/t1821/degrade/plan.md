# T1821 part B plan: gate dry run and forecast (issue #1429)

A build task. It fixes how T1820's window decides. No manuscript text is read. Written and pushed before any value it
judges. Steps the issue leaves open are chosen here and marked "chosen".

## Data

| Item | Source |
|---|---|
| Tune cipher | T580 B seed 900, `results/t587/t580_B_units.jsonl`, first 23,000 words, lines kept |
| Lexicon and word splitter | `dl/bible/Latin.xml` |
| Timm text | `dl/timm_gen` jar, shipped settings with `text.lines_to_create=2700` (amended, below), first 23,000 words |
| Solver | `gibbs_t1801/` unchanged, round 2's schedule and moves: T0 5, 1,000 sweeps, 200, 50, 10 swaps |
| Letter model | `bible_letters(dl/bible, "Latin", "tail")`, as T1801 |

## Lexicon share

`scripts/t1821_score.py`, written to T1820's definition. T1820 had pushed its plan but no scorer when this was
written.

* Training words: a-z verse words after the first 30,000, without the two control passages (56,000 letters from the
  start of Romans and of Hebrews). The lexicon is their word types.
* The letter stream is cut by exact Viterbi search under an order-5 character model with the space as a symbol
  (backoff weight 2). The splitter does not see the lexicon. Chosen: the whole text is one stream.
* Share: among tokens of 3 or more letters, the fraction in the lexicon. Chosen: no u/v folding.

## Degraded keys

* True key: each unit's commonest true letter. Units are (role, glyphs), and the tune cipher's own splits are given.
* Chosen: "letters right" is the share of the text's letters read right. For seed s, units are taken in the order of
  `random.Random("1821-degrade-s")` and given a wrong letter, drawn by the plaintext's letter frequencies, while the
  letters lost stay within the level's budget. Levels 50, 60, 70, 80, 90; seeds 1, 2, 3.
* Splits are true at every level. A blind run also splits words wrong, so the levels are optimistic.

## Decoys

* `shuffle` (chosen, as T1810): within each line, units of one role are permuted among that role's slots,
  `random.Random("1821-shuffle")`. One text, three solver seeds.
* `timm`: one text, three solver seeds. Unit count (chosen, as T1820): 23,000 words, as the tune cipher.
* Seeds 1 to 3, 8 restarts each, restart seed the first 8 bytes of `sha256("1821-{arm}-{seed}-{restart}")`.
  The kept state has the highest joint. Its letters give the lexicon share; joint per unit is joint over letters.

## Controls, run and committed first

| Id | Check | Bar |
|---|---|---|
| P1 | The Timm jar with shipped settings rebuilds the shipped text, `#` lines aside | identical |
| P2a | The true key reads the tune cipher's own letters | share of letters right at least .999 |
| P2b | Lexicon share of the tune plaintext against the Romans passage cut to the same length | differ by at most .05 |
| P3 | The solver built here replays `results/t1801/round2/states/blind_seed5.txt` | byte-identical |
| N1 | Tune plaintext with its letters shuffled, `random.Random("1820-n1")` | share lower by more than .05 |

A failed control stops the run: control-failed.

## Statistics and forecast rules

* **Screen margin.** At level a and seed s: share(a, s) minus the highest decoy share over both decoys and all three
  solver seeds. A level is caught when the margin is at least .15 for all three seeds. The screen's lowest accuracy is
  the lowest caught level with every higher level caught. The .15 crossing between two levels, linear on the mean share,
  is reported and decides nothing.
* **Half the control's share.** The stand-in for the control's share is the lexicon share of T1801's blind reading of
  the tune cipher (seed 5, .9078 of letters). A level meets it when its share is at least half.
* **Joint per unit.** The best decoy's is reported. T1810's margin is an input still to come from
  `results/t1810_forecast.md` on the default branch.
* **Confirmation.** r = the confirmation's transfer share over its fit share, from part A's
  `results/t1821/transfer.json`. At level a: share(a) * r must be at least .8 * share(a), and must exceed the best decoy's
  share on the same folios by .15. Chosen: the decoys' share there is taken unchanged from their fit, which is the
  stricter reading.
* **Weakest effect.** The smallest margin over seeds at each level.
* **Information, decides nothing:** lexicon shares of T1801's and T1810's blind readings of the tune cipher and its
  noisy copy.

## Verdict rule

* **control-failed:** a control fails.
* **refuted:** the true key itself does not beat the best decoy by .15.
* **supported:** the true key and the 90% keys of all three seeds beat it by .15.
* **mixed:** the true key does and a 90% seed does not.
* **undecided:** a value cannot be computed. A crash or wrong value in the code is a bug: stop and report.

No bar changes after a value is seen.

## Reproducibility

Degraded keys and scores are run twice and compared, and under `PYTHONHASHSEED` 0 to 4. Each decoy's kept restarts are
solved a second time and compared byte for byte. The other restarts are solved once. At most 2 processes, `nice -n 10`.

## Scorer switch, before any decoy was scored

T1820 pushed its scorer (commit 75eb01f8, unchanged at 36094fba) after the degraded keys were first scored. `scripts/t1821_score.py` now loads
it from 36094fba, as the task asks. The first scores, by this task's own implementation of the same definition, are
in the history at 83eb5ee6. No bar changes.

## Amendment before any decoy restart: Timm's length

The first solve stopped before any restart (exit 1, in `log/exits.txt`): 2,400 lines of Timm text, T1820's setting for
its smaller parts, hold fewer than 23,000 words. The generator now writes 2,700 lines, cut to 23,000 words.

## T1820 merged, before any decoy was scored

The scorer is now read from main (01d60257; its two files are those of 36094fba). T1820 found that the solver's reader
gives each word type one parse of one or two letters, so a perfect key on its Latin control reads 96.2% of units and
scores .860 (`results/t1820/README.md`). The forecast states that ceiling beside rule (2)'s half and in the weakest
effect, and gives the degraded-key shares against it, as information. No bar changes.

## Part A's transfer holds letter accuracy only, before any held-out lexicon share

`transfer.json` (part A, e771794b) gives letters right on the held-out 20%, not a lexicon share. So r is computed here:
the lexicon share of part A's pushed `heldout_letters.txt` over that of its kept fit state's letters, both read with
`git show`. No rule or bar changes.
