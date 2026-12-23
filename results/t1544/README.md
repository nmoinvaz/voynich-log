# T1544: independent recount of T283 (issue #1147)

**Verdict: supported.** All 22 deciding rows match, the control passes, and the call at v = 1 is refuted
as logged. All 204 per-seed cells also equal results/t283.md at its printed precision.

| Mean over seeds 11-13 | v 0 | v .5 | v .9 | v 1 | Voynich | shuffled |
|---|---:|---:|---:|---:|---:|---:|
| page style, logged | 1.8 | 1.8 | 1.9 | 2.0 | 5.71 | |
| page style, recount | 1.82 | 1.78 | 1.87 | 2.04 | 5.71 | |
| share > 2 (%), logged | 37 | 40 | 45 | 52 | 96 | |
| share > 2 (%), recount | 37.0 | 40.0 | 45.5 | 52.1 | 96.4 | |
| rise, logged | 0 | +.02 | +.04 | +.05 | +.25 | +.05 |
| rise, recount | +.002 | +.017 | +.045 | +.046 | +.254 | +.054 |
| S79 misses of 13, logged | 1.3 | 3.3 | 4.3 | 4.0 | | |
| S79 misses of 13, recount | 1.33 | 3.33 | 4.33 | 4.00 | | |

At v = 1: page variation 0/3 seeds, slow drift 0/3, mean misses 4.0. Tolerances and each row are in
checks.csv; no row fails.

## How independent

- plan.md was pushed first (77505107), and the counts (ac8cc221) before t283_in_view.py was opened.
- Only the scribe's change and the sweep were rebuilt. S79's simulator, its 13 measures and t280's row()
  are shared code, so this does not check the measures themselves.
- The blind convention turned out to be the reviewed one: the 12 texts are identical word for word
  (reviewed_texts.json). The exact cells follow from that, not from two different routes agreeing.
- The side variants (types, firstdraw) give different texts and the same verdict on all 22 rows.
- Positive control: with no draw at v = 0 the harness equals fabriquer.fabriquer word for word and
  prints T280's three rows.
- Negative control: a shifted copy of the recount fails all 22 rows.
- Two main runs under hash seed 0 are byte-identical (rows.json sha256 f0722b35...).
- Exposure: t283_in_view.py's import chain holds t045_separators.py, t054_selfcite.py and
  t063_two_processes.py, whose code I had read in earlier tasks. It holds none of the T413e, T864, T681
  or t184_192/t193_200 code.

## Unstated steps

| Id | Step | Taken (as reviewed) | Effect of the other choice |
|---|---|---|---|
| U1 | previous-page draw | uniform over every word written, repeats kept | distinct words: all rows match |
| U2 | random() at v = 0 | drawn | not drawn: v = 0 is S79, rows stay inside tolerance |
| U3 | random() on page 1 | not drawn | drawn: all rows match |
| U4 | previous page | previous page of the B layout | not varied |
| U5 | pages in style and share | 30 words or more | not varied |
| U6 | control shuffle | random.Random(3) | not varied |
| U7 | 13 measures | 30 shuffles, seed 1, ends included | not varied |
| U8 | hash seed (none set in the reviewed script) | 0; 0 to 4 reported | misses unchanged |
| U9 | most-missed column | top five | one miss at v = 1 is cut from the report |

## Disagreements with the repo's text

- F285 (findings.csv:286) says the ending chain is "learned from the whole Voynich". The code learns it
  from the 420 most common B word types, each counted once (fabriquer3.apprendre on
  fabriquer2.section's pool). The numbers do not change. The stated likely cause is worded wrongly, and
  no run here tested it.
- The T283 row of tasks.csv says "v 0 (= S79)". At v = 0 the reviewed scribe still draws random(), so
  its texts are not S79's at the same seed: style 1.81/1.85/1.80 against T280's 1.76/1.94/1.68. The
  procedure is the same in distribution.

## Run notes

- One import fix after plan.md (c646f6a2): the ledger loaders read four paths from sys.argv.
- The first run chain failed on the main rows for that reason. `taskkill /T` did not stop its MSYS
  children, so it ran beside the second chain for part of the run: two processes, not one. The second
  chain started every step later and rewrote every committed output.
- Python 3.10.0, standard library, below-normal priority. Research checkout 816e49d8. About 1 h 10 min.

## Rerun

From the ledger root, with RESEARCH and DL the research checkout and the data folder:

```sh
export PYTHONHASHSEED=0
py -3.10 -B -s scripts/t1544_recount.py RESEARCH DL results/t1544/rows.json
for h in 1 2 3 4; do PYTHONHASHSEED=$h py -3.10 -B -s scripts/t1544_recount.py RESEARCH DL results/t1544/measures_h$h.json --part measures; done
py -3.10 -B -s scripts/t1544_recount.py RESEARCH DL results/t1544/side.json --variants nodraw0,types,firstdraw
py -3.10 -B scripts/t1544_compare.py . results/t1544 results/t1544
py -3.10 -B scripts/t1544_reviewed.py RESEARCH DL results/t1544 results/t1544/reviewed_texts.json
```
