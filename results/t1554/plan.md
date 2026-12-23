# T1554 plan: recount of T289 (written before any count)

## Inputs

- Issue 1157, results/t289.md, t288.md, t287.md, t286.md, findings F288 to F291, task rows T286 to T289.
- Shared code, imported unchanged: research/2026-12-19-fabrication (fabriquer.py, fabriquer2.py, batterie.py,
  REGLAGES.json, INTERVALLES2.json), scripts/mx.py, scripts/t275_scalefree.py, scripts/t280_s79_pages.py and what
  they import.
- A first attempt also asked for results/t289.log; the request was refused before anything ran. No log, t289, t288,
  t287 or t286 script, or script header, was opened.

## Parse and build

1. Voynich B: `batterie.voynich("ZL", "B")`, the S79 loader. Layout, master list and word set from
   `fabriquer2.section("B", reserve)`.
2. Settings: the "Best settings" printed at the end of the T287 report (misses 5, 5, 5), L = 60, v = 0.8.
3. Scribe: `fabriquer.fabriquer` (S79 v1) rebuilt with these changes.
   - The page copy takes the word k places back, k geometric on 1, 2, ... with mean 60, cut to the words on the page.
     The copy-on chain continues from there.
   - With no source, take a word of the previous page (uniform over its written words) with probability 0.8,
     otherwise a master-list word by weight. The first page always uses the master list.
   - Joining: after a word at a position before the last of its line, with probability J it is held and the next
     word is appended to it. The joined token counts once and can be copied later. No draw is made when J = 0.
4. Measures: `batterie.mesurer` with N_MEL = 8 as in the S79 search, plus mots_existants and formes_existantes as in
   `fabriquer2.mesurer`; misses from `fabriquer2.note` against INTERVALLES2 B.
5. Drift: `t280_s79_pages.row`. Drift misses against the Voynich B row: page style within 25%, rise within 0.10,
   D at 24, 384 and 6,144 within 0.10 (one miss, "curve").
6. Score on seed 1: S79 misses + drift misses, ties by the summed S79 distance. J in {0, .02, .04, .08}.
   Test the best J on seeds 21, 22, 23.
7. Hapax split: share of word types used once that split, at some EVA-character position, into two words each used at
   least 5 times in the same text.
8. Call: supported if mean S79 misses <= 2 and each drift bar holds in >= 2/3 seeds; partial if drift holds and mean
   misses < 5.0; else not supported.
9. Extra runs, for spread only: seeds 21 to 23 at J = .02, .04, .08.

Run as `env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s`, K = 0 to 4 (the word-order measure walks a set), with
K = 0 run twice and compared.

## Tolerances

SD is the sample standard deviation over seeds 21 to 23. h is half the last printed digit.

- Data values (Voynich B row, Voynich hapax share 41.4%): exact at the printed precision.
- Chosen J and the call: exact.
- Drawn value of one seed: |T289 - own| <= 4 sqrt(SD_t^2 + SD_o^2) + h. At J = 0, SD_t comes from T289's three
  printed test seeds and SD_o from mine. At J > 0 T289 printed one seed, so SD_t = SD_o = my SD at that J.
- Mean over the test seeds: the same with SD / sqrt(3) on each side.
- Share of seeds holding a drift bar (n = 3): SE = sqrt(p (1-p) / n) per run; where p is 0 or 1 in either run, both
  SEs come from pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2). Tolerance 4 sqrt(SE_t^2 + SE_o^2) + h.

## Deciding rows

- S79 misses on seed 1 at each J, and on each test seed, and their mean.
- Hapax split share on seed 1 at each J, on each test seed, and on Voynich B.
- The Voynich B drift row (control of the input and measures).
- Best J and the call.

Other values (generated drift table, miss names, drift misses, bar counts) are compared and reported, not deciding.
The call uses my own drift bars.

## Decision

supported if every deciding value matches and the call follows; refuted if one fails, with the case; undecided if a
check cannot run. Where T289 leaves a step unstated, the blind pass uses the reading above; after it is committed the
reviewed code is read, differences go to unstated.csv, and the values are judged under its convention.
