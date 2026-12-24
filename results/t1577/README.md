# T1577: independent recount of T452's Latin and vernacular mix split

**Verdict: supported, under the reviewed code's conventions for the steps the report leaves unstated.**
Not supported by an independent reading alone: from the report and task row only, I could not recover the
trait definitions, loader, layout or function list (22 deciding rows differ in phase 1, all traced to
unstated steps). After reading the reviewed scripts and re-implementing their conventions (phase 2), every
deciding value matches and the call follows. Two non-deciding statements in the report do not hold as written.

Question behind it: could Currier A and B be one text written as two mixes of Latin and a vernacular?
T452 says no (refuted): the best of 48 mixes ties the plain-text baseline. This recount agrees with the call.

## Method
- Phase 1 (own definitions, written before reading any T452/T448 code): `scripts/t1577_texts.py`, `_voy.py`,
  `_traits.py`, `_mix.py`, `_calib.py`, `_score.py`, `_run.sh`, `_hash.sh`. Outputs: `calib.json`, `run1/`,
  `run2/`, `hash/`, `own_scores.md/json`, `f1_variants.txt`.
- Phase 2 (reviewed conventions re-implemented after phase 1 was saved; nothing imported or run from
  T452/T448): `scripts/t1577_rev.py`, `_revcheck.py`, `_rev_seeds.sh`, `_rev_hash.sh`. Outputs: `rev/`,
  `rev_run2/`, `rev_h0..4/`, `rev_delete/`, `rev_scores.json`, `rev_seed_table.json`.
- `scripts/t1577_checks.py` builds `checks.csv` (146 rows, column `phase` = `own-1` or `rev-2`).
- Plan with tolerances: `plan.md` (written before any count; Addendum A written between the phases).
- Pre-plan disclosure: while locating F548 a grep over findings.csv also printed F1205 (T1123, a replay of
  T452). It says drift depends on the hash seed and that `results/t452/t452.md:57` shows one mix reproducing
  R. I did not use either to choose a definition. Of the reviewed files I read only `results/t452/REPORT.md`
  and `results/t448/t448.md` before phase 1. Scripts were read after phase 1.

## Results (phase 2, all deciding rows)
| Quantity | Logged | Recount | Match |
|---|---|---|---|
| Latin tokens / function tokens | 60,010 / 23,245 | 60,010 / 23,245 | yes (list copied from the reviewed script) |
| Voynich A edge, R, halves, word-pair MI, R_last, types | +.119, .08, +.189, +.060, .491, 2,966 | .1187, .0845, .1895, .0600, .4915, 2,966 | yes |
| Voynich B, same six | +.225, .14, +.259, +.082, .615, 2,307 | .2252, .1377, .2589, .0817, .6147, 2,307 | yes |
| T448 plain-text table (Bible, Pliny, Timm; A and B; six traits) | printed | 36 values | yes (R_last within .0025) |
| Six-trait target set and order | edge, R, halves, word-pair MI, R_last, types | same (from printed T448 values, band max(.25 A, floor)) | yes |
| Glyph-bigram JSD, Voynich A vs B | .094 | .0938 | yes |
| Bible(A) vs Pliny(B) / Pliny(A) vs Bible(B) | 0 / 4 | 0 / 4 (halves, word-pair MI, R_last, types) | yes |
| Timm, one text in both layouts | 0 | 0 | yes |
| Best same-text pair | 2 | 2 | yes |
| Best mix pair of 48, seeds 452, 453, 454 | 4, 4, 4 | 4, 4, 4 | yes |
| Mix pairs scoring 4, seeds 452, 453, 454 | 3, 4, 3 | 3, 4, 3, same pairs | yes |
| JSD of the pairs scoring 4, seed 452 | .025-.054 | .0249-.0544 | yes |
| Best score among the 9 pairs with JSD within 25% (exploratory) | 3 | 3 (9 pairs) | yes |
| f=0 equals Latin; f=1 keeps every function token; content replaced | yes; 99.6% It, 100% De | yes; .9964, 1.0 | yes |
| Realized shares, Italian .25/.5/.75 | .248/.496/.745 | .2475/.4965/.7451 | yes |
| Realized shares, German .25/.5/.75 | .248/.498/.748 | .2482/.4984/.7479 | yes |
| Latin, German f=1, Italian f=1 types per 10k in B | 3,068; 1,926; 2,129 | same | yes |
| Call | refuted (best mix does not beat the better baseline order) | refuted at all 12 seeds (452-463): best mix 4, baseline 4 | yes |

Seeds 452 to 454 replay the reviewed generator's draws (one `random.Random(seed).random()` per Latin token),
so they compare exactly. Seeds 455 to 463 only show spread. R_last uses a fresh generator in my code (the
reviewed code shares one with its end-lock windows), judged within .0025 (4 SE at SE .0003, plus half a digit).

## Determinism
| Check | Result |
|---|---|
| Phase 1, two runs, 12 seeds | byte-identical (4 files) |
| Phase 1, seed 452, PYTHONHASHSEED 0-4 | one sha256 for all five |
| Phase 2, two runs (base, seeds 452-454) | byte-identical |
| Phase 2, base and seed 452, PYTHONHASHSEED 0-4 | byte-identical to the main run |
| `checks.csv`, two builds | byte-identical |

## Unstated steps (plan defects, not failing checks)
Phase 1 column = my first choice. Reviewed column = what the scripts do; phase 2 uses it.
| Step | Phase 1 choice | Reviewed convention | Effect on phase 1 |
|---|---|---|---|
| Loci kept | P, L, C, R lines, all flags | `P` loci only, flags `@+*=~&`; A/B from page `$L` | Voynich A/B token counts 11,559/23,455 vs 11,194/22,996 |
| Letters inside `{..}` | deleted, and kept (both run) | kept ("keep ligature glyphs") | logged values reproduce only with them kept: deleted gives types 2,894/2,273 (`rev_delete/`), so no pre-T796 loader judgement is needed |
| `[a:b]`, commas, `<->` | first, break, break | first, break, break | none |
| Words with `'`, `?`, `@nnn;`, digits | `'` dropped, `?` words dropped | whole word dropped unless `[a-z]+` | small |
| Glyph units | cth ckh cph cfh ch sh | same | none |
| Layout | Voynich line lengths in words | pages, paragraphs, lines; greedy wrap by glyph width, scale = mean glyph length of stream words 0-20,000 over Voynich's | all pair values |
| B stream offset | 30,000 for all long texts | Bible and Pliny 30,000 in T452; in T448 Pliny 30,000 (whole file is over 200,000 words) and Bible 0; Timm 0 | decides Bible B values |
| Latin and Pliny tokens | lowercase letters; Pliny books 20-27 | u/v and i/j merged, `a-z` only; Pliny whole file, notes removed, headings kept | Pliny types 3,481 vs 4,272 |
| Function lists | 229-word Latin list cut to 190 by frequency; no vernacular list | hand lists (Latin about 230 words, Italian, German) | function tokens 24,325 vs 23,245 |
| Mix draws | Bernoulli per token per f | one uniform per Latin token shared by all f and both vernaculars (nested) | which tokens change |
| Vernacular pick | position floor(j m / n) | `int((j+.5) m / n)`, clamped | f=1 types 1,401/1,583 vs 1,926/2,129 |
| Edge MI | 40 shuffles of pairs within lines | pairs across lines within a page; null = 5 within-page word shuffles | .138/.249 vs .119/.225 |
| R | edge / adjacent-sign MI | same | follows edge |
| Halves | halves of words, MI / entropy of words | words of 4+ signs, `w[:n//2]`, `w[n//2:]`, excess / min(entropy of either half) | .157/.188 vs .189/.259 |
| Word-pair MI | all within-line pairs | 10 subsamples of 4,000 pairs, 5 shuffles each | .100/.191 vs .060/.082 |
| R_last | not recoverable | (I(last sign; rest) - null) / H(last sign), words of 2+ signs whose rest occurs 20 or more times | not scored in phase 1 |
| Types per 10k | types in first 10,000 words | types in first 10,000 times 10,000 / min(10,000, n) | none at these sizes |
| Floors and bands | none stated | edge .02, R .02, word-pair .01, halves .03, types 300, R_last .03; band max(.25 A, floor) | phase 1 used 0 and .25 of the Voynich gap |
| JSD | glyph bigrams of raw words | within-word bigrams with `^` `$`, over the poured layout text | .0918 vs .094 |

The report itself states none of the above: it names 12 traits and a "scorecard band" but defines neither.
The 6-trait set is the only part recoverable from the report and the T448 table.

## Failing cases (file:line)
| Row | Finding | Location | Deciding |
|---|---|---|---|
| R_j4_all | The JSD range .025-.054 of the pairs scoring 4 holds at seeds 452 and 454 (.0243-.0563). At seed 453 the added pair German .25 -> German 1 scores 4 with JSD .0942, equal to the Voynich's .0938. Over seeds 452-463 the range is .024-.094 | results/t452/REPORT.md:41 (also F548) | no |
| R_ceiling | "So mixing can score at most 4 of 6" does not follow from "B < A in every text". That holds for each text against itself (checked: every text, seed 452). Pairs can differ: German .75 in A with Latin in B has R +.021, above the .02 floor. Edge is never reached (best cross pair +.016). That pair scores 2, so the best score of 4 and the call are unaffected | results/t452/REPORT.md:43 | no |
| phase 1, 29 rows | Own definitions differ from the printed values; see the table above | results/t452/REPORT.md:21-28, results/t448/t448.md:20-53 | defects, not failures |

## Own-definition scores (phase 1, exploratory)
Five traits only (R_last was not definable). Floor .25 of the Voynich gap: best mix 3, Pliny(A) Bible(B) 3
(halves, word-pair MI, types), Bible(A) Pliny(B) 0, Timm 0, at all 12 seeds. With floor 0, Timm scores 4,
so a floor of 0 is not the report's rule. The call (no mix beats the baseline) holds under these definitions too.

## Caveats
- The verdict depends on the baseline order, as the report says. With Bible in A and Pliny in B (0) the best mix would win.
- Phase 2 re-implements the reviewed code, so it checks arithmetic, draws and bookkeeping, not the choice of traits, floors or lists.
- At most 4 processes: once, 7 niced processes ran together for about two minutes (extra seeds launched before the earlier batch had finished).
- No downloads; Python 3 standard library only; nothing committed or posted.

## Open leads
- Define the 12 traits, the floors and the function lists in the T452 plan, so a reader can recount from the report.
- Count pair scores per trait across pairs, not per text, before stating a ceiling; report the JSD of every pair that scores 4 at every seed.
- The score is carried by the f=1 B text, whose types collapse (1,926 and 2,129 against 3,068 for Latin); a pick that keeps type counts would test whether the 4 survives.
