# T892: does an independent recount reproduce T867's short line-end runs?

**Refuted by the letter of the rule fixed in plan.md, in ZL only. The cause is one parse step T867's plan does not state.**
With that step added, every number matches to 1e-16.

Recount written from results/t867/plan.md and README.md alone (scripts/t892_recount.py, pure Python, exact means,
analytic p). T867's scripts and score.json were opened only after the recount was on disk.

## Controls (my code, run first)

| Control | Result | Passes |
|---|---|---|
| C1 hand fixture (D = -59/144, SE = 53/144, placebo D = 0, SE = 1/6) | all 10 quantities equal | yes |
| C2 unplanted, 100 copies, marks exchanged within frame | supported 0 (ZL), 2 (IT2a); mean D +.0006 | yes (at most 5) |
| C3 plant of 10 points, 20 copies | supported 20 and 20; mean D -.109, -.110 | yes |
| C4 two full runs | byte-identical | yes |

## Result, parse as I fixed it before running (primary)

| Reading | Quantity | T867 | Recount | 3 decimals |
|---|---|---:|---:|---|
| ZL | line-end runs kept / pages | 451 / 80 | 451 / 80 | pass |
| ZL | all line-end runs / frame unseen | 695 / 244 | 695 / 244 | pass |
| ZL | D | -.06255 | -.06237 | **FAIL** (-.063 vs -.062) |
| ZL | SE | .022507 | .022483 | **FAIL** (.023 vs .022) |
| ZL | p | .00273 | .00277 | pass |
| ZL | placebo runs / D / SE | 1181 / -.00236 / .01274 | 1180 / -.00204 / .01275 | runs **FAIL**; D, SE pass |
| ZL | placebo p | .4265 | .4364 | **FAIL** |
| IT2a | line-end runs / D / SE / p | 450 / -.07796 / .02236 / .000245 | identical to 14 digits | pass |
| IT2a | placebo runs / D / SE / p | 1163 / +.00074 / .01362 / .5218 | identical to 14 digits | pass |

Decisive checks: 18 of 22 pass (checks.csv). All four failures are ZL. The call is the same: supported in both readings
(p <= .005, placebo D above D/2), refuted in neither.

## Cause (concrete cases)

scripts/t806_tie.py:40 deletes `'` from every word (`re.sub(r"[{}']", "", w)`). T867's plan.md says "Parse:
scripts/t806_tie.py" and does not say that apostrophes go. I kept `'` as a plain glyph, so `d{ch'}edy` and `dchedy`
were different frames.

- dl/ivtff/ZL3b-n.txt:4785 (f81v.19), placebo word `d{ch'}edy`: with `'` kept its frame has no other mid-line run, so the
  placebo run is dropped (1180). With `'` removed it joins `dchedy` and is kept (1181).
- dl/ivtff/ZL3b-n.txt:7078 (f105v.11), line-end word `kaii{i'h}dy`, and 29 mid-line words (cases_apostrophe.txt)
  move frames the same way. They shift the frame means and the page levels, hence D by .0002.
- IT2a has no `'`, so it matches without the step.

Variant V7 (`'` dropped, exploratory, found by reading t806_tie.py after the recount): 22 of 22 decisive and 54 of 54
secondary checks pass, largest difference 1.4e-16. That includes the "beside" rows and the lower bound.

## Reading the T867 code, as the rule asks

| Item | Finding |
|---|---|
| Set iteration | Only `sorted(set(keys))` (t867_squeeze.py:59) and a page count. D and SE do not depend on set order. Copies use `Random(f"867:...")`, which does not depend on the hash seed. |
| Gap parse | `<~>` becomes `<->` (t806_tie.py:36). Segments split on it, then words split on `.`, `,` and spaces (t806_tie.py:41). The segment index is dropped by t867. Equal to treating both as word spaces. A `,` is a word space, as in my primary. |
| Frame drop | Line-end runs need a mid-line frame count of at least 1 (t867_squeeze.py:77); the placebo needs at least 2 after leaving its own run out (t867_squeeze.py:75). Pages with no mid-line B run are dropped. Same as the plan. |
| Pages | fRos is read (LOCUS regex `f\w+`). Both readings match with fRos in, so no fRos mismatch. |
| `[:y]` with empty first alternative | Becomes `'` then is stripped (t806_tie.py:38,40). One line, f89v2.21; no effect. |

## Exploratory variants (labeled so; only locate sensitivity)

| Variant | ZL D | ZL runs / unseen | ZL p | Matches T867 |
|---|---:|---|---:|---|
| primary | -.0624 | 451 / 244 | .0028 | no (see above) |
| V1 comma joins | -.0506 | 435 / 380 | .0202 | no |
| V2 mid-line from word 0 | -.0658 | 457 / 238 | .0015 | no |
| V3 collapse e and i both | -.0626 | 456 / 239 | .0025 | no |
| V4 braces opaque | -.0631 | 449 / 240 | .0027 | no |
| V5 `@NNN;` unreadable | -.0623 | 451 / 235 | .0028 | no |
| V6 jackknife refits frames | -.0624 (SE .025) | 451 / 244 | .0064 | no |
| V7 apostrophe dropped | -.0625 | 451 / 244 | .0027 | **yes** |

IT2a is unchanged by V4, V5 and V7. V1 reads the plan's ZL `,` as joining and moves D to -.051 (p .020), so the
comma rule matters and T867's plan states it only through its script. Under V6 the p would be .0064 (ZL) and
.001 (IT2a), above the .005 bar for ZL; the plan's wording ("delete one page at a time") is read as fixed per-run
values, which is what T867's code does.

## Limits

- The recount shares the e/i frame and page-level wording of the plan with T867, so it checks the arithmetic and the
  parse, not whether the design is sound. The gate and power runs were not repeated.
- The README row "frame means from B lines only" was not recomputed.
- Nothing here depends on Monte Carlo draws except C2 and C3.

## Files

- plan.md (before any check), checks.csv (every comparison), recount.json, variants.json, c1_fixture.json,
  c234_controls.json, cases_apostrophe.txt, run_all.log, fixture_input.txt
- scripts/t892_recount.py, scripts/t892_compare.py, scripts/t892_cases.py

## Run

    nice -n 10 python3 -I -B scripts/t892_recount.py dl/ivtff results/t892 all
    nice -n 10 python3 -I -B scripts/t892_compare.py dl/ivtff results/t892
    python3 -I -B scripts/t892_cases.py dl/ivtff results/t892
