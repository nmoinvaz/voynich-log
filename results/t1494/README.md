# T1494 · Vertical echo and copying direction

**Supported as a numerical recount.** T371 remains **undecided**.
The first glyph matches the one above more often than expected.
The lower bend falls short of the required z of 3. This comparison
cannot distinguish glancing at a previous line from copying an
exemplar line for line.

I did not write T371. I pushed the plan at f37b2bba, committed the
toy checks at c17b6f70 and committed the blind pass at 6dab6484
before opening the source and dependencies. I had used the general
ZL paragraph and glyph conventions in earlier sheet recounts.
The reconstruction imports no original study code.

## Calibration

All control gates pass under the reviewed convention. Latin words
were poured into both layouts anew. T331 generator B seed 7 is
carried as printed under #1097. I checked its gates from the
reported values without running the generator.

| Reading and control | Plain lower / upper z | Downward lower / upper z | Two-way lower / upper z |
|---|---:|---:|---:|
| ZL Latin | 1.4 / −0.5 | 18.1 / −0.6 | 11.6 / 8.9 |
| ZL generator, printed | −0.1 / −1.4 | 8.6 / −1.1 | 4.7 / 4.0 |
| IT Latin | −1.5 / −1.0 | 18.0 / −0.8 | 8.4 / 8.6 |
| IT generator, printed | −0.1 / −1.4 | 9.1 / −1.7 | 4.6 / 4.2 |

Use the unrounded rate for reproducing each report. I also reset the
random state after the plain control and injected at exactly .0191
on both layouts. The ZL controls were identical at both rates. On
IT the smaller rate changed the counts and preserved both gates.

| Layout | Rate used | Downward matches | Two-way matches | Downward lower z | Two-way lower / upper z |
|---|---:|---:|---:|---:|---:|
| ZL calibrated | .01906106 | 1859 | 1849 | 18.1 | 11.6 / 8.9 |
| ZL literal | .0191 | 1859 | 1849 | 18.1 | 11.6 / 8.9 |
| IT calibrated | .02090344 | 1815 | 1786 | 18.0 | 8.4 / 8.6 |
| IT literal | .0191 | 1785 | 1760 | 16.7 | 8.8 / 8.0 |

The `rate` and `denominator` columns are derived separately for each
row. Only the pooled manuscript row supplies the injection rate.
The `literal_` rows use the requested fixed probability.

## Manuscript

| Reading | Pairs | Matches | O/E | Excess | Echo z | Lower bend (z) | Upper bend (z) | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL A+B | 19984 | 3574 | 1.10 | +319 | 6.9 | +.027 (2.2) | −.008 (−0.7) | Undecided |
| IT A+B | 19328 | 3561 | 1.10 | +337 | 7.4 | +.002 (0.1) | −.026 (−2.1) | Abstain |

ZL's lower z lies between the abstention and support thresholds.
The Monte Carlo comparison allowance spans the lower boundary at 2.
The raw call matches T371 and stays below the support bar.
IT's negative upper z cannot satisfy a positive threshold.

| Descriptive ZL B class | Observed | O/E | Excess | z |
|---|---:|---:|---:|---:|
| Exact | 186 | 1.51 | +63 | 5.8 |
| One edit | 622 | 1.25 | +125 | 6.1 |
| First only | 2179 | 1.06 | +129 | 3.4 |

## Coverage and caveats

| Audit item | Count |
|---|---:|
| Deciding checks passed | 104 of 104 |
| Independent table values matching at printed precision | 252 of 252 |
| Checks including repeats, calls and carried cells | 420 |
| Carried cells including the F381 range minimum | 127 |
| Failing checks in checks.csv | 0 |

Repeated log tables and the summary lines repeat the same measurements.
The generator gate rows compare the printed z scores to the rule.
The carried generator cells have no pass claim.

* **Scope of the range.** The issue summary attributes the lower
  z range to Latin. The low end in `results/t371/t371_ZL3b-n.md:14`
  belongs to T331. The Latin downward row is at line 11. F381's
  range combines the control families. Its old rate is explicitly
  superseded at `findings.csv:382`.
* **Rule timing.** Both reports at line 31 say the rule was fixed
  before the run. `tasks.csv:372` and `findings.csv:382` record a
  20-draw smoke run before the change to the one-sided check. The
  statement therefore applies to the full run only.
* **Interpretation.** `findings.csv:382` and
  `results/t371/t371_IT2a-n.md:32` go beyond an inconclusive test
  when they say there is no spelling bend. F381's wording about
  whole words also obscures a positive first-only excess at
  `results/t371/t371_ZL3b-n.md:23`. One-edit matches need not
  share the first glyph. The three B classes include 245 pairs
  without a shared initial. The class comparison is descriptive.
  I found no numerical slips in the reported tables.

## Blind pass and sensitivity

The blind implementation paired words at the same index and shuffled
within lines. It used add-one smoothing, a different seed, a simpler
Latin parser and no remainder-frequency cutoff. It excluded whole
lines even for edge gaps. Both blind Latin control sets passed.
The differences in `blind.csv` remain visible. The reviewed
implementation uses word starts and parity-stratified shuffling.

| Alignment | ZL pairs | ZL matches | IT pairs | IT matches |
|---|---:|---:|---:|---:|
| Blind | 18513 | 3248 | 18077 | 3275 |
| Reviewed, retained braces | 19984 | 3574 | 19328 | 3561 |
| Reviewed, deleted brace spans | 20021 | 3601 | 19328 | 3561 |

The committed parser retains brace contents and reproduces both
reports. Under deletion, the ZL plain Latin lower bend reaches
z 3.25 and fails the gate. That branch has no manuscript verdict.
`delete_checks.csv` records its discrepancies separately. IT is
unchanged. Only `checks.csv` decides the recount.

## Unstated steps and effects

The source references below are in `scripts/` unless marked otherwise,
at c0b93699920c74ea372961040425d3b98f8d0934.

| Step | Source | Reviewed convention | Effect |
|---|---|---|---|
| Paragraph lines | t328_gap_junction.py:12–27 | Use numbered P loci on A and B panels, first alternatives, lowercase words and dot or comma boundaries. Retain brace contents. Keep each nonempty line. | Deleting brace spans changes ZL pair counts and fails the plain Latin control. IT totals stay fixed. |
| Drawing gaps | t328_gap_junction.py:20–27, t357_null_audit.py:18–21 | A drawing break counts only between accepted words. Keep flagged lines in sequence but exclude pairs touching one. | Leading or trailing breaks alone do not exclude a line. No pairing across a flagged line. |
| Paragraph boundaries | t357_null_audit.py:18–21,36–43 | Require adjacent retained lines on the same panel with no start on the lower line and no end on the upper. Recompute adjacency and parity within each subset. | Filtering A or B changes permutation strata. Pooled null means need not equal the sum of split means. |
| Horizontal position | song_check.py:22, vx.py:74–75, t348_vertical_avoid.py:18–27 | Treat cth, ckh, cph, cfh, ch and sh as single glyphs. Count one unit per glyph and one between words. Use the last upper start at or before the lower start. | The upper word can be first or last. Spaces belong to the preceding word and overhangs map to the final word. |
| Pair eligibility | t357_null_audit.py:24–29,48 | Skip only the first lower word. Include all other lower positions even if there is no upper word at the same ordinal index. | The blind equal-index rule missed eligible pairs. An upper word can serve multiple lower positions. |
| Chance matches | t357_null_audit.py:24–29,36–38, t371_echo_direction.py:46–49,62–69 | Hold upper words fixed. Shuffle original lower words within panel, lower-start fifth and lower line index parity. Retain singleton strata. | The null preserves horizontal position coarsely and separates adjacent lines. It is not a shuffle of words inside a single line. |
| Random sequence | t357_null_audit.py:34–35,50–51, t371_echo_direction.py:101–113 | Reset seed 371 per transcription. Consume an unused distant-line choice when possible. Run pooled, A, B, plain, downward and two-way in order without resetting. | Skipping the unused choice shifts later permutations and injected initials, including observed control counts. |
| First-glyph model | t371_echo_direction.py:21–35 | Fit on all retained words in the row. Require five occurrences of the remainder. Add half a count per observed initial and center natural log probabilities by token-weighted initial means. | Infrequent remainders drop from typicality. A and B fit separately as well as jointly. |
| Bend sample | t371_echo_direction.py:52–60,70–74 | Count every shared initial. Use only pairs with two eligible scores for both bends. Subtract the observed side mean from its null mean. | Matching pairs and bend denominators differ. A positive bend means lower typicality. |
| Exclusive classes | t371_echo_direction.py:38–50,54–59 | Check exact equality first, then one glyph insertion, deletion or substitution, then shared first only. Classify before testing the first glyph. | The one-edit class includes initial changes. Class counts can exceed shared-initial counts in sum. |
| Scale and draws | t371_echo_direction.py:21,62–75 | Use 1000 shuffles and population SD. Divide observed counts by null means. Reverse the sign of z for bends. | The observed excess and z use unrounded null values. Split and pooled z scores are separate estimates. |
| Latin source | t227_228.py:14–18, t231_naibbe_hybrid.py:15–18, t356_vertical_word.py:45–48 | Take alphabetic words from numbered Bible segments. Expand ligatures, strip marks and map w to uu, j to i and k to c. Keep v. Refill every retained line in order. | Gap lines consume words. Latin letters determine fresh offsets and fifths while line capacities are preserved. |
| Calibration | t371_echo_direction.py:103–109,118–122 | Use pooled excess divided by pair count minus mean null matches, separately by transcription. Round only for display. | The literal .0191 reproduces the ZL injections here. IT uses .0209 to four places. |
| Copying | t371_echo_direction.py:78–90,111–113 | Start each injected arm from plain Latin. Visit eligible pairs in order and immediately copy one initial on success. Draw a direction even when all copies go downward. Two-way uses equal probability. | Earlier edits can act as later sources. Two-way does not enforce equal realized counts. |
| Gates | t371_echo_direction.py:93–98,115–117, tasks.csv:372 | Apply one-sided thresholds to signed bends in both control families. Judge the pooled manuscript only after they pass. | A large negative upper z is below the positive threshold. ZL remains undecided and IT abstains. |

## Reproduction

| Input relative to DATA | SHA-256 |
|---|---|
| `ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `bible/Latin.xml` | `5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31` |

Set `PY` to the 3.10 interpreter and `DATA` to the local data
directory. From the repository root, run at niceness 10.

```sh
"$PY" -I -S -B scripts/t1494_blind.py "$DATA" results/t1494
for mode in keep delete; do
  for tag in ZL3b IT2a; do
    "$PY" -I -S -B scripts/t1494_review.py "$DATA" results/t1494 "$tag" "$mode"
  done
done
"$PY" -I -S -B scripts/t1494_checks.py results/t1494
```

The reviewed implementation precomputes pair contributions by
stratum. It adds counts exactly and uses centered log probabilities
rounded to 13 decimal places before summation. Both target and
recount use 1000 permutations per row. The `_se.csv` files give
delete-one-draw jackknife SEs conditional on each realized corpus.
Use equal target and recount SEs under the plan. Numerical tolerances
add four times the SE of the difference to half a printed unit.
No reported value needs the sampling allowance to match.

Order follows the lines and first appearance of strata. Sets are
used for cardinality only. Each script passed `--verify` and
returned 1 under `--mutate`. Reruns produced byte-identical tables.
