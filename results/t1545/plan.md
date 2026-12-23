# T1545 plan: recount of T288 (issue #1148)

Written before any count.

## Sources used before the counts

results/t288.md, t287.md, t286.md, the T286 to T288 rows of tasks.csv, F290 of findings.csv,
and the shared code: fabriquer.py, fabriquer2.py, batterie.py, REGLAGES.json, INTERVALLES2.json,
scripts/mx.py, vx.py, t275_scalefree.py, t280_s79_pages.py and the parts of t253/t255 they use.

## Build (scripts/t1545_scribe.py)

1. Layout, master list and known words: fabriquer2.section("B", reserve), archive ZL loader.
2. Scribe: the S79 v1 loop of fabriquer.fabriquer (line above, left neighbor, run copy, page copy,
   edits, agreement, line-start mark, line-end mark, split).
3. Near the pen: a page copy takes the word d back, d geometric on 1, 2, ... with mean 60,
   clipped to the page's first word. A word with no source comes from the previous generated page
   (uniform over its words) with probability 0.8, else from the master list by weight.
4. Rule check: fabriquer.retoucher with the added condition fabriquer2.permis(new, H), H =
   fabriquer2.habitudes(master list). Eight tries, else the word is unchanged.
5. Measures: batterie.mesurer plus mots_existants and formes_existantes (13 bands of
   INTERVALLES2 B). Page style, share > 2, medians, D(24..6144) and rise: t280_s79_pages.row.
6. Search: random.Random(20261220); trial 0 is REGLAGES.json, trials 1 to 39 are
   fabriquer2.varier of it; generation seed 1, N_MEL 8. Score = S79 misses + drift misses
   (page style within 25%, rise within 0.10, D at 24/384/6144 within 0.10 counted as one
   "curve" miss). Ties by fabriquer2.note's summed distance.
7. Test: the best setting on seeds 21, 22, 23, N_MEL 30 (the module default).
8. Hash seeds 0 to 4 (env PYTHONHASHSEED=K python3.14 -B -s), one process, nice -n 10.
   Hash seed 0 is run twice and compared with cmp.

A blind first pass uses the choices above and is committed before t288_grammar.py is opened.
Each choice the report or row leaves open is then set to the reviewed code's convention,
listed in unstated.csv, and the numbers are judged under it. Blind values are reported too.

## Tolerances

- Exact values (Voynich B row, settings, verdict word, 13 as the measure count): equal at the
  printed precision.
- Draw-based values: |T288 - recount| <= 4 sqrt(SE_a^2 + SE_b^2) + half the last printed digit.
  For a per-seed value SE is the sample SD over that run's three test seeds; for a mean over the
  seeds it is SD/sqrt(3). Trial-table rows (one draw at seed 1) use the same per-draw SE.
- Shares and seed counts at 0 or all: SE from the pooled value, sqrt(pbar(1-pbar)/n),
  pbar = (hits_a + hits_b + 1)/(n_a + n_b + 2).
- Search's chosen setting: exact, under the reviewed code's convention (no grid to step on).
- The recount's value for judging is the hash seed 0 run; hash seeds 0 to 4 are reported as a range.

## Deciding rows

- Test seeds 21 to 23: page style, rise and S79 misses (9 values).
- Seeds (of 3) holding page style, rise and curve, and whether each bar holds in >= 2.
- Vocabulary (mots_existants, formes_existantes) and line-start and line-end marking are among
  the measures missed on the test seeds.
- The search's chosen setting.
- The call: not supported (mean S79 misses > 2, and drift holds with mean misses >= 5.0).

Every other number in F290 and t288.md is compared and reported, not deciding. T287's 5 misses is
quoted from its report; T287 is not rebuilt. T288 has no control of its own.

## Verdict

supported if every deciding value matches and the call follows; refuted if one fails, with the
failing case; undecided if a check cannot run.
