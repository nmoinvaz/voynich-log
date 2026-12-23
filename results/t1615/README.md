# T1615: does the drift also run down the page?

**Verdict: mixed** (IT2a, deciding). `ch` words sit lower on their page than their `sh` twins. `o` over
`qo` clears the 95th percentile but not the 99th. `t` words sit higher than their `k` twins, the opposite
of the hypothesis. Exploratory ZL3b reads "supported" under the same rule, on `o` / `qo` clearing q99 by
.0004. Rule and choices: [plan.md](plan.md).

## Controls (scored first)

Planted +.05 in line rank. Bars: at least 18 of 20 planted copies above q99, at most 1 of 20 unplanted.

| File | Pair | Twin pairs | Mean planted D | Mean q99 | Planted pass (bar 18) | Unplanted pass (bar 1) | Gate |
|---|---|---:|---:|---:|---:|---:|---|
| IT2a | ch / sh | 17 | +.0502 | +.0238 | 20 | 0 | passes |
| IT2a | o / qo | 23 | +.0455 | +.0212 | 20 | 0 | passes |
| IT2a | t / k | 23 | +.0539 | +.0245 | 20 | 0 | passes |
| ZL3b | ch / sh | 16 | +.0529 | +.0243 | 20 | 0 | passes |
| ZL3b | o / qo | 24 | +.0521 | +.0214 | 20 | 0 | passes |
| ZL3b | t / k | 22 | +.0493 | +.0242 | 20 | 0 | passes |

## Deciding values (IT2a, 185 pages, 3,933 paragraph lines)

D is the A-form mean line rank minus the B-form mean, 0 at the top of a page and 1 at the bottom. A pair
passes with D above q99. "Refuted" needs no pair above q95.

| Pair | A | B | D | q95 | q99 | p | Twins with A lower | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ch / sh | .500 | .466 | +.0344 | +.0160 | +.0235 | .001 | 11/17 | passes |
| o / qo | .484 | .469 | +.0159 | +.0148 | +.0198 | .044 | 15/23 | above q95 only |
| t / k | .445 | .485 | -.0405 | +.0169 | +.0257 | 1.000 | 3/23 | fails |

One pair passes (supported needs 2) and two clear q95 (refuted needs none): mixed.

## ZL3b (exploratory, decides nothing)

| Pair | D | q95 | q99 | p | Twins with A lower | Result |
|---|---:|---:|---:|---:|---:|---|
| ch / sh | +.0333 | +.0177 | +.0243 | .001 | 10/16 | passes |
| o / qo | +.0233 | +.0154 | +.0229 | .009 | 18/24 | passes |
| t / k | -.0451 | +.0176 | +.0238 | 1.000 | 2/22 | fails |

## Reported, not deciding

In-line drift (mid-line rightwardness, A minus B) by page half. It is positive for every pair in both
halves of both files. No null was run for these, so the top-bottom differences carry no test.

| File | Pair | Top half D | Bottom half D | Bottom minus top |
|---|---|---:|---:|---:|
| IT2a | ch / sh | +.0638 | +.0464 | -.0173 |
| IT2a | o / qo | +.0346 | +.0267 | -.0079 |
| IT2a | t / k | +.0377 | +.0487 | +.0110 |
| ZL3b | ch / sh | +.0679 | +.0475 | -.0204 |
| ZL3b | o / qo | +.0364 | +.0270 | -.0094 |
| ZL3b | t / k | +.0341 | +.0436 | +.0095 |

With `*P` lines counted too, IT2a gives +.0335 (q99 +.0250), +.0151 (q95 +.0160) and -.0410. `o` / `qo`
falls just under q95. The verdict stays mixed.

## How far this goes

- The three pairs do not move together, which one wear of pen or hand down a sitting would predict.
- `t` / `k` lies below all 1,000 line orders. The rule was one-sided, so this is a post-hoc observation.
- Line rank is tied to paragraph layout: a page's first line always opens a paragraph. Whether
  paragraph-opening lines produce any of the three values was not checked.
- This is a measure of word position. It gives no cause and no reading.

## What the plan got wrong

- The paragraph-line choice matters for one value. With `@` and `+` lines `o` / `qo` is above q95, and with
  `*P` lines added it is below. The verdict is the same under both.
- The 20 planted copies of the gate average +.0455 to +.0539, not +.05. The move probability is set on 200
  other copies. No gate is near its bar.
- The expected margins held: q99 was predicted at +.021 to +.024 and came out at +.020 to +.026.

No bar was changed and the script is unchanged since the plan commit.

## Commands

From the repository root, Python 3.10 standard library, one process at below-normal priority. `<dl>` is the
download folder and `<scratch>` a temporary one.

| Command | Exit |
|---|---:|
| `python -B -s scripts/t1615.py check` | 0 |
| `python -B -s scripts/t1615.py pairs <dl>` | 0 |
| `PYTHONHASHSEED=0 python -B -s scripts/t1615.py control <dl>` | 0 |
| `PYTHONHASHSEED=0 python -B -s scripts/t1615.py score <dl>` | 0 |
| `bash scripts/t1615_repeat.sh <dl> <scratch> <python>` | 0 |

The last command remakes `pairs`, `control` and `score` under `PYTHONHASHSEED=4`. All six output files are
byte-identical to the committed ones (`cmp` exit 0). No value depends on set order, so seeds 1 to 3 were not
run.
