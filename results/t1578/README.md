# T1578: independent recount of T458 (F741)

**Verdict: supported.** Every deciding value in `results/t458/t458.md` reproduces from the two papers and the data with my
own code, once the reviewed code's conventions are taken for the steps the papers leave unstated. The gates pass and the call
"neither test separates the Voynich from the self-citation text" follows under those conventions.

Two cautions come with it. The call is convention-sensitive, because the reviewed code does not use the paper's printed
thresholds (table under "Sensitivity"). And the ten generator texts come from another task's saved replay of T458's generator
port; the generator itself was not recounted.

Plan and tolerances: `plan.md` (written before any count; amendments after stage 1 are dated in it). Every check, with its
source line and tolerance: `checks.csv` (85 rows; 77 stage-2 and gate rows match; the 8 misses are stage-1 rows under my own
first conventions and are plan defects, not failures of T458; none fails a deciding row).

## Method

Two stages, so the first counts do not depend on the reviewed code.

| Stage | Inputs | Saved before the next stage |
|---|---|---|
| 1 | `t458.md`, the T458/T448 rows, F741, both papers, data only; my own conventions | `stage1_*.json`, `stage1_saved.sha256` (15:10 UTC) |
| 2 | stage 1 plus T458's `t458_signatures.py`, `t458_features.py`, `t458_classifier.py`, `t458_selfcite.py` (lines 520-559 and the seed list) and `t434_load.py`, read for conventions only | `stage2_*.json`, `checks.csv` |

Before stage 1 I also read Parisel's two output logs `signatures_A.txt` and `signatures_B.txt` (data, not code) and the
first lines of the Timm text. I never opened `stats.py`, `signatures_v27.py`, `grille.py`, `verifier.py`, any t448 script or
`vx.py`, and never ran or imported a t458 script. No header was printed with the awk command; the four t458 scripts above were
read whole after stage 1.

## Stage 1: my own conventions miss the paper's calibration

| Value | Paper | Mine (own tokenizer, Table 1 wording) |
|---|---|---|
| Words in RF1b-e | 37,016 | 37,016 (exact) |
| Sentences | 5,820 | 5,373 (lines) |
| End to start, A / B | 71.0 / 64.3 | 79.2 / 79.8 |
| Information, A / B (n = 1, 2, 3, or 10 chunks) | .5856 / .4980 | .158 / .252 (n = 1); none of the variants fits |
| R2 and CV of the boundary counts, A | .863 / 1.45 | .713 / 1.41 |
| 42 measures, my first code from Table 1 wording | 42 reproduced | 0 of 41 reproduced at 41 of 43 texts; `zipf` not implemented |

By the plan, the Voynich, Bible and generator signature counts were not scored in stage 1. The cause is the unstated step list
below, not T458.

## Stage 2: deciding rows, under the reviewed code's conventions

| Row | T458 value | Recount | Tolerance | Result |
|---|---|---|---|---|
| Gate: Table 1 for A and B (words, E to S, information, Se, Ee, R2, CV, shape) | as printed | all 16 equal | exact | pass |
| Gate: 42 measures against `metrics_paperv1.csv` | 42 (their bar 38) | 42 of 42 | 41 of 43 texts, 4 sqrt(2) SE | pass |
| D1 Voynich, even against odd leaves, A and B, 200 and 1,000 words | 4 of 4 | 4 of 4 in all 8 cells | exact | match |
| D2 Bibles against A, 200 / 1,000 | 3, 3, 3 / 3, 3, 3 | same | exact | match |
| D2 Bibles against B, 200 / 1,000 | 3, 4, 3 / 2, 3, 3 | same | exact | match |
| D2 Bibles, dialect length | A 2, 3, 3; B 2, 2, 3 | same | exact | match |
| D2 11 of 12 Bible cells reach 3 | 11 | 11 | exact | match |
| D3 self-citation, ten seeds, A and B, 200 / 1,000 / dialect length | 3 [3-4] 4 [3-4] / 3 [3-3] 3 [3-4] / 3 [3-3] 3 [3-4] | identical medians and ranges | exact | match |
| D3 archive text (seed 19), same cells | within those ranges | 3, 4 / 3, 3 | exact | match |
| D4 shuffled Voynich A, 1,000 words: information against reference | .526 against .577 | .526 against .577 | 3 dp | match |
| D4 shuffled Voynich passes signature 3 at every size | yes | yes (4 of 4 cells) | exact | match |
| D5 longest published gibberish sample | 482 words | 482; none of 38 reaches 1,000 (31 reach 200) | exact | match |
| D6 forest on published rows: Voynich rows .25-.35 | .25-.35 | .240-.343 (mean of 10 forests) | 4 SE + .005 = .042 | match |
| D6 DC_18 highest gibberish | yes | yes in 10 of 10 forests | all seeds | match |
| D6 self-citation score, median [low, high] of ten seeds | .443 [.394, .508] | .445 [.398, .483] | .059 | match |
| D6 seeds called gibberish | 9 of 10 | 10 of 10 (highest .483, .017 under .5) | gap to .5 within .059 | match |
| D6 Voynich A / B whole text | .398 / .364 | .388 / .370 | .060 / .017 | match |
| D6 2,000-word blocks A / B (not deciding) | .399 [.354, .437] 5 of 5; .362 [.343, .394] 11 of 11 | .387 [.315, .438] 5 of 5; .365 [.344, .386] 11 of 11 | .077 | match |
| D7 end to start at 1,000 words, Voynich / self-citation / Bibles | 65-72 / 42-54 / 21-51 | 65.2-72.0 / 41.5-54.2 / 20.6-50.8 | printed integer | match |
| One piece: Voynich A, A+B, B bits; net A (exploratory) | .209, .234, .281; .087 | .209, .234, .281; .087 | 3 dp | match |

The tenth seed's score is the only place the draw rule decides a call: T458 has one seed at .508, my highest is .483. My
per-seed SD across five repeats is .013, so a repeat can cross .5 (seed 2 repeat 0: .519).

Parisel's English control (`t458.md` line 26) cannot be recounted: its text lives in his code, which was not an allowed input.
It is not a deciding row.

## Unstated steps

The task row and `t458.md` leave these open. Each was taken from the reviewed code and judged under it.

| Step | Papers say | Reviewed code does | Effect on my numbers |
|---|---|---|---|
| Grapheme inventory | "STA1", not listed | 70-entry list with multi-letter units (`aiin`, `dy`, `ldy`, ...); greedy longest match | Mine (35 units): E to S 79.2 against 71.0. Theirs: exact |
| Dialect map | Currier's map, not listed | fixed leaf-number sets for A and B | `$L` tags give 10,615 / 23,248 words against 9,892 / 19,640 |
| Loader | not stated | `<->` is a word break; braces removed, letters inside kept (the committed loader); `?` removed; words with `@`, `'` or digits dropped; one-letter words dropped; lines under two words dropped; a line is a sentence | Word count matches only with these |
| Signature 1 pass band | [56, 86] and [50, 79] | reference mean +/- 15, clipped to [50, 98], reference taken at the sample size | see Sensitivity |
| Signature 2 | bilateral extremity "present" | sample has it exactly when the size-matched reference has it; the reference lacks it at 200 and 1,000 words | passes for any text without it; vacuous at these sizes |
| Signature 3 pass band | at least .29 / .25 | between half and twice the size-matched reference (at least .1) | see Sensitivity |
| Signature 4 | "non-Plateau", no cut | Zipfian if R2 > .85 and CV > .8, Plateau if CV < .5, else Intermediate; on word-initial grapheme counts only | none at the sizes tested |
| Sample of N words | not stated | runs of whole lines with at least N words; mean over all runs in the first 9,892 (A) or 19,640 (B) words; Bibles first 21,000 words; "dialect length" is 10 pieces by sentence count | the counts are means over 24-96 runs, not one sample |
| Leaves held out | not stated | even-numbered leaves scored against the odd-numbered ones, and the reverse | |
| Manuscript file | RF1b-e | the copy in Parisel's repository; `dl/ivtff/RF1b-e.txt` differs in two lines and gives identical A and B sentences | none |
| Bibles | Latin, Italian, German | XML verses as sentences, letters only, one grapheme per character | |
| Information | n not stated for the sample | last grapheme of a word against the first of the next, plug-in; null from three within-line shuffles | |
| Measures | Table 1 wording | draws of whole lines with at least 200 words, wrapping at the end, 100 draws; `worddist_shape`, `chardist_shape`, `ngramdist_shape` are mean minus minimum of the top counts (top 25 words), not the fitted beta; `zipf` is a closed form on the top 25 counts; the `wordbias` columns hold within-line position and `wordbias_lines` hold line position in the sample, the reverse of the Table 1 prose | my first code from the wording matched none |
| Classifier | R randomForest 4.6-14 | scikit-learn forest, 10,000 trees, 6 features; mine: own CART forest, 5,000 trees | forest noise is in the tolerance |
| Voynich A and B for the classifier | not stated | ZL3b paragraph lines by `$L`, `[a:b]` takes `a`, commas split words | |
| Generator | Timm and Schinner's program | a port, ten seeds of 2,800 lines | texts taken from `results/t1063/replay`; first 1,199 of seed 19's 1,200 archive lines equal (the last line ends the text and differs); the rest of the generator is not recounted |
| 42 volunteers | 42 samples | 38 files are in the repository | D5 holds for those 38 |

Single caveat about the paper's own text: Table 1 of the paper and section 5.3 disagree on dialect B (R2 .805, CV 1.53 against
.789, 1.63; end to start 64.3 against 64.1). The reviewed code reproduces the Table 1 values.

## Sensitivity (exploratory; the paper's printed thresholds)

Using the paper's own constants (E to S in [56, 86] or [50, 79], information at least .29 or .25, bilateral extremity required,
non-Plateau) instead of size-matched references:

| Dialect | Words | Voynich (even / odd) | Self-citation, paper constants | Self-citation, reviewed code | Bibles L, I, G, paper constants | Bibles, reviewed code |
|---|---|---|---|---|---|---|
| A | 200 | 3 / 3 | 2 [2-2] | 3 [3-4] | 2, 2, 2 | 3, 3, 3 |
| A | 1,000 | 3 / 3 | 2 [2-2] | 3 [3-3] | 2, 2, 2 | 3, 3, 3 |
| B | 200 | 3 / 3 | 3 [2-3] | 4 [3-4] | 2, 3, 2 | 3, 4, 3 |
| B | 1,000 | 4 / 4 | 2 [2-3] | 3 [3-4] | 2, 3, 2 | 2, 3, 3 |

Under the paper's constants the generator scores 2 in A at both sizes (its end to start, 41-54%, falls under the 56% floor)
while the Voynich scores 3; the Bibles also score 2. Under the issue's rule (the tests discriminate only if the generator
scores 2 or fewer while the Voynich scores more) that would read as discriminating in A (not in B at 200 words, where the generator reaches 3). The refutation therefore holds for the reviewed code's thresholds, not for the paper's printed ones. The
unstated-steps table lists the cause: the code's pass bands and its vacuous signature 2.

## Files

| File | Content |
|---|---|
| `plan.md` | hypothesis, rule, tolerances, variants fixed before counting, amendments |
| `checks.csv` | every check, deciding or not, with source line, tolerance and status; `where` holds file:line for each miss |
| `stage1_*.json` | stage-1 counts (saved and hashed before the code was read) |
| `stage2_*.json` | stage-2 counts |
| `tables.md` | sensitivity table |
| `../../scripts/t1578_sig.py`, `_forest.py`, `_gib.py`, `_feat.py` | stage 1 |
| `../../scripts/t1578_sig2.py`, `_cls.py`, `_report.py` | stage 2 and the comparison |

Run pattern: `nice -n 10 python3 -I -B -u scripts/t1578_X.py DL OUT [REPLAY]`, order sig, forest,
gib, feat, sig2, cls gate, cls score, report. Python standard library only; no process above 4; the longest run (`feat`) takes
about one minute.

Reproduction: Two full reruns under PYTHONHASHSEED 0 and 3 (`~/out1181/rerun.sh`) gave byte-identical output for all 10 result files (checks.csv, stage1_*.json, stage2_*.json, tables.md), and both equal the files in `results/t1578/`. Set and dict iteration is sorted or insertion-ordered; seeds are fixed in the scripts.

## Open leads

- The ten seed texts depend on a generator port that only one archive text (1,199 lines) checks. A second independent port, or the
  Java original run for ten seeds, would close D3 fully.
- Signature 2 passes by absence at 200 and 1,000 words. A sample-size-aware extremity measure would make the signature informative.
- Signature 1 separates the generator (41-54%) from the Voynich (65-72%) at 1,000 words; with the paper's floors it is the
  one signature that does the work.
