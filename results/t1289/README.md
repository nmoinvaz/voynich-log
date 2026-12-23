# T1289: recount of T376

## Verdict: supported

All 62 deciding checks match under the reviewed code's reading. No A+B display glyph has a swap
partner under the rule in ZL3b or IT2a, and the planted K = c control passes in both.

This is not a blind match. The first pass, from the permitted texts alone, was a few tokens off
(`blind.tsv`: ZL p 1062 against 1061, f 276 against 274, body p 198 against 197, body f 68 against 66)
and planted K on every first-line c. Its rule calls were the same as T376's. The printed figures
match only after two parse conventions and one control setting were taken from the code.

| Checks | Pass | Total |
|---|---:|---:|
| Deciding | 62 | 62 |
| Not deciding | 139 | 141 |

The two failures are not deciding, and are one value: ZL B `cph`, second partner `k`. T376 prints 62%.
The recount is exactly 0.625. The plan rounds half up (63%); T376's script rounds half to even (62%).
The tolerance was not changed. Both rows (`share` and `partner`) stay failing in `checks.csv`.

## Unstated steps

Full list with effects in `unstated.csv`. "Failing" is the number of deciding checks that fail when
that one step goes back to the blind reading.

| Step | Reviewed convention | Failing |
|---|---|---:|
| Paragraph start | `<%>`, or any locus marked `@` (ZL 4 and IT2a 2 loci lack `<%>`) | 8 |
| `<~>` | deleted, so the words on both sides join | 6 |
| Control rate | each first-line c written K with p = .8, Random(376) | 2 |
| Control text | accents, ligatures, j, k, w cleaned (no effect here) | 0 |
| Swap partners | glyphs seen in body words (no effect) | 0 |

The `@` rule treats a new unit without a paragraph mark as a paragraph's first line. It is kept here
because the task judges under the reviewed convention. No rule call changes without it.

## Draw-based figures

The plan named only the placebo as draw-based. The code shows the control is too (rate .8), so it was
judged exactly under the reviewed seed, and also set against 200 seeds of my own.

| Control, ZL | T376 | Mean of 200 seeds | SD |
|---|---:|---:|---:|
| K tokens | 852 | 860.9 | 12.4 |
| K -> c | 72% | 73.2% | 0.62 |
| next, s | 8% | 8.6% | 0.46 |

All three are within 3 SD of one draw.

F390's placebo, 1/98, reproduces with the review's seed for `p` alone. Own seed, 300 draws: `p` 1/298,
within 3 standard errors at n = 98. Pooled over all glyphs it is 1/4798, which would not be.

## Changes after results were seen

- My control first consumed a random number for every c, body lines included. The reviewed code draws
  only on first lines. Fixed; this was a bug in the recount.
- The own-seed placebo was first compared pooled over glyphs, and failed. It now compares `p`, the
  unit that gives 1/98 under the review's seed. Not deciding either way.

## Text slips

1. `findings.csv:385` (F384) and `results/t376/t376_ZL3b-n.md:5,19`, `t376_IT2a-n.md:5,19`: the control
   writes c as K at rate .8, which none of them says. "c planted as K" reads as every c, which in ZL gives
   1,050 tokens, c 73%, s 9%.
2. `findings.csv:391` (F390): the placebo's "1/98 false positives" is for `p` only. The other 15 glyphs
   gave 0/100 each, so all glyphs give 1/1598.

Already recorded by F1115 (`findings.csv:1116`): "a planted class gives no single partner" is too
broad, and "f likewise" is loose for ZL f.

## What ran

Order: plan `67e1d6d4`, blind pass `bdd0fa97`, then T376's and T375's code, their helpers and
`scripts/t1032_x376*.py` were read. Nothing of theirs was imported or run. The F390 row and F1115
were the only other ledger text used. Data: `~/Source/voynich-log/dl`, hashes checked by the script.

| Command (`nice -n 10 python3.14 -I -B`) | Exit |
|---|---:|
| `scripts/t1289_recount.py > results/t1289/blind.tsv` | 0 |
| `scripts/t1289_checks.py > results/t1289/run1.log` | 0 |
| `scripts/t1289_checks.py <scratch>/run2 > <scratch>/run2/run1.log` | 0 |
| `cmp` of `checks.csv`, `unstated.csv`, `run1.log` between the two runs | 0 |

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac with Python 3.14.
