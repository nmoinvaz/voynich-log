# T1071 · Recount of T747’s failed paragraph-ending controls

**Supported.** All [16 checks](checks.csv) match. The original question
stays **undecided**. Even the best-performing sample detected the planted
odds ratio in only five of 20 trials. A passing gate required at least 16.
This review did not compute observed odds or repeat the exploratory sweep.

| Reading | Section | Pages | Informative strata | Raised hits | Plain hits | Plain upper end below 1.5 |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | A | 114 | 27 | 2 | 0 | 2 |
| ZL3b | B | 82 | 39 | 4 | 0 | 7 |
| IT2a | A | 114 | 34 | 2 | 0 | 3 |
| IT2a | B | 82 | 48 | 5 | 0 | 7 |

Each arm has 20 trials. The last column is descriptive. A stratum has
to contain at least one eligible full final line and one middle line of
the same word count on the same page. The original deciding sample,
ZL3b B, had only 39 such strata across 82 pages.

[Totals](controls.csv) · [Intervals and excluded draws by trial](copies.csv)

## Computation

I exchanged labels within each stratum, then raised the odds on full
final lines by a factor of 1.5 in the planted arm. At pooled probability
p, the chance of changing a zero to a one is p/(2+p). The two arms
use separate trials. Only exchanged labels enter the Mantel–Haenszel
calculation.

The 95% intervals use percentile endpoints over 2,000 page draws with
replacement. Each draw uses the same page multiplicities for numerator
and denominator. A trial counts as detected when the lower endpoint
exceeds one. Across 160 trials, 1,489 of 320,000 resamples had zero
denominators. Every trial retained finite draws.

## Unstated steps

I count five choices delegated to earlier code or left implicit in
the [T747 plan](../t747/plan.md).

| Step | Convention used |
|---|---|
| Locator and role | Read numeric P loci on numbered folio faces with an optional panel digit. Use the reading’s page changes, @, explicit starts and previous ends to assign roles before excluding empty lines. |
| Cleaning | Keep the first bracket choice and the contents of braces. Strip comments, hand tags and whitespace. Split at dots, commas and both drawing markers. Collapse repeated separators. |
| Glyphs | Treat cth, ckh, cph, cfh, ch and sh as single glyphs alongside individual letters. |
| Exchange order | Sort pages as strings. Visit word counts in first eligible occurrence order, with full final labels before middle labels. Keep pages without matched strata in the bootstrap. Shuffle only matched strata. |
| Random draws | Restart the exchange stream at 747 per sample. Run raised copies before plain copies. Use a separate page stream at 747, reused across copies. Drop nonfinite draws and interpolate percentiles linearly. |

## Independence and replay

T747 and its parent T740 had other runners. I wrote T735, T1053 and
T1061 and inspected T740’s sources. I checked T747 and its dependencies
for unstated conventions. The parser, exchange and paired resampler
here use only the Python standard library. No reviewed scripts were
imported or executed.

Commit `6c705bcc` froze the [plan](plan.md) and [toy checks](toy.csv)
before counting any real lines. The two synthetic tables give exact
pooled odds of 13/7. Assigning median ties to short lines failed the
expected check. Every generated CSV verified byte for byte.

Set `REPO` to the local archive checkout containing
`voynich_20261028/data/`. Run from the worktree root.

```sh
nice -n 10 python3 -I -B scripts/t1071_recount.py --toy
nice -n 10 python3 -I -B scripts/t1071_recount.py
nice -n 10 python3 -I -B scripts/t1071_recount.py --verify
```

The mutation must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1071_recount.py --mutate
```
