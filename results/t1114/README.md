# T1114: independent recount of T828 (issue 717)

Verdict: **supported**. Every count, D and p value that the issue lists reproduces from T828's README, plan and issue: ZL3b 25 against 18 (D +7, p .157 against .153), IT2a 24 against 18 (D +6, p .201 against .204), the 5% plant called in 994 and 964 of 1,000 copies (published 996 and 964). One beside item disagrees: the ZL within-page offset (3,414 pairs and D +11 against 3,423 and +6). It carries no call in T828.

Plan `plan.md` (sha256 in `plan.sha256`) was pushed before any check. Python 3.10.0, standard library, one process at below-normal priority. Solver commit `git log -1 --format=%h -- solver` is 73d38a1c; the solver was not built or used.

## Result against the acceptance rule

| Item | Published | Mine | Tolerance | Result |
|---|---:|---:|---|---|
| ZL3b turns / pages / joins | 208 / 226 / 17 | 208 / 226 / 17 | exact | pass |
| IT2a turns / pages / joins | 207 / 225 / 17 | 207 / 225 / 17 | exact | pass |
| ZL3b forward-only, all 225 turns: exact, within one edit | 5, 25 | 5, 25 | exact | pass |
| ZL3b F, R, D, discordant | 25, 18, +7, 35 | 25, 18, +7, 35 | exact | pass |
| IT2a F, R, D, discordant | 24, 18, +6, 36 | 24, 18, +6, 36 | exact | pass |
| D needed at p .05 (exact tail) | 11, 12 | 11, 12 | exact | pass |
| ZL3b p (10,000 draws, seed 1114) | .153 | .1571 (exact .1553) | .142 to .164 | pass |
| IT2a p | .204 | .2009 (exact .2025) | .192 to .216 | pass |
| ZL3b plant called at .05 | 996 | 994 | 990 to 1,000 | pass |
| IT2a plant called at .05 | 964 | 964 | 947 to 981 | pass |

Beside, no call and no weight on the verdict:

| Item | Published | Mine | Result |
|---|---:|---:|---|
| ZL3b V1: F, R, D, discordant, p | 25, 19, +6, 36, .206 | 25, 19, +6, 36, .1982 | pass |
| [a:b] groups in ZL3b | 817 | 817 | pass |
| Scramble called at .05, ZL3b / IT2a (bar 70) | 20 / 21 | 14 / 30 | pass bar |
| Reversal flips D exactly | exact | exact | pass |
| Latin: turns, D, p | 477, 0, .58 | 477, 0, .576 | pass |
| Timm T795: turns, D, p | 2,692, +295, <.0001 | 2,692, +295, .0001 | pass |
| Quire joins F, R: ZL3b / IT2a | 0, 1 / 0, 0 | 0, 1 / 0, 0 | pass |
| Language B: ZL3b D, discordant; IT2a D | 0, 12; -3 | 0, 12; -3 | pass |
| ZL3b language A D | +7 | +7 | pass |
| Within-page offset, IT2a: pairs, D, p | 3,425, +4, .46 | 3,425, +4, .451 | pass |
| Within-page offset, ZL3b: pairs, D, p | 3,423, +6, .43 | 3,414, +11, .368 | **differs** |
| T808 Table 14 and 15 page orders | not stated in my sources | not run | the orders are not in the sources I may read |

Scramble counts are rare events (SE 4 to 5), so 14 against 20 and 30 against 21 sit inside sampling noise. The sampled p values differ from the exact tails by up to .005; the exact tail for IT2a V1 (.2025) is below the published .206 by .0035, inside the band.

## How independent

- Read before the plan: `results/t828/README.md`, `plan.md`, issue 431. T828's plan defers every definition to T827, so I also read `results/t827/plan.md` and issue 430 (a documented dependency, not a script).
- By accident I saw the first lines of `results/t828/controls.csv` and `gates.csv` before writing the plan. That showed Latin 477 turns with F 12 and R 12, Timm 2,692 with F 652 and R 357, the within-page offset pair counts with F and R, and the ZL .0125 plant count 475. The README lacks those splits, so the Latin, Timm and offset pair counts are not blind. The headline counts, D, p and plant targets were in the README.
- Counts were committed in four passes before I read any script: blind (`blind/`, 207 pages, every count off), page convention fitted from page counts (`pass2_pages/`), then `scripts/t827_direction.py`'s token reader was read for the token step (`pass3_strict/`, all headline counts exact), then gates, controls and beside items (`run1/`).
- Reviewed code read after counts: the reader's `parse` and `Corpus` in `t827_direction.py` and its `latin_pages` and offset loop in `cmd_controls`. I did not import or run it, and read no T828 script, `scores.csv`, `verdicts.csv` or log.
- A `grep` listing of `t827_direction.py` printed lines 97, 99, 108 and 124 (the plant's eligibility test and overwrite, the plant's F and R rescoring, the scramble's draw from a pool) before I wrote my gates. I wrote the gates from the plan afterwards, but that sighting is not blind.
- The tokenizer, the page set, the Latin stop rule and the offset rule are therefore fitted from the reviewed code, not independent confirmation. The page set was fitted from the published page counts first. The label rule, the null and the sign-flip test were mine and unchanged by the reviewed code; the plant and scramble follow the plan, with the sighting above.
- One exploration I discarded: before reading the reviewed code I searched subsets of label locus subtypes and found subsets that reach F/R 25/18 and 24/18. I did not keep the list. Counts alone do not pin label subtypes, and I treated that search as fitting, not recounting; I kept "type starts with L" (my blind default), which the reviewed reader also uses.

## Unresolved

ZL3b within-page offset: 3,414 pairs against 3,423, F 572 and R 561 against 563 and 557. IT2a matches exactly under the same code. I tried the paragraph-flag rule (2,553 pairs), skipping the marker test on the third line (3,445) and dropping the type test on the middle line (3,414). The nine pairs are not identified, so `checks.csv` lists the file only. It is a beside item with no call, and the reviewed data copy may differ from `dl/ivtff/ZL3b-n.txt`.

## Unstated steps

See `unstated.csv` (step, plan text, convention, source, effect of the alternative, status) and `final/unstated_effects.csv` (measured counts per toggle). The effects table shows the headline counts depend on three of them: the page set, the token rule and the label rule.

## Files

```
results/t1114/
  plan.md, plan.sha256       frozen before any check
  checks.csv                 every check with failing cases as file:line
  unstated.csv               unstated-steps table
  final/                     raw run: scores, gates, controls, language_split, unstated_effects, logs
  blind/ pass2_pages/ pass3_strict/ run1/   earlier committed passes
scripts/t1114_recount.py     DL OUT --phase scores,gates,controls,beside   (about 40 s)
scripts/t1114_toggles.py     DL OUT                                         (about 5 s)
```

A second run from a scratch folder gave byte-identical `checks.csv`, `scores.csv`, `gates.csv`, `controls.csv`, `language_split.csv`, `unstated_effects.csv` and logs.
