# T706 · Does an A scribe who tests the room before a join fit A's last word?

**Partial**, under the [rules](plan.md). The room check alone takes A's D from +.251 to +.016 (ZL A +.011, band
-.089 to +.111), so the unchecked join caused the long last word. It loses two of the 12 fitted traits,
near-repeat and halves. With T699's margin respelling as well, D overshoots to -.254.

![D per seed and arm against ZL](t706.svg)

[All tables](tables.md) · [Controls](controls.md) · [Plan](plan.md)

## D per seed and arm

D is a continuing line's last word minus the mean of its other words, in word-length SDs.

| Arm, seeds | 980 | 981 | 982 | 983 | 984 | Median | In band | Traits kept |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| q 0 (T595) | +0.251 | +0.213 | +0.280 | +0.226 | +0.281 | +0.251 | no | |
| q 1 | +0.032 | +0.004 | +0.016 | +0.069 | -0.049 | +0.016 | yes | 10 of 12 |
| q 1, p 1 | -0.231 | -0.269 | -0.278 | -0.254 | -0.224 | -0.254 | no | 11 of 12 |
| p 1, q 0 (T703, not an arm) | +0.116 | +0.007 | +0.083 | +0.051 | +0.094 | +0.083 | yes | 10 of 12 |

## The traits that did not read kept

Seeds, of five, on which each trait is in its Voynich band, and the median value. The other traits read kept in
both arms; all 12 are in [tables.md](tables.md).

| Trait | Voynich | Band | q 0 | q 1 | q 1, p 1 |
|---|---:|---|---:|---:|---:|
| Near-repeat excess | .249 | .187 to .311 | 2 (.324) | **0 (.359), lost** | 3 (.306), kept |
| Halves MI / entropy | .189 | .142 to .237 | 2 (.237) | **0 (.238), lost** | 3 (.236), kept |
| Line reset | .005 | up to .155 | 4 (.033) | 5 (.100), kept | **3 (.098), neither** |

- **Halves is lost on the band's edge.** Both medians sit within .001 above it (.2373 and .2377, edge .2368).
  The count drops from 2 seeds to 0 on changes that small.
- **Near-repeat is a real shift.** All five q 1 seeds are above the band (.342 to .411). Its q 0 seeds already
  spread from .274 to .488.
- Line reset rises in both arms (Voynich .005).

## Where the last word's length went

Means over the five seeds. Contribution is share times mean D; each column adds up to the text's D.

| Continuing line's ending | q 0 share | q 0 | q 1 share | q 1 | q 1, p 1 share | q 1, p 1 |
|---|---:|---:|---:|---:|---:|---:|
| A run-together word passed the margin | 8.4% | +0.216 | 0% | 0 | 0% | 0 |
| Room left, last word run together | 6.2% | +0.153 | 7.0% | +0.170 | 5.4% | +0.124 |
| Room left, last word one unit | 85.4% | -0.119 | 93.0% | -0.155 | 94.6% | -0.375 |
| Total | 100% | +0.250 | 100% | +0.014 | 100% | -0.251 |

- **The check removes the first row** and leaves the other two close to where they were.
- D near zero is still a balance: run-together endings are long (+2.4) and one-unit endings short (-.17).
- Adding respelling shortens the one-unit endings further, past the manuscript.

## Beside

Medians over seeds. Split share is T592's, on the whole section.

| Text | Join rate | Split share | Paragraph-final D | First-word D |
|---|---:|---:|---:|---:|
| ZL A | | 33.2% | +0.465 | +0.181 |
| q 0 | 7.85% | 14.6% | +0.093 | -0.188 |
| q 1 | 6.91% | 15.3% | +0.027 | -0.142 |
| q 1, p 1 | 6.78% | 15.1% | -0.019 | -0.104 |

- At q 1 he refuses about 12% of the joins the filler tries (15% at p 1). The join rate is joins made over units
  written.
- At p 1, 21 to 37 refused units a text fit on the same line in a narrow spelling.
- Neither arm comes near the Voynich on paragraph ends or first words.

## What this shows and does not

- T703's account holds: A's long last word came from joins the filler wrote past the margin.
- The margin counts glyphs only, so at p 0 a refused join always starts the next line. The habit tested is, in
  effect, "do not join past the margin".
- It does not give a fitted A scribe. The registered rule wants all 12 traits, and two are lost.
- Five seeds. Halves could read either way on others.

## Controls

q 0 equals T595's five A texts byte for byte, with T695's D and `runs_A.json`'s trait values. With p 1 it gives
T703's text at seed 980. ZL gives B -.245 and A +.011. No q 1 text has a line with a run-together word past the
margin. Every text reads back. Details: [controls.md](controls.md).

Not in the plan: q 1, p 1 seed 982 was generated twice, with identical hashes and record.

## Reproduce

Texts are not committed. Each record in `runs/` holds their sha256.

```
PYTHONHASHSEED=0 uv run --no-project --python 3.14 --with numpy==2.3.5 python -P -s -B \
  scripts/t706_run.py REPO BIBLES WORK DL OUTDIR SLOTDL Q P SEED    # Q, P 0 or 1
python scripts/t706_controls.py REPO BIBLES WORK DL                 # after the q 0 runs
python scripts/t706_report.py REPO BIBLES WORK DL
```
