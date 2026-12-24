# T1621: title words against later paragraph openers

**Verdict: control-failed.** On Dioscorides poured into the herbal layout, chapter-first words
are odd more often than later paragraph openers, but p is .033 and the bar was .01. The
manuscript was not scored. Nothing here favors a plant name or a display script.

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---:|---|
| Control difference, title minus openers | +8.8 points | above 0 | yes |
| Control p | .033 | below .01 | **no** |
| IT2a difference and p | not computed | above 0, p below .01 | not reached |

| Control set | Pages | Openers | Odd title words | Odd openers | p |
|---|---:|---:|---:|---:|---:|
| Dioscorides poured | 84 | 109 | 12 (14.3%) | 6 (5.5%) | .033 |

The direction is the one T1402 found (chapter-first 12.0% against 4.9% elsewhere). The test is
too small to show it: 63 of the 84 pages have only one later opener.

ZL3b, exploratory in the issue, was not scored either. Oddness for A and B separately was not
computed. T1618's ZL3b row (title words 17.2% against 4.9% of all other words) is unaffected.

## The issue's wording, and why the other reading does not decide

The issue says the null "swaps the title label with a random later opener within each page".
Read literally the title can never keep its label. Under that reading the control passes
(p .0001). The plan, pushed before any value, chose a permutation in which the title may keep
its label, as T373 did.

The check below was added after the control. It gives the title label to a random word on each
control page, so there is nothing to find, and counts how often each reading still reaches
p < .01 (exact p, 2,000 relabelings, `calib.txt`).

| Reading | Exact p, control | p < .01 with random labels |
|---|---:|---:|
| title may keep its label (deciding) | .031 | 0.9% |
| literal: label always moves | 0 | 24.1% |

The literal reading calls a random label significant one time in four. Its pass is not evidence.

## Title words and gallows (not deciding, no oddness score)

Share of words beginning k, t, p or f, on eligible pages (`describe.txt`).

| File | Clean | Language | Eligible pages | Title words | Later openers |
|---|---|---|---:|---:|---:|
| IT2a | six flags | A | 25 | 100.0% | 75.0% |
| IT2a | six flags | B | 11 | 100.0% | 88.2% |
| IT2a | six flags | A and B | 36 | 100.0% | 79.6% |
| IT2a | own marks only | A and B | 91 | 92.3% | 76.8% |
| ZL3b | six flags | A | 18 | 100.0% | 87.5% |
| ZL3b | six flags | B | 9 | 100.0% | 100.0% |
| ZL3b | six flags | A and B | 27 | 100.0% | 91.4% |
| ZL3b | own marks only | A and B | 71 | 85.9% | 88.4% |

For a later test:

- With the planned cleaning, IT2a has 36 eligible pages and ZL3b 27, under the floor of 30.
- IT2a title words begin with a gallows more often than later openers do. The hypothesis takes
  the two to share one display style, which this does not show for that file.

## What the plan got wrong

- It planned a reproduction of T1618's herbal row "before scoring IT2a". No scoring happened,
  so the check was not run and the oddness wrapper it describes was not written.
- It did not estimate the control's power. The control is much smaller than T153's: 109
  comparison words, not every other word of the text.

`calib.txt` and `describe.txt` were both added after the control's result.

## Commands

From the worktree root, Python 3.14. `<research>` is a voynich-research checkout, `<dl>` the
download folder.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1621_control.py <research> <dl> <scratch> results/t1621/control.txt` | 0 |
| `sh scripts/t1621_run.sh <research> <dl> <scratch>` | 0 |

`t1621_run.sh` writes the three outputs, repeats them under `PYTHONHASHSEED` 0 to 4 and
compares each with `cmp`. All were identical, and `control.txt` equals the copy committed first.
