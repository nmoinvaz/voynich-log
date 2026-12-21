# T384a: do line ends crowd on the fold side of the leaf?

**Question.** On every leaf, a verso's line ends meet the fold, while a recto's meet the open outer margin. If the line-end forms (`m`, shorter last words) are a response to lack of space, they should rise on versos.

**Posted rule (#28, before the run).**
- Unit: the line. Null: permute the side within (leaf, words per line).
- Controls: Latin Bible poured into the same lines, plain and with `m` planted on versos at about +4 points. The positive control needs 4 of 5 pours detected; the negative needs at most 1 of 5 false alarms.
- Supported if ZL M1 z ≥ 3 and IT2a z ≥ 2. Refuted if the M1 interval's upper bound is below +.04 in both transcriptions.

**Posted rule: control-failed.** Plain pours gave false alarms in 2 of 5, and the planted effect was detected in 3 of 5 (`fold_side_linelevel_ZL3b_failed.md`, 100-draw smoke run). Lines on a page are not independent, because each page is one passage. That run also printed the Voynich rows, so everything below is exploratory.

**Exploratory redesign.**
- Unit: the leaf. Each leaf gives the precision-weighted verso − recto difference over its words-per-line strata.
- Null: flip the sides of whole leaves, 10,000 draws.
- Full tables: `fold_side_ZL3b.md` and `fold_side_IT2a.md`.

| Control (Latin poured, 5 offsets) | ZL3b lines | IT2a lines |
|---|---:|---:|
| Plain pours, false alarms (\|z\| ≥ 1.96) | 2/5 | 1/5 |
| Planted +3.7 points detected | 2/5 | 5/5 |
| Planted +7.4 points detected | 5/5 | 5/5 |

| Voynich, leaf unit (86 leaves) | ZL3b D | 95% interval | z | IT2a D | 95% interval | z |
|---|---:|---|---:|---:|---|---:|
| M1: last word ends in `m`, A+B | +.013 | −.011 to +.037 | 1.08 | +.015 | −.013 to +.043 | 1.04 |
| M1, A (51 leaves) | +.012 | −.022 to +.046 | 0.67 | +.009 | −.037 to +.054 | 0.38 |
| M1, B (35 leaves) | +.014 | −.018 to +.046 | 0.86 | +.019 | −.017 to +.054 | 1.03 |
| M2: last-word shortening (glyphs), A+B | −.054 | −.206 to +.098 | −0.69 | −.014 | −.162 to +.135 | −0.18 |

Of the seven last glyphs, `y` is lower on versos (−.034, z −1.94 ZL and −2.17 IT2a), and `s` higher (z 2.08 and 1.69). With seven glyphs tested, neither clears a multiple-test bar.

**Verdict: exploratory, a null.**
- Raw line-final `m`: verso .162 vs recto .157 in ZL, .172 vs .168 in IT2a.
- The fold side raises `m` by at most about 4 points (upper bounds +.037 and +.043). That is under a third of the 14-point line-end `m` excess (T375).
- The design detects 7 points in every pour.
- ZL's plain pours still raise false alarms (2 of 5), so this null estimate is somewhat loose, but a loose null widens the interval rather than hiding an effect.
- Conclusion: the line-end forms do not follow this independent source of space pressure. That agrees with T194 (`m` lines are not fuller) and with `m` as a positional spelling rather than a space-saver. Whether the leaves were folded or bound while written stays open, since a scribe who ignores space shows no gutter effect either way.
