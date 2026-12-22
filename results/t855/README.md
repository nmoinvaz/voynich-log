# T855: independent recount of T848

**Verdict: refuted as stated, with a narrow cause.** Recomputed from `results/t848/plan.md` and `README.md` alone, none of T848's four cells reproduces: tokens, types and rho all differ. T848's numbers do reproduce exactly (counts equal, rho equal to 4 decimals) once two choices that the plan never states are added. Both are in `scripts/t848_brevity.py`. The conclusion (all four cells supported) survives under the plan-only reading.

Plan: [plan.md](plan.md), hash in `plan.sha256`, written before any count. Scripts: `scripts/t855_recount.py` (own code, no T848 import), `scripts/t855_checks.py`. Tables: `recount.csv`, `checks.csv`.

## Cells

| cell | T848 tokens / types / rho | plan-only reading | script's reading |
|---|---|---|---|
| ZL3b-A | 10,672 / 569 / -.2280 | 11,194 / 606 / -.2477 | 10,672 / 569 / -.2280 |
| ZL3b-B | 22,782 / 983 / -.2453 | 23,033 / 1,001 / -.2382 | 22,782 / 983 / -.2453 |
| IT2a-A | 10,534 / 567 / -.2353 | 11,081 / 616 / -.2498 | 10,534 / 567 / -.2353 |
| IT2a-B | 22,584 / 1,001 / -.2393 | 22,797 / 1,017 / -.2408 | 22,584 / 1,001 / -.2393 |

p_neg is .0001 (the floor at 10,000 draws) in every cell under both readings. A second rho implementation (pairwise ranks, exact fractions) agrees to 1e-9.

## The two unstated choices (failing cases)

1. **`<->` joins words.** `scripts/t848_brevity.py:45` deletes every `<...>` tag, so `shekal<->olkar` becomes one token `shekalolkar`. The IVTFF format file says `<->` marks a drawing in the text and "implies a word space". The plan says nothing. 522 and 214 such joins in ZL3b A and B, 556 and 213 in IT2a. Splitting at `<->` gives the plan-only column.
2. **`fRos` is dropped.** The page regex at lines 41 and 43 (`f\d+[rv]\d?`) skips the rosette page. ZL3b tags it `$L=B` and it holds 11 `P` lines, 37 tokens. IT2a has no `fRos` page, so only ZL3b-B changes. The plan says cells are "by Currier A and B" and does not exclude it.

Effect of splitting at `<->` and keeping `fRos`: rho moves by +.007 to -.020 (largest in ZL3b-A, -.228 to -.248), types by +16 to +49. Every cell is still below -.15 with p_neg .0001, so T848's calls do not change. The README's "-.228 to -.245" would read "-.238 to -.250".

Two other reading choices matched the script without being stated in the plan: `{..}` ligature braces unwrapped (not dropped), and `,` as a word separator like `.`. Dropping braces changes ZL3b counts; keeping the comma changes ZL3b counts and rho (sensitivity rows in `recount.csv`, exploratory).

## Script review (C6, C7)

* Tokenization, A/B split from `$L=` (`A`/`B` only), `P*` loci, first branch of `[a:b]`, `[a-z]+` filter, glyph length with `ch`/`sh` as one, 3+ token cut: as the plan, apart from the two choices above.
* Types are sorted by (-count, word) at line 59. Mid-ranks make the order irrelevant. The input files are byte-identical to `dl/ivtff` (sha256 compared).
* Gates permute the lengths before planting or testing (`:115`, `:173`). The real (count, length) pairing and real rho never enter. The cell's count vector and length multiset do enter, as the plan says. Control stretch sizes (11,200 and 23,000, line 21) echo Voynich token counts, not rho. `score` refuses to run unless gates, controls and determinism pass (`:287-296`). C7 passes.

## Not done

Bible controls were not rerun. Bootstrap intervals, gates and determinism were not recomputed.

## Fix

State both choices in `results/t848/plan.md` or README, or rerun with a split at `<->` and `fRos` kept. This task changes no T848 file.
