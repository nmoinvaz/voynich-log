# T1326: recount of T332 (issue #929)

**Verdict: supported.** Under the reviewed code's conventions every deciding value of T332 and F356 matches under the issue's tolerance, and the call (stripped z < 3, refuted) follows.

The blind first pass did not match. The match rests on conventions taken from the code, one above all: the null is a plain shuffle within stratum.

| Value | T332 | Recount | Tolerance | Pass | Blind first pass |
|---|---:|---:|---:|---|---:|
| pairs | 553 | 553 | exact | yes | 577 |
| openings | 3,311 | 3,311 | exact | yes | 3,312 |
| z stripped | -0.59 | -0.592 | 0.208 | yes | -1.126 |
| z whole word | -0.39 | -0.437 | 0.201 | yes | -1.487 |

One check fails under the tighter wording of the run brief (3 standard errors of the own draws, 0.044): z whole word differs by 0.047. plan.md fixed before any count that the issue's rule decides. The tolerance was not changed.

The planted and negative controls (results/t332.md:7-12) are out of scope and were not run.

## Runs

From the worktree root, Python 3.14, one process:

```sh
nice -n 10 python3.14 -I -B scripts/t1326_first_pass.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1326/first_pass
nice -n 10 python3.14 -I -B scripts/t1326_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1326
```

All exited 0. The recount ran twice (the second time into a scratch folder); the four CSV files and the log compared equal with `cmp`.

## Unstated steps

unstated.csv lists every step. Rows with numbers switch one convention back to the first-pass reading, the rest unchanged.

| Step switched to first-pass reading | Pairs | z stripped | z whole word |
|---|---:|---:|---:|
| none (reviewed convention) | 553 | -0.592 | -0.437 |
| no pair left in place in the null | 553 | -1.162 | -1.376 |
| mid-line words exclude line-final | 573 | -0.368 | -0.611 |
| apostrophe words kept | 561 | -0.745 | -0.552 |
| fRos pages kept | 554 | -0.488 | -0.583 |
| paragraphs from `<%>` to `<$>` | 553 | -0.549 | -0.420 |

The other switches in unstated.csv leave z unchanged. Stripped z stays below 3 in every row, so the call does not depend on these.

"Without self pairs" (T332's task row) reads most naturally, to this runner, as excluding the observed pairing. The code instead forbids pairing a word with itself, which cannot happen across a line break, so the check never fires. Under the first-pass reading both z values would fail.

## Exploratory

Run after seeing results. With the code's 500 draws and seed 5 this implementation gives -0.586 and -0.395, which round to T332's -0.59 and -0.39.

## Text slips and cautions

* findings.csv:357 (F356, caveats): "never occurs mid-line". The code counts a line-final occurrence as mid-line; the test is "never occurs after the first word". Read literally it gives 573 pairs.
* tasks.csv:333 (T332) and results/t329.md:3: "without self pairs" / "no self pairs" does not exclude the observed pairing, and the check never changes a shuffle on the manuscript pairs.
* results/t332.md:3, F356 and STRUCTURE.md:42 omit that 316 of the 553 pairs are alone in their stratum, so the null moves only 237 of them.
* scripts/t329_strip_margin.py:58: the planted control shuffles within paragraph only, not within paragraph and last-line flag like the manuscript pairs at line 25. Its power figure (4.99) is therefore not measured under the manuscript's null. Read from the code, not rerun.
* STRUCTURE.md:42 ("It does not run on hidden under the opening glyph either") and F356 ("the line break stops the junction outright") state more than a null result on 553 of 3,311 openings shows.
