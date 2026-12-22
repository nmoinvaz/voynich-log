# T867: are e and i runs shorter in the last word of a B line?

**Supported by the fixed rule in both readings.** In the last word of a continuing Currier B line, long `e` and
`i` runs are 6 to 8 points rarer than in the same word frame mid-line. The middle word of the same lines shows
no change.

![D for line-end runs and the other splits](t867.svg)

## Result

A run is long if it has two or more glyphs. D is the change in the share of long runs, against the same word
frame mid-line on the same page.

| Reading | Line-end runs tested | D | SE | p | Placebo D | Placebo p |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 451 | -.063 | .023 | .0027 | -.002 | .43 |
| IT2a | 450 | -.078 | .022 | .0002 | +.001 | .52 |

Without the page contrast, the line-end share of long runs is 36.8% in ZL against 44.3% expected from the
frames, and 34.2% against 43.6% in IT2a. A second count from the words alone gives the same runs, D and SE.

## Beside, no verdict

| Word tested | ZL D | ZL p | IT2a D | IT2a p |
|---|---:|---:|---:|---:|
| frame means from B lines only (added after the score) | -.060 | .0030 | -.074 | .0004 |
| e runs alone | -.051 | .017 | -.063 | .0034 |
| i runs alone | -.093 | .0052 | -.113 | .0023 |
| Currier A lines | -.021 | .19 | -.022 | .18 |
| last word of a paragraph-final B line | -.053 | .039 | -.046 | .042 |

The gate exchanges marks within frame across both languages. It cannot see a frame whose long-run rate differs
between A and B. The first row checks that, and the result holds (`bframes.json`).

## Gate (committed before the score)

Every copy starts with the marks exchanged within frame.

| Arm | Bar | ZL supported | IT2a supported | ZL mean D | IT2a mean D |
|---|---|---:|---:|---:|---:|
| unplanted | at most 5 of 200, refuted at least 180 | 2 | 3 | -.001 | +.001 |
| one level per line | at most 5 of 200 | 0 | 2 | -.002 | -.001 |
| 10-point cut at line end | at least 16 of 20 | 19 | 19 | -.092 | -.095 |

Unplanted copies were refuted in 193 (ZL) and 195 (IT2a). All four modes' files (fixture, power, gate, score)
are byte-identical with and without `python -I`.

## Read it with these

- 244 of ZL's 695 line-end runs, and 211 of IT2a's 661, have a frame never seen mid-line. They are not tested.
- A run dropped altogether, or written as another glyph, is not seen.
- The test does not say why. Crowding at the margin and a habit at line end both fit. So does a transcriber
  reading fewer strokes in crowded ink, and ZL and IT2a are not independent of each other on that.
- How much of B's shorter last word (T667) this accounts for is not measured.
- On IT2a the rule's call rate on unplanted copies is .012, not .005 (`power.json`). Its p of .0002 is far
  below the bar.

## Run

    scripts/t867_run.sh fixture|power|gate|score [OUTDIR]
    uv run --python python3.14 --with numpy python -I -B scripts/t867_bframes.py DL_IVTFF results/t867
    uv run --python python3.14 python -I -B scripts/t867_graph.py
