# T1544 plan: recount of T283 (issue #1147)

Written and pushed before any count.

## Inputs
- Ledger worktree from origin/main bc3db064; research checkout 816e49d8 (S79 folder last changed in fe64ec66).
- Solver at 73d38a1c (not used).
- Python 3.10, standard library, one process, below-normal priority.

## Read before this plan
- results/t283.md, t282.md, t280.md; T280, T282, T283 rows of tasks.csv; F280-F284 and F285 of findings.csv.
- S79: fabriquer.py, fabriquer2.py, fabriquer3.py, batterie.py, commun.py, REGLAGES.json, REGLAGES3.json, INTERVALLES2.json.
- scripts/mx.py, t275_scalefree.py, t280_s79_pages.py. For the helpers they import: vx.py (whole),
  t255_e_habit.over_all and t253_pages.features/disp/permute.
- Not opened: t283_in_view.py and every t282 script.

## Build
- Import the S79 modules and t280_s79_pages.row unchanged.
- The scribe is fabriquer.fabriquer with fabriquer3's edit, and one line replaced in memory: the fallback.
- Fallback (primary, "tokens"): if a previous page exists and random() < v, a uniform choice over the previous
  page's word tokens; else the weighted pool. The random() draw is made at v = 0 too.
- Seeds 11, 12, 13; v in {0, .5, .9, 1}; layout and pool from fabriquer2.section("B", 420).
- Page style, share > 2, D curve, rise: t280's row().
- S79 13 measures: batterie.mesurer (30 shuffles) plus mots_existants and formes_existantes as in
  fabriquer3.mesurer; a miss is a value outside INTERVALLES2["B"].
- Voynich: batterie.voynich("ZL", "B"); shuffled: random.Random(3) page shuffle, as t280.
- Set order touches batterie (sens_ordre_des_mots_ecart, the two JS sums), so the 13 measures run under
  PYTHONHASHSEED 0 to 4. Hash seed 0 is judged; all five are reported.

## Side variants (reported, never deciding)
- nodraw0: no random() draw at v = 0. It must equal fabriquer.fabriquer word for word, and its rows should
  reproduce t280.md. This is the harness's positive control.
- types: uniform choice over the previous page's distinct words.
- firstdraw: the random() draw is made on the first page too.

## Deciding rows and tolerances
Tolerance = 4 * sqrt(s_mine^2 / 3 + s_logged^2 / 3) + half the last printed digit. s is the sample SD over
the three seeds. s_logged comes from the per-seed rows of results/t283.md.
- R1-R4: mean page style per v: 1.8, 1.8, 1.9, 2.0 (half digit .05).
- R5-R8: mean share > 2 per v: 37, 40, 45, 52% (.5 point).
- R9-R12: mean rise per v: 0, +.02, +.04, +.05 (.005).
- R13-R16: mean S79 misses per v: 1.3, 3.3, 4.3, 4.0 (.05).
- R17-R20: Voynich style 5.71, share 96%, rise +.25, shuffled rise +.05. No seeds, so half digit only.
- R21: control outcome: Voynich rise >= .15 and |shuffled rise| < .07 gives PASS.
- R22: call at v = 1: page variation (style within 25% of the Voynich and share >= 85%) in >= 2/3 seeds,
  drift (rise >= half the Voynich's) in >= 2/3 seeds, mean misses <= 2. Logged: 0/3, 0/3, 4.0, refuted.

Per-seed cells, the D curve, group medians and the most-missed measures are reported, not deciding.

## Verdict
supported if R1-R22 all match; refuted if one fails, with the case; undecided if a check cannot run.
If the reviewed code takes a different convention for an unstated step, it is adopted, listed in the
unstated-steps table and judged; the primary blind numbers are kept beside it.

## Time
One seed is timed first. If the whole would pass 2 h it is reported before going on.
