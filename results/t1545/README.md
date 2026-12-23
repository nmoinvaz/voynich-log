# T1545: recount of T288 (issue #1148)

**Verdict: supported.** Under the reviewed code's conventions the recount reproduces T288. All 31
deciding rows and all 869 checks pass. Every number matches at the printed precision, including the
40 search trials and the chosen setting. The call "not supported" (ledger: refuted) follows.

| Test seed | Page style | Rise | S79 misses | Drift bars missed |
|---|---:|---:|---:|---|
| 21 | 4.57 | +0.13 | 8 | rise, curve |
| 22 | 4.70 | +0.26 | 8 | none |
| 23 | 6.22 | +0.32 | 8 | none |

Page style holds in 3 of 3 seeds, rise in 2 and curve in 2. Vocabulary, line-start and line-end
measures are among those missed. T287's 5 misses is quoted from its report, not rebuilt.

## Blind first pass

Committed and pushed (e1d8ae2d) before any T286, T287 or T288 script was opened. Hash seed 0 only.

| Test seed | Page style | Rise | S79 misses |
|---|---:|---:|---:|
| 21 | 5.77 | +0.27 | 8 |
| 22 | 6.65 | +0.57 | 8 |
| 23 | 6.27 | +0.29 | 9 |

These style, rise and miss values are within the draw tolerance of T288's. The blind pass does not
reproduce the curve bar: it holds in 1 of 3 seeds, not 2. Its chosen setting differs too, since it
searched as S79 does (another seed, varying the base each time). The call is the same.

## Limits of the tolerances

The draw tolerances are wide. Page style allows about 5 units, and a seed count out of 3 cannot fail.
The exact rows (bar holds or not, chosen setting, call) carry the test. No tolerance was changed.

## Unstated steps

See unstated.csv. The ones that move the result are the search seed, the hill climb from the best
trial and the tie-break. They choose the setting. The blind search also fits T288's row, and its
setting held the curve bar in only 1 of 3 seeds. So "curve 2/3" depends on the search used.

## Hash seeds

Hash seeds 0 to 4 give the same best trial, styles, rises, miss counts and bar counts. Only the word
order measure moves (third decimal), with no miss changing (hashseeds.csv). Two runs at hash seed 0
are byte-identical, JSON and log.

## Text slips

- findings.csv:291 (F290): "costs line marking" is new only for line starts. T287 already missed
  line-end marking (results/t287.md:91).
- tasks.csv:288 and 289 (T287, T288): "S79 search" from REGLAGES.json. The code varies the best
  trial so far, not REGLAGES.json, with seed 20261222 (S79 uses 20261220), and breaks ties with
  drift distance added (scripts/t288_grammar.py:18, 41, 43).

## What ran

From the worktree root, Python 3.14 standard library, one process. All exit 0.

    env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1545_scribe.py \
        ~/Source/voynich-research results/t1545/blind_h0.json > results/t1545/blind_h0.log
    for k in 0 1 2 3 4 0b; do env PYTHONHASHSEED=${k%b} nice -n 10 python3.14 -B -s \
        scripts/t1545_reviewed.py ~/Source/voynich-research results/t1545/run_h$k.json \
        > results/t1545/run_h$k.log; done
    cmp results/t1545/run_h0.json results/t1545/run_h0b.json
    cmp results/t1545/run_h0.log results/t1545/run_h0b.log
    python3.14 -B -s scripts/t1545_check.py .

One run takes 7 to 10 minutes on a loaded machine.
