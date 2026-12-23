# T1075 · Did the pooled ring-start controls reproduce?

**Supported.** All [20 checks](checks.csv) match. Both readings fell
well below the required 16 detections in 20 trials. T766 stays undecided.
The gate uses the number of readable ring starts. It never measures their
actual opening glyphs. No individual glyph or post hoc analyses were run.

| Reading | Ring pages | Ring starts | Later words on ring pages | Continuing-line starts | Plant odds | 95% interval | Raised hits | Plain hits |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| ZL3b | 28 | 209 | 2,584 | 3,343 | 1.26 | [1.13, 1.40] | 4 | 0 |
| IT2a | 28 | 212 | 2,556 | 3,330 | 1.25 | [1.12, 1.39] | 5 | 0 |

[Full precision](controls.csv) · [Synthetic trials](copies.csv)

The plant odds compare continuing-line starts with later words on pages
that have both. A hit is an opening y, t or ch. For each ring page the
simulation takes its later-word odds and multiplies them by the plant
odds, or by one in the plain arm. It draws a fresh binary result for
each ring slot. A trial counts as detected if the lower endpoint of
the synthetic odds interval exceeds one.

## Unstated steps

I counted five delegated conventions in the source plan.

| Step | Convention used |
|---|---|
| Locators | Use numbered folio faces with an optional panel digit. Accept an optional trailing lowercase letter on the locus number and require a subtype. The permitted locator prefixes are `@ + * = ~ &` or none. |
| Boundaries | Remove `<~>` with the other tags. Split `<->`, commas and dots. Preserve brace contents, take the first bracket choice and discard empty pieces. |
| Coverage | Keep later readable words even when the first token is unreadable. Count continuing-line starts on all pages but use only pages with both kinds in the corresponding odds. |
| Draw order | Sort page names lexically. Restart Random(766) per reading. Simulate plain trials before raised trials with one uniform variate per ring slot. |
| Page intervals | Restart the PCG64 stream for the line estimate and again at the beginning of the trial series. Continue across all 40 trials. Use the same page indices for numerator and denominator, discard zero denominators and interpolate the percentiles. |

## Independence and verification

The earlier T793, T794, T807, T809 and T883 inventories list T766.
I worked on the related T685 method and T1050 loci, and read the
published gate table before proposing this recount. After filing I
inspected the original locator, token and random-order conventions in
T766 and T726. The new reader and resampler use standard-library Python,
including my earlier PCG64 implementation from T1039 and T1050.
No reviewed module was imported or executed.

Commit `7b5a7221` froze the [plan](plan.md) and [toy checks](toy.csv)
before counts. Changing readable ring openers left the input counts
unchanged. Initially the mutation dropped a continuation from just one
version of this toy, also failing its invariance test. Applying the
mutation to both toy versions isolated the coverage failure before the
commit. The clean toy results were unchanged. All CSVs replayed byte
for byte.

Set `DATA` to the directory containing `ivtff/` and run from the worktree root.

```sh
nice -n 10 python3 -I -B scripts/t1075_recount.py --toy
nice -n 10 python3 -I -B scripts/t1075_recount.py
nice -n 10 python3 -I -B scripts/t1075_recount.py --verify
```

The broken-frame check must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1075_recount.py --mutate
```
