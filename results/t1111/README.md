# T1111 · Replay of T808

**supported.** All 11 generated files of T808 are byte-identical on replay, and all 67 numbers
compared from its README and F896 match. No disagreement was found.

[Issue 714](https://github.com/nmoinvaz/voynich-log/issues/714) · [Plan](plan.md) ·
[Comparison](compare.csv) · [Hashes](replay/texts.sha256)

## Scope

Full replay of all 240 orders and all modes, on the coordinator Mac with one process at nice 10 and
Python 3.14.7. The T808 scripts were last changed at ec6282a6. The archive is at 816e49d8, the revision
T808 names. `inventory.csv` reads the current ledgers and still matches.

The only change is the output folder, one line in each copy:

- `scripts/t1111_t808_order.py` from `scripts/t808_order.py`
- `scripts/t1111_t808_graph.py` from `scripts/t808_graph.py`

## Commands

`py` is `nice -n 10 uv run -q --no-project python -I -B`, with the BLAS and OpenMP thread variables
set to 1.

| Command | Exit | Seconds |
|---|---:|---:|
| `py scripts/t1111_t808_order.py gate` | 0 | 9 |
| `py scripts/t1111_t808_order.py all` | 0 | 145 |
| `py scripts/t1111_t808_order.py verify` | 0 | 117 |
| `py scripts/t1111_t808_graph.py` | 0 | 1 |
| `py scripts/t1111_t808_graph.py --verify` | 0 | 1 |
| `py scripts/t1111_t808_order.py gate --mutate=orientation` | 1 (expected) | 0 |
| `py scripts/t1111_t808_order.py gate --mutate=contact` | 1 (expected) | 0 |
| `py scripts/t1111_t808_order.py gate --mutate=threshold` | 1 (expected) | 0 |
| `py scripts/t1111_t808_order.py gate --mutate=coverage` | 1 (expected) | 0 |
| `py scripts/t1111_t808_order.py gate --mutate=baseline` | 1 (expected) | 2 |
| `py scripts/t1111_compare.py` | 0 | |

## Files

Each file below was compared with `cmp` against `results/t808`. `exposure.csv` is 2.7 MB, so only
its hash is committed. `shasum -a 256 -c ../t1111/replay/texts.sha256`, run in `results/t808`,
passes for all 11.

| File | Identical |
|---|---|
| digests.csv | yes |
| examples.csv | yes |
| exposure.csv | yes |
| flags.csv | yes |
| gate.csv | yes |
| inputs.csv | yes |
| inventory.csv | yes |
| orders.csv | yes |
| ranges.csv | yes |
| sources.csv | yes |
| page-order.svg | yes |

## Compared numbers

| Source | Item | Logged | Replayed | Match |
|---|---|---|---|---|
| README, F896 | F296 next page Table14 | 10/225 | 10/225 | yes |
| README, F896 | F296 next page Table15 | 10/225 | 10/225 | yes |
| README, F896 | F296 quire joins Table14 | 2/17 | 2/17 | yes |
| README, F896 | F296 quire joins Table15 | 2/17 | 2/17 | yes |
| README, F896 | F743 facing ZL3b Table14 | 8/81 | 8/81 | yes |
| README, F896 | F743 facing ZL3b Table15 | 8/81 | 8/81 | yes |
| README | F743 facing IT2a Table14 | 8/81 | 8/81 | yes |
| README | F743 facing IT2a Table15 | 8/81 | 8/81 | yes |
| README | F743 facing GC2a Table14 | 8/81 | 8/81 | yes |
| README | F743 facing GC2a Table15 | 8/81 | 8/81 | yes |
| README, F896 | F743 same leaf ZL3b Table14 | 0/86 | 0/86 | yes |
| README, F896 | F743 same leaf ZL3b Table15 | 0/86 | 0/86 | yes |
| README, F896 | F743 same leaf IT2a Table14 | 0/86 | 0/86 | yes |
| README, F896 | F743 same leaf IT2a Table15 | 0/86 | 0/86 | yes |
| README, F896 | F743 same leaf GC2a Table14 | 0/86 | 0/86 | yes |
| README, F896 | F743 same leaf GC2a Table15 | 0/86 | 0/86 | yes |
| README, F896 | F198 Table14 | 9/68 | 9/68 | yes |
| README, F896 | F198 Table15 | 9/68 | 9/68 | yes |
| README, F896 | F199 Table14 | 8/23 | 8/23 | yes |
| README, F896 | F199 Table15 | 8/23 | 8/23 | yes |
| README, F896 | F270 Table14 | 10/81 | 10/81 | yes |
| README, F896 | F270 Table15 | 10/81 | 10/81 | yes |
| README | F294 F303 F305 F706 Table14 | 4/30 | 4/30 | yes |
| README | F294 F303 F305 F706 Table15 | 4/30 | 4/30 | yes |
| README, F896 | F690 ZL3b Table14 | 9/15 | 9/15 | yes |
| README, F896 | F690 ZL3b Table15 | 8/15 | 8/15 | yes |
| README, F896 | F690 IT2a Table14 | 9/15 | 9/15 | yes |
| README, F896 | F690 IT2a Table15 | 8/15 | 8/15 | yes |
| README | F877 ZL Table14 | 0/251 | 0/251 | yes |
| README | F877 ZL Table15 | 0/251 | 0/251 | yes |
| README | F877 IT Table14 | 0/282 | 0/282 | yes |
| README | F877 IT Table15 | 0/282 | 0/282 | yes |
| README, F896 | F879 Table14 | 4/26 | 4/26 | yes |
| README, F896 | F879 Table15 | 4/26 | 4/26 | yes |
| README | F893 ZL Table14 | 0/9425 | 0/9425 | yes |
| README | F893 ZL Table15 | 0/9425 | 0/9425 | yes |
| README | F893 IT Table14 | 0/9373 | 0/9373 | yes |
| README | F893 IT Table15 | 0/9373 | 0/9373 | yes |
| F896 | F877 most units changed in any of 240 orders | 0 | 0 | yes |
| F896 | F893 most units changed in any of 240 orders | 0 | 0 | yes |
| README, F896 | 19 findings over 5% under Table14 | 198 199 204 270 271 276 284 292 294 295 296 303 305 358 400 690 706 743 879 | 198 199 204 270 271 276 284 292 294 295 296 303 305 358 400 690 706 743 879 | yes |
| README, F896 | 19 findings over 5% under Table15 | 198 199 204 270 271 276 284 292 294 295 296 303 305 358 400 690 706 743 879 | 198 199 204 270 271 276 284 292 294 295 296 303 305 358 400 690 706 743 879 | yes |
| README, F896 | nesting-only additions | F301 F302 | F301 F302 | yes |
| README | F296 quire joins lost S062 | f73v f75r f84v f85r1 | f73v f75r f84v f85r1 | yes |
| README, F896 | sheets dropped S062 | M 1 M 2 M 3 M 4 | M 1 M 2 M 3 M 4 | yes |
| README | old facing pairs leaving S062 | 8 | 8 | yes |
| README | facing pairs entering S062 | 8 | 8 | yes |
| README | entrants under the literal filter S062 | 4 | 4 | yes |
| README | F296 quire joins lost S036 | f73v f75r f84v f85r1 | f73v f75r f84v f85r1 | yes |
| README, F896 | sheets dropped S036 | M 1 M 2 M 3 M 4 | M 1 M 2 M 3 M 4 | yes |
| README | old facing pairs leaving S036 | 8 | 8 | yes |
| README | facing pairs entering S036 | 8 | 8 | yes |
| README | entrants under the literal filter S036 | 4 | 4 | yes |
| README | nest leaves without depth, sequential | 12/45 | 12/45 | yes |
| README | nest leaves most changed, nesting | 12/45 | 12/45 | yes |
| README | nest faces without depth, sequential | 48/174 | 48/174 | yes |
| README | nest faces most changed, nesting | 48/174 | 48/174 | yes |
| README | F879 bin, most changed, nesting | 4/26 | 4/26 | yes |
| README | most eligible sheets lost under nesting | 1 | 1 | yes |
| README | S90 partner-leaf pairs | 26 | 26 | yes |
| README | S90 consecutive herbal pairs | 44 | 44 | yes |
| README | S90 shared pairs | 6 | 6 | yes |
| README | S90 distinct pairs | 64 | 64 | yes |
| README | contacts matched | 100 | 100 | yes |
| README | orders where f78v faces f81r, S | 120 | 120 | yes |
| README | orders where f78v faces f81r, N | 24 | 24 | yes |
| F896 | orders expanded | 240 | 240 | yes |

## Limits

- The replay shows that the committed code and data give the logged counts. It is not an
  independent implementation.
- F896's procedural statement, design approval before the counts, is not something a replay tests.
