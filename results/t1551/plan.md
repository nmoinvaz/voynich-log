# T1551 plan (issue #1154): independent recount of T287

Frozen before any count. Runner: surface-laptop-4, Python 3.10.0 standard library, one process at below-normal priority.
Code under `scripts/t1551_*.py`, outputs under `results/t1551/`.
Ledger at 8c40410b; research checkout at 816e49d8; solver not used (no solver step in this task).

## What was read before this plan

Read: the issue body; `results/t287.md`, `results/t286.md`, `results/t280.md`; the T287, T286 and T280 rows of `tasks.csv`; F288 and F289 of `findings.csv`.
Shared code read (and imported unchanged where noted): `research/2026-12-19-fabrication/{fabriquer,fabriquer2,fabriquer3,batterie}.py`, `REGLAGES.json`, `REGLAGES3.json`, `INTERVALLES2.json`; `scripts/{mx,vx,t275_scalefree,t280_s79_pages}.py` and `over_all` in `scripts/t255_e_habit.py`.
`fabriquer3` is read but NOT imported: it overwrites `fabriquer.retoucher` on import, and the T286 row says S79 v1 edits.
Not read, not opened: `t287*.py`, `t286_near_pen.py`, `results/t287.log`, `results/t286.log`, anything of T1543, T1544, T1545, T288 or T283.
The issue search found no closed issue on this subject.

## Scribe to rebuild (from T286 row and T287 row)

`scripts/t1551_recount.py` holds my own copy of the `fabriquer.fabriquer` loop (S79 v1: `haut`, `gauche`, `page`, `tel_quel`, `deux_retouches`, `marque_debut`, `marque_fin`, `accord`, `suite`, `coupure`, `reserve`) with edits from the unchanged `fabriquer.retoucher`.
Near-the-pen change, from the T286 row: a copy from the page (probability `page`, same slot in the source ladder as S79) takes the word L = 60 words back on average (geometric); when no copy source is chosen, the word comes from the previous page with probability v = 0.8, else from the master list.
Layout, master list and the Voynich B text come from `fabriquer2.section("B", reserve)` (S79 loader, ZL, language B).
Score: `batterie.mesurer` plus `mots_existants` and `formes_existantes` as in `fabriquer2.mesurer`, against `INTERVALLES2.json` B (13 measures).

## Conventions I take where the report leaves a step open (blind pass)

These are chosen before I see the reviewed code and are listed in the README's unstated-steps table.
After the blind counts are pushed I read `t287*.py` and `t286_near_pen.py`, list every convention that differs, and rerun with them as a fitted reading.

| # | Step | Blind choice |
|---|---|---|
| 1 | Geometric recency | distance d = 1 + floor(ln(1-u) / ln(1-1/L)), source index len(ecrits) - d |
| 2 | d reaches past the page start | redraw until the source is on the page |
| 3 | Previous-page fallback | uniform word over all words of the previous written page, split halves included; first page uses the master list |
| 4 | Run-copy pointer `fil` | set by page copies only, as in S79 |
| 5 | Search random stream | `random.Random(20261220)` with `fabriquer2.varier(base, r)` per trial, trial 0 = base, base = `REGLAGES.json`, 40 trials; check below |
| 6 | Generation seed | 1 for every search trial (T287 row), 21, 22, 23 for the test |
| 7 | Null shuffles `B.N_MEL` | 8 in the search, 30 in the test (S79 `chercher` sets 8, `evaluer` does not) |
| 8 | Ranking | fewest of S79 misses plus drift misses, ties by `fabriquer2.note` summed distance, earlier trial first |
| 9 | Drift misses | 'page style': \|style - 5.71\| > 25% of 5.71; 'rise': \|rise - 0.25\| > 0.10; 'curve': any of D(24), D(384), D(6144) off the Voynich value by more than 0.10; references computed by my run of the shared row code on Voynich B (unrounded) |
| 10 | Row measures | `t280_s79_pages.row` code path: pages of >= 30 words for `over_all`, `dcurve` on the concatenated stream, seeds as in the shared code |
| 11 | Hash order | `batterie.sens` iterates a set of tuples, so judged runs use `PYTHONHASHSEED=0`; the test is repeated at 1 to 4 |

## Checks, in order

1. Reference rows. The Voynich B row and the page-order-shuffled row (shuffle seed 3, as T280) must equal the published digits exactly (5.71, 96%, 7.0 / 5.8 / 5.7 / 3.9, D 1.10 ... 1.69, +0.25; shuffled rise +0.05). Control: Voynich rise >= 0.15 and shuffled |rise| < 0.07, else no verdict.
2. Search stream. With the stream of convention 5, the settings of one of the 40 trials must equal the published best settings digit for digit (`haut` 0.013301853025000561 ... `reserve` 147). If none does, the stream is tried with 20261222 (S79 v3 `chercher`) and then with 1; the first that matches is used; if none matches, row R1 below cannot be decided from settings and the stream of convention 5 stays.
3. Time: one seed's time (one trial fabrication and scoring) is measured and reported before the search. If the whole would pass 2 hours, report it to the coordinator before going on.
4. Search: 40 trials, seed 1, B, N_MEL 8. Report all trial rows beside the published trial table.
5. Test: my chosen setting on seeds 21, 22, 23, N_MEL 30. The published best setting is tested the same way as a second column.
6. Sensitivity (reported, not deciding): test at N_MEL 8; test at hash seeds 0 to 4; the same setting with uniform recency (S79 `randrange`) as an informational comparison.

## Tolerances (frozen)

Each value is compared as a mean over the test seeds 21 to 23 (n = 3) unless a row says otherwise.
SE of the difference = sqrt((s_a^2 + s_b^2) / 3), with s_a the sample sd over the three published per-seed values and s_b the same over my three.
A value matches if |mine - published| <= 4 SE + h, with h half the last printed digit of the published value: 0.005 for page style, rise and D (2 decimals), 0.5 points for share > 2 (whole percent), 0.05 for the medians (1 decimal) and for the mean S79 misses (printed `5.0`).
A zero spread is not floored: S79 misses 5, 5, 5 and my 5, 5, 5 give tolerance 0.05.
Single-seed search values at the chosen setting use the four seeds each run used there (1, 21, 22, 23): SE of the difference = sqrt(s_a^2 + s_b^2) from the four values each, tolerance 4 SE + h.

## Deciding rows

| Row | Rule | Pass when |
|---|---|---|
| R0 | control: Voynich and shuffled reference rows | published digits exactly, control passes |
| R1 | chosen setting | my search's best trial has the settings of the published best (trial 36), exactly |
| R2 | best trial's score | S79 misses 4 and drift misses 0 at seed 1, within the single-seed tolerance above |
| R3 | test, page style, rise, D(24), D(384), D(6144) | each mean within tolerance |
| R4 | test, mean S79 misses | 5.0 within tolerance |
| R5 | test, drift bars | page style >= 2/3 seeds, rise >= 2/3 seeds, curve >= 2/3 seeds (published 3/3, 3/3, 2/3); each bar's outcome agrees |
| R6 | the call | rule applied to my numbers: supported if mean S79 misses <= 2 and each bar holds in >= 2/3; partial if bars hold and mean misses < 9.3; else not. Published call: partial |

Reported beside, not deciding: share > 2, medians of glyph, start, end and word features, the D points at 48, 96, 192, 768, 1536, 3072, the miss names, all other trial rows, N_MEL 8 and hash-seed sensitivity, the published-setting column.
Verdict: supported if R0 to R6 pass; refuted if one fails, with the concrete case; undecided if a check cannot run.
If R1 fails but the published setting passes R3 to R6 in the second column, I report that split and the coordinator rules.

## Files

`scripts/t1551_recount.py` (build and run), `scripts/t1551_compare.py` (parses `results/t287.md`, writes `checks.csv`), `results/t1551/{plan.md,checks.csv,unstated.csv,README.md}` and raw run outputs.
Two runs of the judged chain must be byte-identical.
