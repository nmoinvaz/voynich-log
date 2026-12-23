# T1192 · Replay of T813

[Issue 795](https://github.com/nmoinvaz/voynich-log/issues/795) · [Plan](plan.md) · [Graph](margins.svg) ·
[Every value](compare.csv.gz) · [Replay outputs](replay/) · [Text digests](replay/texts.sha256)

**Supported.** 124 of 124 replayed files are byte-identical to `results/t813/`, and 5,258 of 5,258 values match. 22 of 22 quoted claims in F900 and T813's README hold on the replay.
The whole scope ran; no subset. T813's scripts and T790's script ran unchanged from a copied tree.
Steps took 99 s in one process. The solver is not called. No drift values.

The 10 variant transcriptions were temporary. Their sha256, taken from the replayed `inputs.csv` files, are in `replay/texts.sha256`; each `inputs.csv` is byte-identical to T813's committed copy.

![B margins logged and replayed](margins.svg)

## Commands

```sh
scripts/t1192_run.sh WORK ~/Source/voynich-log/dl
uv run -q --no-project python -I -B scripts/t1192_compare.py ~/Source/voynich-log/dl
python3.14 -I -B scripts/t1192_graph.py
```

Inside WORK ([run.log](run.log), [stdout.log](stdout.log)). The last step is meant to fail.

```
python3.14 -I -B scripts/t813_variants.py DATA gate V0: exit 0 (expected 0), 10 s
python3.14 -I -B scripts/t813_variants.py DATA score V0: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA gate V1: exit 0 (expected 0), 10 s
python3.14 -I -B scripts/t813_variants.py DATA score V1: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA gate V2: exit 0 (expected 0), 10 s
python3.14 -I -B scripts/t813_variants.py DATA score V2: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA gate V3: exit 0 (expected 0), 10 s
python3.14 -I -B scripts/t813_variants.py DATA score V3: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA gate V4: exit 0 (expected 0), 10 s
python3.14 -I -B scripts/t813_variants.py DATA score V4: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA verify V0 V1 V2 V3 V4: exit 0 (expected 0), 49 s
python3.14 -I -B scripts/t813_report.py: exit 0 (expected 0), 0 s
python3.14 -I -B scripts/t813_variants.py DATA --mutate=gap: exit 1 (expected 1), 0 s
```

`stdout.log` has the local scratch path replaced by `WORK`.

## Quoted claims

| Source | Claim | Logged | Replay |
|---|---|---|---|
| F900 | ZL B X, V0 to V1 | 120 to 122 | 120 to 122 |
| F900 | ZL B bar, V0 to V1 | 114.50 to 129.35 | 114.50 to 129.35 |
| F900 | ZL B margins V0 to V4 | +5.50, -7.35, +9.80, +8.30, +7.75 | +5.50, -7.35, +9.80, +8.30, +7.75 |
| F900 | IT2a B margins V0 to V4 | +2.80, +2.80, +6.75, +6.75, +6.75 | +2.80, +2.80, +6.75, +6.75, +6.75 |
| F900 | bracketed groups taking the second branch | 817 | 817 |
| README | of which ternaries | 3 | 3 |
| F900 | pooled windows barriers remove, ZL and IT2a (V3) | 195, 69 | 195, 69 |
| F900 | cells where barriers change X (V2, V3 against V0; V4 against V1) | 0 | 0 |
| F900 | variant and reading with B at or below its bar | V1 ZL3b | V1 ZL3b |
| F900 | pooled cells above their bar | 10 of 10 | 10 of 10 |
| F900 | A cells above their bar | 0 of 10 | 0 of 10 |
| F900 | gates finding 20 of 20 plants | 30 of 30 | 30 of 30 |
| F900 | pooled Latin controls above their bar | 20 of 20 | 20 of 20 |
| F900 | V0 JSONs byte-identical to T790 | 21 | 21 |
| README | readings with B alone above, outside V1 ZL3b | 9 of 9 | 9 of 9 |
| README | V1 call | mixed | mixed |
| README | B table row V0: ZL X, mean, bar, margin, then IT2a | 120 / 96.15 / 114.50 / +5.50 / 112 / 96.60 / 109.20 / +2.80 | 120 / 96.15 / 114.50 / +5.50 / 112 / 96.60 / 109.20 / +2.80 |
| README | B table row V1: ZL X, mean, bar, margin, then IT2a | 122 / 102.65 / 129.35 / -7.35 / 112 / 96.60 / 109.20 / +2.80 | 122 / 102.65 / 129.35 / -7.35 / 112 / 96.60 / 109.20 / +2.80 |
| README | B table row V2: ZL X, mean, bar, margin, then IT2a | 120 / 97.35 / 110.20 / +9.80 / 112 / 92.15 / 105.25 / +6.75 | 120 / 97.35 / 110.20 / +9.80 / 112 / 92.15 / 105.25 / +6.75 |
| README | B table row V3: ZL X, mean, bar, margin, then IT2a | 120 / 96.65 / 111.70 / +8.30 / 112 / 92.15 / 105.25 / +6.75 | 120 / 96.65 / 111.70 / +8.30 / 112 / 92.15 / 105.25 / +6.75 |
| README | B table row V4: ZL X, mean, bar, margin, then IT2a | 122 / 99.60 / 114.25 / +7.75 / 112 / 92.15 / 105.25 / +6.75 | 122 / 99.60 / 114.25 / +7.75 / 112 / 92.15 / 105.25 / +6.75 |
| F900 | second pass over every phase is byte-identical (verify exit code) | 0 | 0 |

## Calls

| Variant | Call logged | Call replay |
|---|---|---|
| V0 | one language's | one language's |
| V1 | mixed | mixed |
| V2 | one language's | one language's |
| V3 | one language's | one language's |
| V4 | one language's | one language's |

## Cells

Each pair is logged, then replay.

| Variant | Reading | Cell | Slots | Slots | X | X | Null mean | Null mean | Bar | Bar | Detected | Detected |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | ZL3b | pooled | 17512 | 17512 | 195 | 195 | 166.30 | 166.30 | 184.50 | 184.50 | 20 | 20 |
| V0 | ZL3b | A | 8087 | 8087 | 48 | 48 | 47.30 | 47.30 | 56.40 | 56.40 | 20 | 20 |
| V0 | ZL3b | B | 9425 | 9425 | 120 | 120 | 96.15 | 96.15 | 114.50 | 114.50 | 20 | 20 |
| V0 | IT2a | pooled | 17347 | 17347 | 172 | 172 | 140.55 | 140.55 | 169.00 | 169.00 | 20 | 20 |
| V0 | IT2a | A | 7974 | 7974 | 40 | 40 | 37.15 | 37.15 | 42.60 | 42.60 | 20 | 20 |
| V0 | IT2a | B | 9373 | 9373 | 112 | 112 | 96.60 | 96.60 | 109.20 | 109.20 | 20 | 20 |
| V1 | ZL3b | pooled | 17499 | 17499 | 195 | 195 | 162.00 | 162.00 | 182.20 | 182.20 | 20 | 20 |
| V1 | ZL3b | A | 8085 | 8085 | 48 | 48 | 48.00 | 48.00 | 59.05 | 59.05 | 20 | 20 |
| V1 | ZL3b | B | 9414 | 9414 | 122 | 122 | 102.65 | 102.65 | 129.35 | 129.35 | 20 | 20 |
| V1 | IT2a | pooled | 17347 | 17347 | 172 | 172 | 140.55 | 140.55 | 169.00 | 169.00 | 20 | 20 |
| V1 | IT2a | A | 7974 | 7974 | 40 | 40 | 37.15 | 37.15 | 42.60 | 42.60 | 20 | 20 |
| V1 | IT2a | B | 9373 | 9373 | 112 | 112 | 96.60 | 96.60 | 109.20 | 109.20 | 20 | 20 |
| V2 | ZL3b | pooled | 17450 | 17450 | 195 | 195 | 160.10 | 160.10 | 180.15 | 180.15 | 20 | 20 |
| V2 | ZL3b | A | 8042 | 8042 | 48 | 48 | 47.45 | 47.45 | 58.55 | 58.55 | 20 | 20 |
| V2 | ZL3b | B | 9408 | 9408 | 120 | 120 | 97.35 | 97.35 | 110.20 | 110.20 | 20 | 20 |
| V2 | IT2a | pooled | 17278 | 17278 | 172 | 172 | 142.70 | 142.70 | 153.70 | 153.70 | 20 | 20 |
| V2 | IT2a | A | 7923 | 7923 | 40 | 40 | 37.90 | 37.90 | 46.10 | 46.10 | 20 | 20 |
| V2 | IT2a | B | 9355 | 9355 | 112 | 112 | 92.15 | 92.15 | 105.25 | 105.25 | 20 | 20 |
| V3 | ZL3b | pooled | 17317 | 17317 | 195 | 195 | 162.75 | 162.75 | 180.20 | 180.20 | 20 | 20 |
| V3 | ZL3b | A | 7960 | 7960 | 48 | 48 | 49.30 | 49.30 | 58.50 | 58.50 | 20 | 20 |
| V3 | ZL3b | B | 9357 | 9357 | 120 | 120 | 96.65 | 96.65 | 111.70 | 111.70 | 20 | 20 |
| V3 | IT2a | pooled | 17278 | 17278 | 172 | 172 | 142.70 | 142.70 | 153.70 | 153.70 | 20 | 20 |
| V3 | IT2a | A | 7923 | 7923 | 40 | 40 | 37.90 | 37.90 | 46.10 | 46.10 | 20 | 20 |
| V3 | IT2a | B | 9355 | 9355 | 112 | 112 | 92.15 | 92.15 | 105.25 | 105.25 | 20 | 20 |
| V4 | ZL3b | pooled | 17420 | 17420 | 195 | 195 | 159.30 | 159.30 | 190.20 | 190.20 | 20 | 20 |
| V4 | ZL3b | A | 8039 | 8039 | 48 | 48 | 48.00 | 48.00 | 56.25 | 56.25 | 20 | 20 |
| V4 | ZL3b | B | 9381 | 9381 | 122 | 122 | 99.60 | 99.60 | 114.25 | 114.25 | 20 | 20 |
| V4 | IT2a | pooled | 17278 | 17278 | 172 | 172 | 142.70 | 142.70 | 153.70 | 153.70 | 20 | 20 |
| V4 | IT2a | A | 7923 | 7923 | 40 | 40 | 37.90 | 37.90 | 46.10 | 46.10 | 20 | 20 |
| V4 | IT2a | B | 9355 | 9355 | 112 | 112 | 92.15 | 92.15 | 105.25 | 105.25 | 20 | 20 |

## Latin controls

| Variant | Reading | Cell | Text | X | X | Bar | Bar |
|---|---|---|---|---|---|---|---|
| V0 | ZL3b | pooled | bible | 1241 | 1241 | 1066.45 | 1066.45 |
| V0 | ZL3b | pooled | pliny | 345 | 345 | 301.40 | 301.40 |
| V0 | ZL3b | A | bible | 360 | 360 | 301.25 | 301.25 |
| V0 | ZL3b | A | pliny | 147 | 147 | 139.40 | 139.40 |
| V0 | ZL3b | B | bible | 463 | 463 | 370.05 | 370.05 |
| V0 | ZL3b | B | pliny | 188 | 188 | 168.20 | 168.20 |
| V0 | IT2a | pooled | bible | 1237 | 1237 | 1077.25 | 1077.25 |
| V0 | IT2a | pooled | pliny | 346 | 346 | 289.25 | 289.25 |
| V0 | IT2a | A | bible | 363 | 363 | 315.15 | 315.15 |
| V0 | IT2a | A | pliny | 164 | 164 | 150.10 | 150.10 |
| V0 | IT2a | B | bible | 411 | 411 | 346.15 | 346.15 |
| V0 | IT2a | B | pliny | 184 | 184 | 174.60 | 174.60 |
| V1 | ZL3b | pooled | bible | 1253 | 1253 | 1104.10 | 1104.10 |
| V1 | ZL3b | pooled | pliny | 355 | 355 | 319.00 | 319.00 |
| V1 | ZL3b | A | bible | 358 | 358 | 318.10 | 318.10 |
| V1 | ZL3b | A | pliny | 144 | 144 | 133.00 | 133.00 |
| V1 | ZL3b | B | bible | 427 | 427 | 347.10 | 347.10 |
| V1 | ZL3b | B | pliny | 183 | 183 | 165.05 | 165.05 |
| V1 | IT2a | pooled | bible | 1237 | 1237 | 1077.25 | 1077.25 |
| V1 | IT2a | pooled | pliny | 346 | 346 | 289.25 | 289.25 |
| V1 | IT2a | A | bible | 363 | 363 | 315.15 | 315.15 |
| V1 | IT2a | A | pliny | 164 | 164 | 150.10 | 150.10 |
| V1 | IT2a | B | bible | 411 | 411 | 346.15 | 346.15 |
| V1 | IT2a | B | pliny | 184 | 184 | 174.60 | 174.60 |
| V2 | ZL3b | pooled | bible | 1223 | 1223 | 1071.05 | 1071.05 |
| V2 | ZL3b | pooled | pliny | 343 | 343 | 299.15 | 299.15 |
| V2 | ZL3b | A | bible | 356 | 356 | 301.05 | 301.05 |
| V2 | ZL3b | A | pliny | 146 | 146 | 136.05 | 136.05 |
| V2 | ZL3b | B | bible | 460 | 460 | 368.15 | 368.15 |
| V2 | ZL3b | B | pliny | 188 | 188 | 170.20 | 170.20 |
| V2 | IT2a | pooled | bible | 1221 | 1221 | 1063.35 | 1063.35 |
| V2 | IT2a | pooled | pliny | 346 | 346 | 286.15 | 286.15 |
| V2 | IT2a | A | bible | 363 | 363 | 319.15 | 319.15 |
| V2 | IT2a | A | pliny | 162 | 162 | 148.20 | 148.20 |
| V2 | IT2a | B | bible | 411 | 411 | 350.05 | 350.05 |
| V2 | IT2a | B | pliny | 182 | 182 | 166.35 | 166.35 |
| V3 | ZL3b | pooled | bible | 1206 | 1206 | 1029.45 | 1029.45 |
| V3 | ZL3b | pooled | pliny | 341 | 341 | 291.10 | 291.10 |
| V3 | ZL3b | A | bible | 354 | 354 | 295.05 | 295.05 |
| V3 | ZL3b | A | pliny | 145 | 145 | 131.00 | 131.00 |
| V3 | ZL3b | B | bible | 456 | 456 | 364.20 | 364.20 |
| V3 | ZL3b | B | pliny | 187 | 187 | 169.20 | 169.20 |
| V3 | IT2a | pooled | bible | 1221 | 1221 | 1063.35 | 1063.35 |
| V3 | IT2a | pooled | pliny | 346 | 346 | 286.15 | 286.15 |
| V3 | IT2a | A | bible | 363 | 363 | 319.15 | 319.15 |
| V3 | IT2a | A | pliny | 162 | 162 | 148.20 | 148.20 |
| V3 | IT2a | B | bible | 411 | 411 | 350.05 | 350.05 |
| V3 | IT2a | B | pliny | 182 | 182 | 166.35 | 166.35 |
| V4 | ZL3b | pooled | bible | 1248 | 1248 | 1087.35 | 1087.35 |
| V4 | ZL3b | pooled | pliny | 353 | 353 | 307.30 | 307.30 |
| V4 | ZL3b | A | bible | 356 | 356 | 324.15 | 324.15 |
| V4 | ZL3b | A | pliny | 140 | 140 | 130.05 | 130.05 |
| V4 | ZL3b | B | bible | 423 | 423 | 354.35 | 354.35 |
| V4 | ZL3b | B | pliny | 183 | 183 | 157.10 | 157.10 |
| V4 | IT2a | pooled | bible | 1221 | 1221 | 1063.35 | 1063.35 |
| V4 | IT2a | pooled | pliny | 346 | 346 | 286.15 | 286.15 |
| V4 | IT2a | A | bible | 363 | 363 | 319.15 | 319.15 |
| V4 | IT2a | A | pliny | 162 | 162 | 148.20 | 148.20 |
| V4 | IT2a | B | bible | 411 | 411 | 350.05 | 350.05 |
| V4 | IT2a | B | pliny | 182 | 182 | 166.35 | 166.35 |
