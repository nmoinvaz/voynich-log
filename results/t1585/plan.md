# T1585 plan: recount of T816's batch-to-batch spread of T790's bar

Issue #1188. Branch runs/i1188-t1585 from b392d24d. Written before any count.
Solver commit 73d38a1c (no script here calls the solver).

## Exposure

Read before this plan: results/t816/, results/t813/ (report, plan, tables, V0-V4 inputs.csv,
V1 counts and plan.sha256), results/t790/plan.md and scripts/t790_phrase.py. A ledger search also
printed the F884, F900 and F1330 rows and a few lines of results/t1241/README.md (replay file
names and T816 numbers, no code). No t816 script, T816 log or t813 script has been opened. I do
not remember T816's code from an earlier task. T790 imports only the standard library.

## Inputs and layouts

T813 committed no layout files, only digests (results/t813/V*/inputs.csv). `t1585_layout.py`
rebuilds them from dl/ivtff with my own code, from T813's plan:

| Variant | ZL3b | IT2a |
|---|---|---|
| V0 | source | source |
| V1 | second branch of every `[x:y]` group | source |
| V2 | barrier at each dropped word with `?` | same rule |
| V3 | barrier at each dropped non-empty word | same rule |
| V4 | V1, then V2 | V2 |

Comments stay as they are. A barrier splits a P line into its surviving runs, each written as a
P line of the same page. Empty runs are dropped. V1 must change 817 groups.

Checks, all before any sampling draw:

1. SHA-256 of each rebuilt file against inputs.csv. V2-V4 bytes depend on a format T813's plan
   does not give. If one differs, checks 2 and 3 decide, and I compare the builders after my
   table is pushed.
2. Pages, words and slots per cell against counts_*.json, exact.
3. T790's gate at seed 790 on each rebuilt layout: bar, 20 null counts, 20 planted counts and
   detections against gate_*.json, exact.
4. T790's gate, control and score phases run unedited on V0: all 21 JSON outputs cmp equal to
   results/t813/V0, and the six null arrays equal results/t790.

## Parse (T790's `load`, unedited)

1. A header `<f..> <! ...>` gives the page's `$L` and `$Q`.
2. A P locus line `<page.n,xP?>` is read; other loci are skipped.
3. `[a:b:...]` becomes its first branch; `<->` becomes `.`; other `<...>` are removed; `{x}`
   becomes `x`; `,` becomes `.`.
4. Split on `.`; keep tokens matching `[a-z]+`; skip empty lines.
5. Keep pages with `$L` A or B, `$Q` not T, at least 40 words.
6. Cells pooled, A, B. A page's stream is its words with `|` between lines.
7. X is the three-word windows without `|` found on at least one other page of the cell.

## Draws

* Seeds: successive `getrandbits(64)` from `Random(816)`, rejecting repeats, 790 and 816000.
  25 batch seeds, then one for the long run, then one for the bootstrap. They must equal the
  list in results/t816/frozen.json.
* The same seeds in every cell. Each batch is `t790.bases(streams, Random(seed))`, 20 draws.
  The long run is 50 calls of `bases` on one RNG, 1,000 draws. Only the seed changes.
* Equal ordered streams share one draw file. I expect 21 distinct inputs, 14 of them A or B.
* Bar: `t790.pct95`. Batch p5, p50, p95: linear percentiles of the 25 bars.
* Bootstrap: 2,000 resamples of 1,000 draws from the long run; report the linear 5th and 95th
  percentiles of the resampled bars. T816 leaves the RNG calls open. I use one
  `Random(bootstrap seed)` per cell and `choices(draws, k=1000)`.
* wins: batches with X strictly above the bar; share s = wins/25. B cells: stable above for
  s >= .95, stable below for s <= .05, otherwise draw-dependent.
* T790's null sorts its vertices, so no value should depend on set or dict order. `-I` ignores
  PYTHONHASHSEED; the two runs get different random hash seeds.

## Tolerances

Exact: pages, words, slots, X, seeds, design counts (25, 20, 1,000, 2,000), the seed-790
values, input counts, and every yes/no statement.

Draw-based values: |T816 - mine| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit.

| Value | SE_target | SE_own |
|---|---|---|
| share of 25 | sqrt(p(1-p)/25); at 0 or 1 in either run, both from pbar = (hits_t + hits_own + 1)/52 | same |
| long bar, bootstrap ends | (boot95 - boot05)/3.29 from T816's row | SD of my 2,000 resampled bars |
| batch p5, p50, p95 | SD over 2,000 resamples of T816's 25 bars | same from my bars |

With the same seeds I expect exact matches except where the bootstrap calls differ. checks.csv
says whether each value is also exact.

## Deciding rows

Every number in F909 (marked `deciding` in checks.csv):

* ZL V0 B wins 23 of 25; IT2a V0 B wins 19 of 25.
* ZL B long bars 116.05, 116.00, 115.00, 114.00, 117.00 (V0-V4).
* IT2a B long bars 110.00 in V0-V4.
* Each of the ten B layouts has X above its long bar and above its bootstrap upper end.
* ZL V0 X 120, IT2a V0 X 112.
* ZL V0 batch p5 to p95 "about 107 to 121" (judged to the nearest whole window).
* V1 ZL B: X 122, original bar 129.35, long bar 116.00, wins 25 of 25.
* K = 25 batches of 20, 1,000 long draws, 2,000 resamples.
* 21 V0 outputs and six null arrays reproduce at seed 790.

Beside (reported, not deciding): every other value in T816's cells.csv and batches.csv.

## Verdict

supported if every deciding value matches and T816's call follows from my values: supported if a
V0 B reading is draw-dependent or has X at or below its long bar; refuted if both are stable
above and exceed their long bars; otherwise undecided. refuted if a deciding value fails, with
the case. undecided if a check cannot run. No gate is specific to T816; T790's gates are
checked at seed 790 above.

## Order

1. Commit and push this plan.
2. Timing pilot: one batch of 20 on ZL V0 pooled, seed 816000, no observed statistic. If the
   full run would take over 3 hours at 2 processes, report first.
3. Layout checks, then two full sampling runs (2 processes, nice -n 10), then cmp.
4. Commit and push my counts. Only then read T816's and T813's scripts.
