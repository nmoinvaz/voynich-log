# T1821 forecast: how the T1820 window decides

Fixed before any manuscript run, from development runs only: the T580 tune cipher, two decoys and part A's held-out
reading of the tune cipher. No manuscript text was read. Plan: [t1821/degrade/plan.md](t1821/degrade/plan.md). Commands
and exit codes: [t1821/degrade/README.md](t1821/degrade/README.md). Numbers: [t1821/degrade/summary.json](t1821/degrade/summary.json).

Lexicon share is read by T1820's scorer (`scripts/t1820_score.py` on main, 01d60257), loaded by `scripts/t1821_score.py`.
An earlier version of this task's own scorer gave identical values on all 19 degraded and blind readings.

## The rules

As issue #1429 states them:

1. **Power.** A letter model and key whose planted control reads under .80 letters blind is out of the window.
2. **Screen, on the fit folios.** A cell passes when its highest-joint reading's lexicon share beats every decoy of its
   language by .15, reaches half its control's share, and its joint per unit beats the best decoy's by T1810's margin.
   At most the 5 highest passing cells go on.
3. **Confirmation, on T1820's reserved folios.** The cell's units and key, held fixed, read the reserved text through
   `scripts/t1821_apply.py`. Its lexicon share must reach .8 of its fit share and beat every decoy's key read on the same
   folios by .15.

Inputs to rule 2:

* **T1810's margin is -.191** (`results/t1810_forecast.md`, 55751638, its repeat run not yet finished). It is below
  zero, so a cell meets the joint clause at up to .191 under the best decoy. See Strongest competitor.
* **The reader's ceiling is .860, not .929** (`results/t1820/README.md`, "Limits of the reader"). The solver gives each
  word type one parse of one or two letters, so a perfect key on T1820's Latin control reads 96.2% of units and scores
  .860. Half of a control at that ceiling is .430.

## Gate dry run

![Lexicon share against letters read right](t1821/degrade/shares.svg)

Keys of the tune cipher degraded at random, true word splits kept. The margin is the share minus the best decoy's, .282.

| Letters right | Share, seeds 1 to 3 | Margin, weakest seed | Of the .860 ceiling, weakest seed | Screen .15 | Half of .723 | Half of .860 |
|---:|---|---:|---:|---|---|---|
| 50% | .175, .180, .184 | -.107 | .203 | no | no | no |
| 60% | .216, .213, .213 | -.069 | .247 | no | no | no |
| 70% | .265, .279, .256 | -.026 | .298 | no | no | no |
| 80% | .357, .367, .346 | +.063 | .402 | no | seed 2 only | no |
| 90% | .531, .530, .522 | +.240 | .607 | yes | yes | yes |
| true key | .926 | +.644 | 1.077 | yes | yes | yes |

* **Lowest accuracy the screen catches: 90% of letters**, the lowest tested level that clears .15 on all three seeds.
  On the mean share the .15 crossing lies at 84.4%.
* The stand-in for the control's share is T1801's blind reading (.908 of letters, share .723). Half of it, .362, is
  crossed at 80.3% on the mean. Half the ceiling, .430, is crossed at 84.3%.
* The true key exceeds .860 because its word splits are the cipher's own, not the reader's one parse per word type.

**Lowest accuracy the confirmation catches: 90% of letters.** Part A's key, fit on 18,408 words of the tune cipher and
held fixed on the other 4,592, reads them at 1.001 of its fit letter accuracy (e771794b). Its lexicon share is .715 on
the fit words and .713 on the held words, so r = .996, computed here from part A's pushed readings. r is above the .8
floor. With r applied to each degraded share and the decoys' shares unchanged, the weakest margin is +.062 at 80% and
+.238 at 90%.

**Blind readings behave better than random degradation** (information, decides nothing):

| Reading | Letters right | Share | Margin over the best decoy |
|---|---:|---:|---:|
| T1801, clean tune cipher | .908 | .723 | +.441 |
| T1810, clean tune cipher | .907 | .723 | +.441 |
| T1810, noisy copy | .733 | .477 | +.195 |

A solver's errors leave more whole words right than errors spread at random over units. A real reading at 73% of letters
cleared the screen's margin. That is one reading, so the 90% above stays the stated figure. Rule 1 puts any control under
80% out of the window in any case.

## Strongest competitor

Each decoy was solved blind, 8 restarts at each of 3 seeds. The row is the highest-joint restart.

| Decoy | Seed | Lexicon share | Joint per unit |
|---|---:|---:|---:|
| shuffle: units shuffled within lines | 1 | .282 | -5.774 |
| shuffle | 2 | .259 | -5.737 |
| shuffle | 3 | .265 | -5.825 |
| timm: generator text | 1 | .277 | -5.904 |
| timm | 2 | **.282** | -5.902 |
| timm | 3 | .280 | -6.047 |

* **Lexicon:** the best decoy shares .282. A Latin cell needs at least .432 to beat it by .15. Over all 48 restarts the
  highest share is .300.
* **Joint per unit: by T1810, this clause cannot reject a decoy.** The margin is -.191. The best decoy here reads
  -5.737, so the clause asks only for -5.928, which five of the six kept decoy readings meet. **The two lexicon-share
  clauses carry the screen.**
* T1810 noted after its run that the letter model's log probability per unit separated its arms: every success was at
  least -2.388 and every other restart at most -2.500. It is a candidate a later task could fix in advance. It is not a
  rule here.

## Weakest effect over seeds 1 to 3

| Letters right | Smallest screen margin | Smallest confirmation margin | Smallest share | Of the .860 ceiling |
|---:|---:|---:|---:|---:|
| 80% | +.063 | +.062 | .346 | .402 |
| 90% | **+.240** | **+.238** | .522 | .607 |

* At 90% the weakest seed clears the screen's .15 by .090. At 80% it misses it by .087.
* **Against the ceiling:** a perfect key read by the solver's reader scores .860, which leaves +.578 over the best decoy.
  A 90% key with true splits reaches .61 of that ceiling, and an 80% key .40. A control's share sits at or under .860, so
  its half sits at or under .430.
* So the window is built to catch a reading of about 85 to 90% of letters or better. A cell that fails does not show
  that a weaker reading is absent.

## Limits

* One tune cipher and Latin only. The other nine letter models have no measured decoy share or ceiling.
* Degraded keys keep the true word splits, and their wrong letters are spread at random over units.
* The 50 to 90% keys were not passed through the solver's one-parse reader.
* The `shuffle` decoy permutes units within lines, as this task states. T1820's window shuffles words within lines,
  whose share this dry run did not measure.
* T1820's Timm dry runs read .278 and .270, against .277 to .282 here.
* The confirmation's r comes from held-out text of the same cipher, not from reserved folios. Decoy keys were not read
  on held-out text; their shares are taken unchanged.
