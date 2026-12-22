# T891: does an independent recount reproduce T881's touching-word order?

Recount written from results/t881/plan.md and README.md alone (`scripts/t891_recount.py`), then
compared with results/t881/score.json. Scripts t881_order.py and t806_tie.py were read only after the
recount, to trace differences.

## Verdict

**The numbers reproduce. The stated rule does not pin them down.**

- Read literally (one character per glyph, every P line counted for "lines // 2"), 13 of 32 checks
  pass and S, the S null mean (IT2a) and the placebo row fail.
- With two readings the plan leaves open, all 32 checks pass, and S, T, pair counts and adjacencies
  match to 15 digits or exactly. Both readings are what the code does.

By the filed call rule (refuted if any check fails with a concrete case) the literal recount is
**refuted as specified**: plan.md fixes neither the glyph unit nor what "lines" counts. By content,
T881's S, null mean, pair counts, p and placebo row follow from its rule once those two are read as
the code reads them. Nothing in the T881 result is wrong. Its plan.md needs two lines.

## Results

| Check | ZL T881 | ZL recount | IT2a T881 | IT2a recount |
|---|---:|---:|---:|---:|
| interior readable words | 26,411 | 26,411 | 25,874 | 25,874 |
| pairs touching twice or more | 1,887 | 1,887 | 1,789 | 1,789 |
| adjacencies in them | 6,091 | 6,091 | 5,705 | 5,705 |
| S | .0568 | .0568 | .0480 | .0480 |
| T | 434.41 | 434.41 | 337.97 | 337.97 |
| S over exchanged copies | .0132 | .0130 | .0112 | .0111 |
| S minus that | .044 | .044 | .037 | .037 |
| adjacent p | .001 | .001 (999) | .001 | .001 (999) |
| placebo pairs | 1,401 | 1,401 | 1,281 | 1,281 |
| placebo adjacencies | 3,900 | 3,900 | 3,627 | 3,627 |
| placebo S | -.0329 | -.0329 | -.0165 | -.0165 |
| placebo p (9,999 draws) | .774 | .776 | .311 | .325 |
| share of slots the exchange changes (exact) | 57% | 56.7% | 58% | 57.9% |

Currier A and B rows (pairs, adjacencies, S) also match: ZL A 465/1,328/.048, B 1,422/4,763/.058;
IT2a A 416/1,176/.045, B 1,373/4,529/.048.

Monte Carlo: null mean, p and the placebo p come from draws (1,999 in checks.csv; 9,999 in recount_g3_pslots_d9999.json). The null
mean cannot be exact: the n >= 2 filter makes T non-linear in the counts. The share of changed slots
can be, and is. The IT2a placebo p is .325 over 9,999 draws against .311 over T881's 999 (1 standard error of the 999-draw p is .015).

## Where the literal reading fails

Per reading, which checks pass (32 each):

| Reading | Pass | Failing |
|---|---:|---|
| one character per glyph, all lines | 13 | S, S minus null, Currier A/B S, placebo pairs, adjacencies, S, p, null |
| glyph units cth ckh cph cfh ch sh | 23 | placebo pairs, adjacencies, S, null mean, p |
| glyph units, lines with slots | 32 | none |

1. **Glyph unit.** plan.md:20 says "last glyph, first glyph" and README.md:96 says `daiin` is five
   glyphs. Neither says `cth ckh cph cfh ch sh` are one glyph each. The code reads them as one:
   `scripts/t806_tie.py:40` (`@\d+;|c[tkpf]h|ch|sh|.`), used for the cell key at
   `scripts/t881_order.py:110` and the J table at `scripts/t881_order.py:151-157`. Case: ZL f1r.1
   `cthres`, first glyph `cth` in T881 and `c` in the literal recount. Literal S is .0629 (ZL) and
   .0518 (IT2a) against .0568 and .0480. A two-glyph `ch sh` only reading is also off (.0566, .0477).
2. **Lines for the placebo.** plan.md:33 says "line j + lines // 2, wrapping". The code counts only
   lines that hold at least one slot (three words or more): `scripts/t881_order.py:132-141`. Counting
   every P line gives 1,383 and 3,792 placebo pairs and adjacencies in ZL (1,401 and 3,900 in T881),
   and 1,271 and 3,550 in IT2a (1,281 and 3,627).

Both are plan gaps, not errors in the result. Placebo p under the literal reading is .28 (ZL) and .10
(IT2a) against .77 and .31, so the placebo call (p > .01) holds either way for ZL and IT2a.

## Other checks

- Comma is a word space. Joining at commas gives 19,991 touching pairs against 22,407, which cannot
  give 1,887 pairs.
- Drawing gaps split words (`ol<->o,l,tchey` gives `ol`, `o`, `l`, `tchey`).
- The exchange keeps every slot's page and edge glyphs and leaves J unchanged (checked on one draw
  per transcription). A plain-Python recount of S, iterating pairs sorted and reversed, equals the
  array recount to 1e-9 (set iteration does not move S; T881 sorts at `t881_order.py:429` and sums
  with `math.fsum`).
- fRos: `$L=B` in ZL, 11 P lines (`Pb`), none in IT2a. Both T881 and this recount include it. Dropping
  it moves ZL S from .0568 to .0569 (7 of 22,407 touching pairs). No mismatch comes from fRos.

## Not checked

- Fixture and gate controls (Latin, Naibbe, planted orders), and the side-number tables other than
  Currier A/B. The task named pairs, adjacencies, S, S over its null and the placebo row.
- Exact null mean and p. They are Monte Carlo here and in T881.

## Files

- `plan.md` (written before the recount, with the literal reading and the variants)
- `checks.csv`: every check, per reading, with the file:line of the cause
- `recount_primary.json`, `recount_g3.json`, `recount_g3_pslots.json`, `recount_g3_pslots_d9999.json`, `recount_g2.json`,
  `recount_pslots.json`: recount outputs per reading; `run_*.log`
- `scripts/t891_recount.py`, `t891_checks.py`; `t891_explore.py`, `t891_explore2.py` (post hoc search
  for the two readings, exploratory)

Readings 2 and 3 above were found after the literal recount missed, from the S table, then the code.
They are exploratory in origin; the match is to 15 digits, so chance is excluded.
