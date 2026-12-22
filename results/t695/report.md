# T695 · The best scribe pair does not shorten B's last word as the Voynich does

**The pair misses** under the [rule](plan.md). Its B ends lines at D -.092, against -.245 in ZL B.
Its A lengthens the last word (+.251) where ZL A does not (+.011). T649's arm c misses too.
Timm's generator shortens the last word more than ZL B (-.391).

![D per seed for each generator against the Voynich bands](t695.svg)

[All tables](tables.md) · [Controls](controls.md) · [Plan](plan.md)

## Reading

D is a continuing line's last word minus the mean of its other words, in word-length SDs.

| Text | Hand | Median D | Seed range | Band | Reading |
|---|---|---:|---|---|---|
| Voynich ZL | A | +.011 | — | -.089 to +.111 | |
| Voynich ZL | B | -.245 | — | -.294 to -.196 | |
| Pair (T595) | A | +.251 | +.213 to +.281 | -.089 to +.111 | **misses** |
| Pair (T595) | B | -.092 | -.103 to -.044 | above -.1 is a miss | |
| Arm c (T649) | A | +.172 | +.119 to +.310 | -.089 to +.111 | **misses** |
| Arm c (T649) | B | +.031 | +.010 to +.063 | above -.1 is a miss | |
| Timm, own paragraphs | none | -.391 | -.416 to -.320 | B's bands | **partial**: past B's band |

- **The pair's miss in B is narrow.** Its median is .008 from "partial", and four of five seeds are
  above -.1. B does shorten a little, at 38% of the Voynich's size, and four of five page intervals
  exclude zero.
- **A goes the wrong way.** All five seeds are far above the band. T595's twelve traits do not
  include this measure.
- **Timm has no A or B.** It was read against B's bands. It is outside A's band. Its -.391 is near
  IT2a B's -.352, but the rule uses ZL.
- **So the trait is not tied to the pair's line-end habits.** The hypothesis fails.

## Beside, not in the rule

Medians over seeds. Raw is D on every non-final line, without T667's split rules.

| Text | Hand | D | Raw D | Paragraph-final D | First-word D |
|---|---|---:|---:|---:|---:|
| Voynich ZL | A | +.011 | — | +.465 | +.181 |
| Voynich ZL | B | -.245 | — | +.265 | +.148 |
| Pair | A | +.251 | +.219 | +.093 | -.188 |
| Pair | B | -.092 | -.095 | -.119 | +.036 |
| Arm c | A | +.172 | +.170 | +.067 | -.209 |
| Arm c | B | +.031 | +.025 | -.092 | -.053 |
| Timm | none | -.391 | -.385 | -.367 | +.093 |

- The raw values give the same readings, so the split rules do not decide them.
- The Voynich's paragraph-final lines end long in both sections. No generator matches that. The
  pair's B, arm c's B and Timm end them short.
- Timm's short ends have a likely cause, read in the code and not tested. The port fills a line to
  55 characters and trims each next word to the room left (`trim` in `t458_selfcite.py`), in
  paragraph-final lines too. [T434's summary](../t434/summary.md) already says this generator
  sizes its last word to the room, harder than the Voynich does.

## Controls

| Control | Result |
|---|---|
| T667's counts, D, intervals, null SD, final and first values, six readings | all equal |
| Adapter for generated texts, fed ZL A and B | same rows and counts |
| 20 T595 files against agent/t595-two-scribes (664b29d) | 20 of 20 same sha256 |
| Timm's four seeds against T686's `check.json` | 4 of 4 same sha256 |
| Seed 19 against the stored port output | equal |
| Words whose glyph count differs from the stored units | 0 |

## What ran

| Command | Exit |
|---|---:|
| `t695_run.py . BIBLES WORK DL controls` | 0 |
| `t695_run.py . BIBLES WORK DL score` | 0 |
| `t695_graph.py` | 0 |

Run from `voynich-research` with Python 3.14 and NumPy 2.3.5, one process.

## Departures and limits

- The issue asks that T595's hashes match `results/t595`, which holds no hash list. The files
  were compared with their source branch instead.
- Arm c's files have no second copy to compare with. They are read from commit da372be9 and their
  hashes recorded.
- The summary tables were reformatted after the first score, and the score rerun. The per-text
  numbers are identical.
- T667's split rules read about one line in five of the pair's A as cut off by a split opener. The
  generator does not mark splits, so the rules can only guess there, as on the Voynich.

## Recommended tasks

1. **Does fitting the last word to the room give the pair B's short end?**
   - What: relay the pair's B word stream through T434's last-word fitter and score D.
   - Why: F495 says the Voynich sizes a line's last word to the room left, and F171 that wrapping
     alone shortens nothing. This task did not check how the pair breaks its lines.
   - Accept: B's median D in -.294 to -.196 with edge excess and R still in band. Fails if D stays
     above -.1 or coupling leaves its band.
   - Depends on: T434, T595, T695.
2. **What lengthens hand 1's last word?**
   - What: switch off T535's line-end rules one at a time and score D in A.
   - Why: the pair's A is at +.251 and ZL A at +.011.
   - Accept: one rule whose removal brings D into -.089 to +.111 with no fitted trait lost. Fails if
     none does.
   - Depends on: T595, T695.
