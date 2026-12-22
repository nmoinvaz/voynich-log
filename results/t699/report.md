# T699 · Fitting the last word to the room left gives the pair B's short last word

**Favored** under the [rule](plan.md). When the B scribe always looks for a narrow spelling before breaking a line
(p 1), his last words are short by D -.277, against -.245 in ZL B (band -.294 to -.196). He keeps all 12 fitted
traits. At p .5 he reaches -.187 and misses the band by .009.

![D per seed and arm against ZL B](t699.svg)

[All tables](tables.md) · [Controls](controls.md) · [Plan](plan.md)

## D per seed and arm

D is a continuing line's last word minus the mean of its other words, in word-length SDs.

| Arm | 980 | 981 | 982 | 983 | 984 | Median | In band |
|---|---:|---:|---:|---:|---:|---:|---|
| p 0 (T595) | -0.092 | -0.046 | -0.044 | -0.100 | -0.103 | -0.092 | no |
| p .5 | -0.187 | -0.234 | -0.164 | -0.212 | -0.181 | -0.187 | no |
| p 1 | -0.277 | -0.257 | -0.296 | -0.293 | -0.218 | -0.277 | yes |

At p 1 four seeds are in the band. Seed 982 is .002 past its far edge.

## The 12 fitted traits, section B

The number of seeds, of five, on which each trait is in its Voynich band.

| Trait | p 0 | p .5 | p 1 | Reading at p 1 |
|---|---:|---:|---:|---|
| Edge MI excess | 5 | 5 | 5 | kept |
| R (edge / within-word) | 5 | 5 | 5 | kept |
| Line reset (across / within) | 5 | 5 | 5 | kept |
| Word-pair MI excess | 2 | 3 | 3 | kept |
| Near-repeat excess | 5 | 5 | 4 | kept |
| Types with a one-edit neighbor | 5 | 5 | 5 | kept |
| Halves MI / entropy | 1 | 1 | 1 | kept |
| Vocabulary drift | 5 | 5 | 5 | kept |
| Types per 10k tokens | 5 | 5 | 5 | kept |
| End lock MF | 5 | 5 | 5 | kept |
| Word-length CV | 5 | 5 | 5 | kept |
| Last-sign share R_last | 5 | 5 | 5 | kept |

The pair itself seldom holds halves MI (1 seed) or word-pair MI (2 seeds). "Kept" says little for those two: the
habit does not cost them, and does not supply them. p .5 keeps all 12 too.

## What the scribe did

| Median over seeds | p .5 | p 1 |
|---|---:|---:|
| Overruns where he looked | 1,160 | 2,528 |
| Narrow spelling fitted | 234 | 490 |
| Continuing lines ending in a respelled word | 10.2% | 21.8% |

A narrow spelling fits about one time in five. That is enough: at p 1 about one continuing line in five ends in a
respelled word, and D moves by -.185.

## Beside

| Text | Paragraph-final D | First-word D |
|---|---:|---:|
| Voynich ZL B | +0.265 | +0.148 |
| p 0 | -0.119 | +0.036 |
| p .5 | -0.127 | +0.016 |
| p 1 | -0.117 | +0.020 |

The habit does not move the two measures it is not about. Both stay short of ZL B: a paragraph's last line ends
long there and short here. A paragraph's last word stops where the text stops, not at the margin.

IT2a B reads D -.352, shorter than any arm's median.

## What this shows and does not

- The direction was built in: a narrow word at the margin is a short word. The size was not. The four tables offer a
  narrow enough spelling often enough to give B's D, and the text keeps its other traits.
- It shows that the habit is enough in this model. It does not show that the Voynich's scribe had it.
- p is one of two registered values, and the one in the band is "always".
- Section A is unchanged. There the pair still lengthens the last word (+.251, ZL A +.011, T695).

## Controls

p 0 equals T595's five B texts byte for byte and gives the same trait values and the same D as T695. ZL B gives
-.245. Every text of every arm reads back from its tables (99.0% to 99.4%). Details: [controls.md](controls.md).

Not in the plan: seed 982 of both arms was generated a second time, with identical hashes and records. D on all
non-final lines without T667's split rules tells the same story (medians -.095, -.201, -.281).

## Reproduce

Texts are not committed. Each record in `runs/` holds their sha256.

```
PYTHONHASHSEED=0 uv run --no-project --python 3.14 --with numpy==2.3.5 python -P -s -B \
  scripts/t699_run.py REPO BIBLES WORK DL OUTDIR SLOTDL P SEED    # P 0, .5, 1; SEED 980-984
python scripts/t699_controls.py REPO BIBLES WORK DL               # after the P 0 runs, before the others
python scripts/t699_report.py REPO BIBLES WORK DL
```
