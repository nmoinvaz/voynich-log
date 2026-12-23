# T1669: does each page's twin lean survive with the neighboring glyphs held fixed?

**Verdict: supported.** In `ZL3b`, with the previous word's last glyph and the next word's first glyph
held, pages still lean to one twin form (p .0001). The excess is .67 of what the same tokens give
without those two keys. The bar for "supported" is .5.

The neighbors do carry part of the lean, but the smaller part.

![Excess page lean per group, with and without the neighbor keys](score.svg)

## Deciding values (`ZL3b`)

`x` is the mean squared page z minus 1 with the neighbor keys, `x0` the same without them. Chance
gives 0.

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 1000 of 1000 | at least 970 | yes |
| Positive control: planted copies above the null 99th percentile | 20 of 20 | at least 18 | yes |
| `x0`, a lean to keep | 2.892 | above 0, else undecided | yes |
| p of the keyed statistic | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |
| `x / x0` = 1.951 / 2.892 | .675 | >= .5 supported, < .25 refuted | supported |

| Mean z², 187 page x pair cells on 83 pages | With keys | Without keys |
|---|---:|---:|
| Manuscript | 2.951 | 3.892 |
| Null median | 0.996 | 0.996 |
| Null 99th percentile | 1.263 | 1.259 |
| Largest of 10,000 | 1.452 | 1.517 |

## How much of the drop is dilution

Finer strata give less `V`, so the excess falls even if the neighbors carry nothing. With the keys,
`V` summed over the cells is .74 of the value without them.

| `x / x0` | `ZL3b` | `IT2a` |
|---|---:|---:|
| Calibration, neighbors play no part: median of 200 copies | .77 | .81 |
| Calibration, 5th to 95th percentile | .68 to .89 | .69 to .90 |
| Manuscript | .67 | .73 |

`ZL3b` sits just under the calibration's 5th percentile, so the neighbors take a little more than
dilution does. The calibration's lean has about half the manuscript's excess, so this comparison is
rough.

**Neighbors alone.** Redeals within the keyed strata hold the neighbor rules and drop any page lean.
Scored without keys they give a mean excess of .41 on `ZL3b` (largest of 10,000: .91), against 2.89
in the manuscript. That is 14% of `x0`. It is above chance, so neighbor rules with page vocabulary do
make a small page lean. It is largest for o/qo (.91 of 4.58).

## Per pair and per Currier language (`ZL3b`, not deciding)

| Group | Cells | `x0` | `x` | `x / x0` | p with keys |
|---|---:|---:|---:|---:|---:|
| all | 187 | 2.89 | 1.95 | .67 | .0001 |
| ch / sh | 68 | 1.85 | 1.23 | .67 | .0001 |
| o / qo | 58 | 4.58 | 2.73 | .60 | .0001 |
| t / k | 61 | 2.45 | 2.02 | .82 | .0001 |
| Currier A | 14 | 0.43 | 0.33 | .77 | .17 |
| Currier B | 173 | 3.09 | 2.08 | .67 | .0001 |

**This run says nothing about Currier A with both keys.** It has 14 cells there, and even `x0` on them
is not beyond chance (p .13). With one key at a time it keeps more cells and leans: previous only p
.0003, next only p .005.

## Each neighbor key alone (`ZL3b`, not deciding)

Each row has its own cells and tokens.

| Keys held | Cells | `x0` | `x` | `x / x0` | p with keys |
|---|---:|---:|---:|---:|---:|
| both | 187 | 2.89 | 1.95 | .67 | .0001 |
| previous word's last glyph | 265 | 2.89 | 2.33 | .81 | .0001 |
| next word's first glyph | 268 | 2.83 | 2.24 | .79 | .0001 |

## `IT2a` (exploratory)

It passed both gates (1000 of 1000 and 20 of 20). `x` 1.935, `x0` 2.636, `x / x0` .73, p .0001 on 191
cells. Neighbors alone give .32. Under the deciding rule it would read "supported" too. `ZL3b` and
`IT2a` transcribe the same manuscript, so this is not independent support.

## Classes

The 5 glyphs with the most word types on each side, plus `other`.

| File | Previous word's last glyph | Next word's first glyph |
|---|---|---|
| `ZL3b` | y, r, n, l, s | o, ch, q, sh, d |
| `IT2a` | y, r, n, l, s | o, ch, q, y, d |

`q` is a class of its own, so the sh-then-q link is held. On `ZL3b`, ranking by neighbor tokens in
place of word types picks the same five on each side. On `IT2a` it would swap `y` for `sh`.

## Limits

* One glyph on each side is held. The rest of the neighbor words and words farther off are not.
  Glyphs in `other` are pooled.
* The next word's first glyph is often itself a twin choice (`q` or `o`). A page state that moves
  both sh and q would be partly held away. So the share given to neighbors may be too large, and
  "neighbors alone" mixes neighbor rules with any state the neighbors express.
* A word repeated in one form within a few lines raises z². The test cannot tell that from a state
  lasting a page.
* Section, hand and paragraph layout are not held. T1663 found the lean with section and hand held,
  without these keys. The two have not been held together.
* 4,444 of the 9,759 `ZL3b` mid-line twin words belong to two pairs. The null permutes each pair on
  its own, so its spread for the pooled value may be too narrow. The per-pair values do not share
  tokens.
* A lean that survives fits a state carried through a sitting. It does not show one.

## Where the task or the plan was wrong or open

* **Line edge.** The issue gives it its own value. A mid-line token has a word on both sides, so it
  never occurs.
* **"The same tokens".** The plan read it as the same tokens and the same cells. The other reading is
  T1663's own cells with all mid-line tokens (314 cells): `x0` 2.566, so `x / x0` is .76 (`IT2a`: .76).
  Both readings give "supported".
* **Dropped neighbors** (words with `?` or `!`) are pooled into `other`: 30 previous and 24 next of
  14,203 `ZL3b` token entries.
* The branch is based on `runs/i1266-t1663`, not `origin/main` as the issue says, on the
  coordinator's instruction.
* The positive control draws from the forecast's generator, as the plan says. It checks the code on
  new draws and adds little else.
* `scripts/data_graphs.py` differs from the graph skill's current copy in its legend and heatmap
  helpers. It is outside this task's files and was used as it is.

## Checks

* The script's T1663 reading of `IT2a` gives T1663's observed values exactly, for all 6 groups.
* The score stops unless the cells and the null 99th percentile match the committed files.

## Exposure

The author read T1663's report, with its `IT2a` and `GC2a` values, before writing the plan. No `ZL3b`
page lean had been computed.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python 3.14,
`nice -n 10`, at most 2 processes, except the self-test and the graph.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1669.py check` (self-test) | | 0 |
| `bash scripts/t1669_phase.sh cells DL` | 041abdb2 | 0, 0 |
| `bash scripts/t1669_phase.sh forecast DL` | c109ca6a | 0, 0 |
| `bash scripts/t1669_phase.sh control DL` | 80406791 | 0, 0 |
| `bash scripts/t1669_phase.sh score DL` | c46ea61b | 0, 0 |
| `bash scripts/t1669_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1669_graph.py` | this one | 0 |

The repeat made all 10 JSON files again under each of `PYTHONHASHSEED` 0 to 4: 40 runs, all exit 0, all
byte-identical to the committed files. No value has a spread over hash seeds.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: neighbor classes, tokens and `V` per page and pair, committed before any `O - E`.
* `forecast_*.json`, `calibration_*.json`, `control_*.json`: the gates and the dilution calibration.
* `score_*.json`: every group and key variant, the z of every cell with and without keys, neighbors
  alone and T1663's design.
* `score.svg`: the graph.
