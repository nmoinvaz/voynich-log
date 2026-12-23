# T1650 plan: does Currier A's scribe change habit through the paragraph, beyond the display line?

Issue #1253. A new test, not a recount. T1642 found, exploratory, that in GC2a the A forms (`ch`, `o`,
`t`) of Currier A build up with the glyphs written since the paragraph began (b_c +.164). T1612 found
almost no drift along the line in A. If hand 1 changes habit with writing time, the build-up holds in A
on lines after the paragraph's first, in a second transcription. No decoding: positions are measured.

Written and pushed with the forecast, before any fit on the real text. "Choice" marks a step the issue
leaves open. The code is `scripts/t1650_main.py`, which calls `scripts/t1642.py` unedited.

## What has been seen

- GC2a, in T1642: Currier A's b_r and b_c with first lines kept, and b_c per glyph pair. GC2a is
  therefore exploratory here.
- IT2a, in T1642: all paragraphs and without first lines. No Currier A value.
- For this task: the twin lists (commit 6896dfdc) and the forecast below. Both come from type counts.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` (decides) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` (exploratory) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t1642.py` | `dadc7234b2fd484ce297a52f96296e670c7d71be8f3579213d3d2d9d01caf0a3` |

## Units

- Loader, paragraph, glyph, token, r and c as in [T1642's plan](../t1642/plan.md).
- **Sample.** Paragraphs of at least 3 lines on pages of Currier language A. The first line is then
  dropped, and c counts only the glyphs of the remaining lines. *Choice:* "Currier A" is the page's `$L=A`.
  No filter by hand is applied, since the rule names none.
- **Twins.** T1642's definition and floors (30 mid-line tokens per type, 5 twin pairs per glyph pair),
  listed from the sample's own mid-line counts. *Choice:* first-line tokens do not count.
- **Pooled glyph pairs.** Those with at least 5 twin pairs. From [pairs.md](pairs.md) this is `ch/sh`
  alone, with exactly 5, in both transcriptions. `o/qo` has 1 (IT2a) or 2 (GC2a), and `t/k` none. So b_c
  would speak for `ch/sh` only.

## Statistic

As T1642: y is the A form (1 or 0) minus its twin pair's mean, least squares on r and c with one intercept
per glyph pair, b_c deciding. *Choice:* "pair fixed effects" is read as that fit. The interval is 95% from
1,000 resamples of paragraphs, `random.Random(1650)`.

## Power precheck (first gate)

- *Choice:* T1642's count formula, SE = sqrt(v / n / (n / 12)), where n is the number of twin rows and v
  sums nA x nB / (nA + nB) over twin pairs. It takes the variance of c as 1/12.
- *Choice:* the share of planted +.10 copies expected to exclude 0 is
  Phi(.10 / SE - 1.96) + Phi(-.10 / SE - 1.96).
- The share must be at least 95% in IT2a, so SE must be at most .0277.
- The formula ignores clustering within paragraphs. In T1642 the bootstrap SE was about 1.11 times the
  forecast, so the forecast leans optimistic.

## Forecast

| Sample | Role | Twin rows | Forecast SE of b_c | Share of copies excluding 0 | Bar |
|---|---|---:|---:|---:|---:|
| IT2a | deciding | 792 | .0538 | 46.0% | 95% |
| GC2a | exploratory | 818 | .0524 | 47.9% | 95% |

**The gate fails.** IT2a would need about 2,980 twin rows. No other reading of the sample in
[forecast.md](forecast.md) gives more than 60.3%: floor ignored, twins listed with first lines on, or
first lines kept.

The verdict is therefore `control-failed`. No copy is planted and no b_r or b_c of the real text is
computed.

## Rules that would have applied

Control: 20 copies with mid-line words shuffled within lines and lines within paragraphs, planted +.10 in
c. At least 18 b_c intervals must exclude 0. Then:

| IT2a pooled result | Verdict |
|---|---|
| b_c interval above 0 | supported |
| b_c interval includes 0 and lies within -.06 to +.06 | refuted |
| anything else | mixed |

## Commands

Python 3.14, standard library, one process, `nice -n 10`.

```
python3.14 -I -B scripts/t1650_main.py check
python3.14 -I -B scripts/t1650_main.py pairs    <dl>
python3.14 -I -B scripts/t1650_main.py forecast <dl>
```
