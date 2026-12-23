# T1488 · Partner leaves and binding distance

**Supported as a recount of T301.** The controls pass. The manuscript
partner leaves have a smaller mean style distance than predicted from
their separation in the binding. That difference survives the page-size
adjustment. Writing order and the cause of the similarity remain open.
F303 is an exploratory robustness check.

| Check | Matched | Total |
|---|---:|---:|
| Deciding checks | 171 | 171 |
| All checks | 370 | 370 |
| Table values at printed precision, including separate counts | 270 | 270 |

There are no failing rows. The table comparison includes both bounds,
each numerator and denominator, the language splits and the same-leaf
reference. The controls below use A+B. Every loose upper bound falls
below zero. Every binding interval includes zero.

| Control | Loose excess | Loose interval | Binding excess | Binding interval |
|---|---:|---:|---:|---:|
| Timm | −10.83 | −18.13 to −3.79 | +0.11 | −6.70 to +7.58 |
| Scribe 21 | −13.09 | −20.42 to −5.81 | −2.20 | −6.50 to +1.87 |
| Scribe 22 | −14.24 | −23.33 to −6.12 | +0.88 | −3.26 to +5.06 |
| Scribe 23 | −9.93 | −15.39 to −3.97 | +3.88 | −1.91 to +10.16 |

| Manuscript | Observed | Predicted | Excess | Sheet bootstrap 95% interval | Below |
|---|---:|---:|---:|---:|---:|
| A+B | 16.65 | 28.76 | −12.12 | −16.59 to −7.72 | 25/30 |
| A | 18.07 | 32.73 | −14.66 | −20.49 to −8.86 | 16/18 |
| B | 14.51 | 22.82 | −8.31 | −14.55 to −1.52 | 9/12 |

Differences use unrounded values. The A estimate is more negative.
These rows do not test an A versus B interaction.

## Exposure and blind pass

I wrote neither T292 nor T301. During T1482 I read
`scripts/t300_nest2.py` and dependencies. T301 does not call T300.
Both use the T282 loader, page distance, fill function and minimum
size, the common glyph parser and the T295 scribe. Both apply the
same size correction. See `scripts/t300_nest2.py:8–10,50–55` and
`scripts/t301_partner_d2.py:7–12`. The partner comparison follows
`scripts/t292_singulion.py:10–33`.

This exposure **did influence the blind pass**. I remembered the
paragraph parser, half codes, page positions, feature counts and
variance normalization. I specified them in the plan at f7fd8912.
I wrote the blind implementation without reopening prior code, committed
toys at a49176e8 and committed blind estimates at c759ccb0 before
source review. These estimates are blind to the target implementation
within this pass, with prior exposure to shared methods.

The T287 row gave a tuning procedure without the winning settings.
I carried those controls as printed in the blind pass. After review I
checked the fitted settings against `results/t287.md:85` and reused
only the scribe template and generation routines from my independent
T1482 implementation at 3d71c206, lines 74–185. The reviewed run
regenerates all streams. It executes no original study program.

| Blind corpus | Scored sheets | Excess | Interval |
|---|---:|---:|---:|
| Timm loose | 27 | −14.09 | −20.20 to −7.88 |
| Timm binding | 27 | −6.17 | −12.43 to +0.21 |
| Manuscript | 27 | −11.44 | −15.24 to −7.65 |

The provisional straight-line fit used only pages on candidate sheets.
The reviewed rule uses all qualifying pages and a separate mean at
each available gap. E3, F2 and S1 gained predictions. The blind
bootstrap used a different seed and upper index. The reviewed
convention decides all comparisons.

## Text and method caveats

* `results/t301.md:1,5` gives an eligible count and a smaller scored
  count without explaining the drop. The heading counts 34 candidates.
  D2, G2, Q1 and Q2 have no reference pair in their quire and
  language. The remaining 30 decide the result. The same distinction
  applies to `results/t292.md:1,5`.
* `tasks.csv:293` describes other-sheet pairs. The exclusion in
  `scripts/t301_partner_d2.py:20–26` covers candidate sheets only.
  For example, f4r and f5r share A4 and enter the curve.
  `extra_pairs.csv` lists the known same-sheet pairs that enter.
  The stricter exclusion below is a post-review diagnostic.
* `results/t301.md:3` describes a distance-one reference. The code
  requests one but substitutes the nearest available gap if needed
  (`scripts/t301_partner_d2.py:27–30,36`). Four of the 60 scored
  same-leaf comparisons use that fallback. No printed numerical slip
  was found in the report or `findings.csv:304`. F303's comparison
  with the scribe is descriptive. The test does not identify a unique
  production method.

| A+B convention | Excess | Interval | Same-leaf excess | Controls |
|---|---:|---:|---:|---|
| Committed, keep brace contents | −12.12 | −16.59 to −7.72 | −6.56 | Pass |
| Delete brace spans | −11.96 | −16.39 to −7.61 | −6.61 | Pass |
| Keep contents, exclude all known same-sheet references | −12.12 | −16.59 to −7.72 | −10.85 | Pass |

The committed reading matches. In the stricter diagnostic, only the
same-leaf column changes across the score table. The table files
beginning with `keep_`, `delete_` and `strict_` record each version.
The pair lists include unscored candidates with empty selected gaps.
The gap column records the requested distance and the used column
records the chosen reference distance.

## Unstated steps and effects

These sources are relative to `scripts/` unless otherwise marked,
at fcb1399ed10ade881a82dc77a4119a546415d076.

| Step | Source | Convention | Effect |
|---|---|---|---|
| Paragraph parser | t130_133.py:12–21, anomaly_map.py:13–18 | Read numbered P loci. Take first alternatives, split at dots, commas and drawing breaks, remove tags, retain brace contents and accept lowercase words only. | Deleting brace spans shifts the combined excess from −12.12 to −11.96. |
| Glyphs and panels | song_check.py:22, vx.py:74–75, t282_sheets.py:15–29 | Group cth, ckh, cph, cfh, ch and sh. Merge panel suffixes by folio and face. Use the first header, quire order by first text, and the ordinal value of P. | Panel suffixes contribute capacity to one page. Binding gaps follow header positions. |
| Sheet membership | t282_sheets.py:12–13,31–44 | Group by Q and B. Assign F a–f and u–z to the two halves. Require both faces per half, all in A or all in B and at least 30 words per face. Exclude second recto one P step after first verso. | Sets the candidate pool and bootstrap order. A sheet can qualify without a reference curve. |
| Page pool | t301_partner_d2.py:21–26,42–49,66–67 | Use every A/B page with at least 30 words for features, control placement and the reference curve. Match quire and language. | Pages beyond the complete sheets supply comparisons and consume stream positions. Three more sheets receive predictions than in the blind pass. |
| Feature selection | t253_pages.py:18–29, t282_sheets.py:46–48 | Refit per text and language in original page order. Select frequent glyph shares, first and last glyphs, initial and final pairs, whole words and length. Resolve ties by first appearance. | Feature sets vary across placements. The blind pass restricted their source pages. |
| Page distance | t282_sheets.py:50–56, t301_partner_d2.py:11–12 | Divide each squared mean difference by the joined population variance and reciprocal size sum. Skip variances at or below 1e-12. Average, subtract one and multiply by the reciprocal sum and 1000. | Adjusts each page pair before averaging. Only features with positive variation contribute. |
| Reference exclusions | t301_partner_d2.py:20–26, t292_singulion.py:16–22 | Mask pairs on candidate sheets only. All other within-quire and language pairs enter their absolute gap bins. | The curve includes 63 known same-sheet pairs outside the candidate set. Removing those changes the same-leaf reference only. |
| Gap prediction | t301_partner_d2.py:27–35 | Choose the nearest populated gap for each pair. Break ties toward the smaller gap. Average that bin. Drop a sheet only if its quire-language curve is empty. | Four candidates lack any prediction. Of 120 scored cross-leaf pairs, 45 use a substitute gap. |
| Weighting | t301_partner_d2.py:33–37,68–71 | Average four observations and four predictions per sheet, then weight sheets equally. Count strictly negative residuals. Compare the two same-leaf pairs to the nearest bin to one. | The sheet is the resampling unit. The same-leaf column does not decide the call. |
| Timm stream | vx.py:56–58, t301_partner_d2.py:43–49 | Ignore comment lines. Tokenize noncomment words, repeat the entire stream to capacity and trim. Use a single stream across languages. | Restarting within language or filling tested sheets alone changes word positions and both control results. |
| Placement | t301_partner_d2.py:42–49,58–60, t282_sheets.py:91–94 | Binding follows text encounter order. Loose order puts noncandidate pages first within quire by P, then numbered sheets in first recto, first verso, second recto, second verso order. | All eligible page sizes are preserved. Only placement differs between the two arms of each stream. |
| Scribe | results/t287.md:85, t295_common.py:17–29, t289_fuse.py:12–56,59–61 | Use the selected T287 parameters with the B line template, weighted reserve, local edits, continuation, line marks and splits. No fusions. | The A and B streams share the B template. All scribe rows were regenerated after review. |
| Scribe seeds | t301_partner_d2.py:50–61 | Seed A as listed and B with an offset of 100. Add 1000 when another book is needed. Use the same stream prefixes for both orders. | Controls compare placements within each seed. Neither languages nor seeds are pooled before filling. |
| Bootstrap | t282_sheets.py:87–89, t301_partner_d2.py:67–71 | Reset seed 3 per row. Sample fixed sheet excesses with replacement 2000 times. Take sorted zero-based indices 50 and 1949. | Intervals are conditional on the fitted curve. The lower endpoint uses the 51st ordered mean. |
| Control gates | t301_partner_d2.py:72–77 | Require each combined loose upper bound below zero and each combined binding interval to contain zero. Check Timm and each scribe seed separately. | An individual language split may cross zero without failing a gate. The combined manuscript test remains exploratory. |

| Feature family | Maximum count |
|---|---:|
| Glyph fractions | 14 |
| First and last glyphs | 8 and 6 |
| First and last pairs | 8 and 8 |
| Whole words | 10 |
| Length | 1 |

## Inputs and reproduction

| Input under DATA | SHA-256 |
|---|---|
| `ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `timm_gen/repo/executable/generate/generated_text.txt` | `1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11` |

The ZL file matches the research archive at
816e49d80f5451d258511b551060feb070ea9d41. Its
`voynich_phase6/data/timm_generated_text.txt` has one additional
trailing blank line. The tokens agree. The B template uses the
same ZL file, following the archive's `research/2026-12-19-fabrication/`
routines and `research/2026-12-08-message-ou-generateur/commun.py`.

Use the repository root, set `PY` to the 3.10 interpreter and
`DATA` to the directory above. Run serially at niceness 10.

```sh
"$PY" -I -S -B scripts/t1488_blind.py "$DATA" results/t1488
"$PY" -I -S -B scripts/t1488_review.py "$DATA" results/t1488
"$PY" -I -S -B scripts/t1488_checks.py results/t1488
```

The comparison uses the frozen targets in `plan.md`. It checks
exploratory status against the T301 report. The target and reviewed
recount each use 2000 bootstrap draws per row. The SE is half the
quantile spacing over one binomial SE on either side of the nominal
probability. For a simulated point estimate, use the SD across seeds
within placement and language subset. Target and recount draw counts
match, so their SEs are equal under the plan. Tolerances add four
times the SE of the difference to half a printed unit. All endpoints
match at printed precision without using this allowance. No gate
depends on a tolerance crossing.

Each script passed `--verify` and failed `--mutate` with exit 1.
The blind and reviewed files were byte-identical over hash seeds
0 through 4. The range for every value collapses to its printed
recount. No gate changed.
