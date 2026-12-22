# T944: does an independent recount reproduce T938's frequency-spelling link?

**supported.** Rebuilt from results/t938/plan.md and README.md only, the four rank correlations come to .639, .636, .638 and .636 under my own reading of the unstated steps. They are within .005 of the reported .635, .631, .638 and .634, and every call is high. Under the reviewed code's reading of the unstated steps they match to five decimals, with the same token and type counts.

Plan: [plan.md](plan.md) (hash in plan.sha256), [plan_amend1.md](plan_amend1.md) (one control amended before any manuscript count). Script: `scripts/t944_recount.py`. Checks: [checks.csv](checks.csv), 34 rows, 0 failing, so no file:line to list.

## Controls (own code, run first)

| Control | Texts | rho | Needs | Result |
|---|---|---|---|---|
| Latin, English, German Bible stretches, 34,233 words | 3 | .12, .20, .22 | low | pass |
| (b) chain trained on ZL3b types, as planned | 3 | .450, .451, .464 | high | failed, specification error (below) |
| (b amended) chain trained on ZL3b tokens, 34,233 words | 3 | .607, .607, .607 | high | pass |

Control (b) as planned drew words from a chain trained on types, each once. That text has about 17,700 types in 34,233 tokens, so it has almost no frequency structure to score. I recorded the output (controls_v1.csv) and amended to a token-trained chain before any manuscript count. The amended texts sit inside the .59 to .62 T938 reports for its Voynich-trained chains. The amendment is post hoc.

## Recount ([score.csv](score.csv) plan reading, [final.csv](final.csv) code reading)

| Cell | Reported rho (se) | Plan reading rho (se) | Code reading rho (se) | Call |
|---|---|---|---|---|
| ZL3b, eva | .63549 (.00814) | .63869 (.00772) | .63549 (.00720) | high |
| ZL3b, runs | .63109 (.00689) | .63591 (.00756) | .63109 (.00785) | high |
| IT2a, eva | .63763 (.00703) | .63847 (.00740) | .63763 (.00752) | high |
| IT2a, runs | .63386 (.00713) | .63619 (.00693) | .63386 (.00672) | high |

Tokens and types under the code's reading: ZL3b 34,233 and 6,868, IT2a 33,878 and 6,947, as reported. Under my plan reading ZL3b has 34,525 and 7,105 (EVA), IT2a 33,956 and 7,018.

The widest gap is ZL3b runs, +.0048, inside the .005 bar. It closes when the code's seed label is used. The ses differ by at most .0009: the bootstrap draw order differs, and 200 draws give a noisy se.

## Unstated steps (plan defects, not failing checks)

Effect = change in rho when only that step is switched from the code's reading to mine, others at the code's reading. Range over the four cells.

| Step | T938 plan says | Reviewed code does | My reading | Effect on rho | Code |
|---|---|---|---|---|---|
| Unreadable words | nothing | drops every word with a character outside a-z after markup is resolved: `?`, `@NNN;`, apostrophes (about 292 ZL3b tokens and 78 IT2a tokens against my reading) | keep, `@NNN;` one glyph | +.0005 to +.0024 | scripts/t918_run.py:46 |
| Glyph units | "glyph", "EVA units" | `ch`, `sh` single; `cth ckh cph cfh` are three units each | `c[tkpf]h` also single | -.0014 to -.0058 | scripts/t932_run.py:19 |
| Run units | "run units" undefined | `ch`, `sh`, a run of e, a run of i | same | none | scripts/t932_run.py:19 |
| Backoff | "trigram chain with backoff" | add-.1 unigram, then (c+p)/(n+1) at bigram and trigram when the context was seen | Witten-Bell | +.0027 to +.0056 | scripts/t938_run.py:44-46 |
| Fold seed label | `Random(f'938:{label}')` | label `fold:{reading}:{units}` | own seed | -.0017 to +.0022 | scripts/t938_run.py:68 |
| `[a:b]`, `{..}` | nothing | first reading; braces dropped | same | none tested | scripts/t918_run.py:44 |
| Gaps, commas | "as spaces" | `<->` `<~>` and `,` split words | same | none | scripts/t918_run.py:43,45 |
| Locus marker | "P loci" | any marker or none, locus type starts with P | same | none | scripts/t918_run.py:41-42 |
| Types per length | "pooled by type count" | all-equal counts dropped; each length weighted by its types | same | none | scripts/t938_run.py:57-63 |

The README's rule never says words with unreadable glyphs are dropped, yet the as-filed counts (6,868 types) already exclude them. Its "rare glyphs dropped" check (6,416 types) is a further cut.

## Sensitivity (exploratory)

All 96 combinations of parse (mine or code), glyph units, chain (Witten-Bell, the code's, stupid backoff) and seed give rho .628 to .642 ([grid.csv](grid.csv)). Eight fresh fold seeds under the code's reading move rho by an SD of .0005 to .0009 ([seeds.csv](seeds.csv)). No variant comes near .45.

## Monte Carlo

Fold assignment and the bootstrap are random draws. The call does not depend on them: rho - 2se is about .62 against a bar of .45. The rho values differ by the fold seed only in the third decimal.

## Limits

- Medieval and code controls were not run, as the task allows. Only the manuscript arithmetic is reviewed, plus a Bible and a chain control of my own.
- This recount shows the numbers follow from the rule. It does not test the gate or the reading of what a high call means.
- The claim that no natural text, code or generator among T938's controls reaches .413 was not recounted.

## Run

```
cd ~/v/vr && OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --no-project --with numpy python -I -B -u scripts/t944_recount.py DL results/t944 STEP
```
STEP: controls, score, final, grid, seeds. Each takes 10 to 60 seconds.
