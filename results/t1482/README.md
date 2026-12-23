# T1482 · Recount of sheet order in T300

**Supported as a numerical recount.** The reviewed scribe passes both
controls. All deciding values agree. The manuscript gives insufficient
evidence for a nesting-order effect. The question of actual writing
order stays open.

I wrote neither T299 nor T300. I pushed the plan at 9e7f60e3 and
committed the toy checks at 1c3f36ec. The blind results were committed
at f5e40098 before I opened the original programs or their dependencies
for this recount. I rebuilt the reviewed calculations separately.
No historical program runs as part of the recount.

## Controls first

| Writing order | Five-seed slope | Two-sided p for negatives | Gate |
|---|---:|---:|---|
| Nesting | +9.415 | — | 5/5 detected, largest one-sided p .0025 |
| Binding | +0.457 | .6221 | Pass |
| Shuffled sheets | −1.024 | .3832 | Pass |

Each order pools whole strata. The nesting slopes span +6.465 to
+12.311. The controls detect the simulated rate of stylistic change.
They cannot establish that the manuscript changed at that rate.

| Item | Total | Matched |
|---|---:|---:|
| Deciding checks | 186 | 186 |
| Score table values at printed precision, included above | 78 | 78 |
| Quire M checks | 32 | 32 |
| Printed pool sizes | 3 | 0 |

The only failures in `checks.csv` are `nest5.label.line30`,
`binding5.label.line31` and `shuffle5.label.line32`. All are
nondeciding under the plan.

## Two text issues

* **Pool size.** `results/t300.md:30–32` says three seeds in each
  pooled row. `scripts/t300_nest2.py:12,109–117` uses all five and
  prints a stale label at line 117. The five-seed results agree with
  `tasks.csv:301`. Applying the label literally to T299's first three
  seeds changes the control outcome.

| Pool | Nest slope | Binding slope | Shuffle slope | Shuffle two-sided p | Gates |
|---|---:|---:|---:|---:|---|
| 21–23 | +9.433 | −0.368 | −3.477 | .0198 | Negative fails |
| 21–25 | +9.415 | +0.457 | −1.024 | .3832 | Pass |

* **Inference.** `findings.csv:303` says neighboring sheets were
  not written consecutively. `results/t300.md:35` correctly reports
  lack of support. The observed slope falls below every simulated
  nesting seed and within the binding range. A break between sittings
  could also erase continuity, as F302 itself notes. The measure
  followed inspection of T299, so this remains exploratory. This
  recount does not test T301 or establish an assembly history.

## Manuscript

| Measure | Recount |
|---|---:|
| Strata | 11 |
| Cross-fold leaf pairs | 45 |
| Page pairs | 174 |
| Upper-tail hits in 10000 draws | 1022 |
| Lower-tail hits in 10000 draws | 8978 |

The committed loader keeps the contents of braces and reproduces the
printed results. Deletion is a sensitivity check. Both versions use the
same scribe template. The `keep_*` and `delete_*` tables give both
sets of scores, path ranks and individual leaf comparisons. The suffix
3 or 5 in a pooled score denotes the number of seeds.

| Brace contents | Slope × 1000 | Nest p | Reverse p | A slope | B slope |
|---|---:|---:|---:|---:|---:|
| Retained, deciding | +1.689 | .1023 | .8978 | +2.919 | +1.391 |
| Deleted | +1.690 | .0982 | .9019 | +2.697 | +1.446 |

| M path | Sheet order | Rank of 60 |
|---|---|---:|
| Nesting | 1-2-3-4-5 | 23 |
| Table 14 | 3-4-1-2-5 | 32 |
| Table 15 | 2-3-5-1-4 | 4 |
| Smoothest | 3-2-1-4-5 | 1 |

## What the blind pass established

The provisional scribe detected only one nesting seed. Both pooled
negatives passed. The provisional manuscript estimate has no evidential
weight because the positive control failed. It used whole-word
frequencies, a short copying window, averaged seed distances, a
different shuffle seed and a simpler panel parser. The permitted text
left D, the stream recipe and the two named paths unspecified. The
blind pass recovered all three layout totals. Its outputs remain in
`blind/`. Sorting the frequency keys at eea41e7e changed only final
floating digits relative to f5e40098. The largest absolute change was
below 4e-14. All pair identities, tail counts and path ranks stayed fixed.

## Unstated steps and effects

Source lines below refer to `scripts/` at
`fc6b2a20543424fcebce838ae839134b21c55af5`. The external scribe
definitions are at `816e49d80f5451d258511b551060feb070ea9d41`
in the research archive under `research/2026-12-19-fabrication/`
and `research/2026-12-08-message-ou-generateur/commun.py`.

| Step | Source | Reviewed convention | Effect |
|---|---|---|---|
| Paragraph text | t130_133.py:12–21, anomaly_map.py:13–18 | Use numbered P loci, first alternatives and lowercase tokens only. Split at dots, commas and `<->`. Strip other tags. Keep brace contents. | Deleting brace spans shifts the overall slope to +1.690 and changes both language slopes. |
| Glyph units | vx.py:74–75, song_check.py:22 | Match cth, ckh, cph, cfh, ch and sh before single letters in both real and simulated text. | Changes word length, glyph shares and the endpoints used by D. |
| Panel merger | t282_sheets.py:15–29 | Merge panels by folio number and face. Use the first panel header, first text appearance for quire order and header P for binding. | Panel suffixes do not create extra sides or independent observations. |
| Sheet halves | t282_sheets.py:12–13, t300_nest2.py:15–32 | Use B as sheet number. F in a–f faces F in u–z across halves. Keep A/B sides with at least 30 words. Group by quire, language, sheet and half. | Partial leaves remain. Three leaf pairs have two page comparisons each. |
| Strata | t300_nest2.py:24–32,50–55 | Take every first-half by second-half combination of different sheets within quire and language. Keep sums with varying absolute differences. Average the page product per leaf pair. | Each leaf pair enters once regardless of page count. Constant-distance sums cannot contribute. |
| Feature list | t253_pages.py:18–29, t282_sheets.py:46–48, t300_nest2.py:50–51 | Refit per language and placement in layout order. Take the most common glyph shares, first and last glyphs, initial and final pairs, whole words and length. Break frequency ties by first occurrence. | The distance uses up to 55 features. Reusing manuscript features would change the synthetic tests. |
| Page metric | t282_sheets.py:50–56, t300_nest2.py:50–55 | Divide squared mean differences by joined population variance and reciprocal size sum. Skip variance at or below 1e-12. Average remaining terms, subtract one and multiply by the reciprocal sum and 1000. | The eligible features vary by page pair. The provisional whole-word distance cannot recover D. |
| Common slope | t300_nest2.py:34–39 | Center both variables within stratum. Divide summed cross products by summed squared centered nesting distances. | Strata with more distance variation have greater weight. |
| Permutation tails | t300_nest2.py:12,41–48 | Reset seed 5 per test. Shuffle original leaf means independently in each stratum in encounter order for 10000 draws. Include ties within 1e-12 and add one to both numerator and denominator. | The tails overlap on ties. The smallest attainable p is 1/10001. |
| Scribe template | t295_common.py:17–29, fabriquer2.py:112–116, batterie.py:98–100, commun.py:22–61 | Use B for both streams. Count valid words on B panels separately, retain nonempty lines on panels with at least two such lines and form the reserve from all B panels. | Both languages use the same underlying line lengths and 147-word reserve. |
| Scribe edits | t289_fuse.py:12–56,59–61, fabriquer.py:10–27 | Use the fitted source probabilities, continuation, local edits, line marks and cuts. Mean copy lag 60, previous-page probability .8 on fallback, no fusion. | The blind recent-copy control missed the positive gate. The reviewed scribe passes it. |
| Stream allocation | t300_nest2.py:74–78,88–94,109–113, t282_sheets.py:91–94 | Seed A with the listed seed and B with seed plus 100. Increase by 1000 on exhaustion. Fill all qualifying A/B sides to their original sizes. Reuse stream prefixes across orders. | Only placement varies within a seed. Nonlayout sides would consume words too. |
| Order | t300_nest2.py:77–87 | Within quire sort by P for binding. Otherwise put unassigned sides first, then sheet, half and recto before verso. For shuffling permute sorted sheets in sorted quires with the seed. | Shuffling preserves the order of sides within a sheet. |
| Pool and gates | t300_nest2.py:109–121 | Concatenate strata separately by order over all five seeds. Double the smaller pooled tail for each negative. Count positive seeds separately. | Using only the first three seeds changes the shuffled two-sided p from .3832 to .0198 and fails the gate. |
| Quire M paths | t300_nest2.py:13,57–70 | Average all cross-sheet side comparisons. Sum four edges per path, retaining the orientation with smaller first endpoint. Rank by increasing sum, breaking ties in permutation order. Map table folios by first-half sheet. | Each reversal counts once. Ranks describe style proximity only. |

| Feature family | Number retained |
|---|---:|
| Glyph fractions | 14 |
| First glyphs | 8 |
| Last glyphs | 6 |
| First pairs | 8 |
| Last pairs | 8 |
| Words | 10 |
| Length | 1 |

The reviewed implementation computes joined variances from page sums
and sums of squares. It indexes permutations of short strata once and
reuses the draw schedule across texts. The shuffle seed resets on each
test in the original. The same draw schedule therefore applies to
every test with the same sequence of stratum lengths.

## Precision and reproduction

The sole data input is `DATA/ivtff/ZL3b-n.txt`, SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
The comparison also reads `plan.md` and `results/t300.md`. Both
the target and recount use 10000 draws per test. For tail tolerances
invert the plus-one correction on the most precise target rate.
Use the pooled boundary correction in the plan. For simulated slopes
use the seed SD in each arm, divided by the square root of five for
pools. These margins are broad, but every score also matches by
rounding alone.

From the repository root, set `PY` to the 3.10 interpreter and
`DATA` to the data directory. Run serially at niceness 10.

```sh
"$PY" -I -S -B scripts/t1482_blind.py "$DATA" results/t1482/blind
"$PY" -I -S -B scripts/t1482_review.py "$DATA" results/t1482
"$PY" -I -S -B scripts/t1482_checks.py results/t1482
```

Each script passed `--verify` and exited 1 with `--mutate`. The
blind and reviewed output files were byte-identical for hash seeds
0 through 4 with isolation disabled to honor the seed. All ranges
therefore collapse to the recorded values. No control changed.
