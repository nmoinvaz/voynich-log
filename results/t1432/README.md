# T1432: recount of T175 (finding F177)

**Verdict: supported.** All 26 deciding rows pass under the reviewed code's conventions and the
committed loader (brace letters kept). Neither p is below .01, so the call "refuted" (not clearly
dependent) follows.

| Value | F177 | Recount | Blind pass |
|---|---:|---:|---:|
| Herbal obs/exp | 1.26 | 1.2636 | 1.127 |
| Recipes obs/exp | 1.37 | 1.3672 | 1.274 |
| Biological obs/exp | 1.20 | 1.2023 | 1.130 |
| Section p | .033 | .0330 | .411 |
| Hands, lowest | 1.24 | 1.2378 | 1.122 |
| Hands, highest | 1.35 | 1.3522 | 1.281 |
| Hand p | .054 | .0539 | .606 |

The blind pass does not match the logged values. It reaches the same call.

With the code's seeds, the rebuilt observed and expected shares and word counts equal
artifact/data.json on all 196 pages. No value needs the loader with braced letters deleted; its
values are in the braces_deleted column of checks.csv. Under it the lowest hand ratio is 1.21 and
hand p is .072.

## Failing rows

8 of 59 rows fail, none deciding. They are the ratios in the T175 section of results/t170_176.md,
compared with the fixed map. The plan marked them as superseded by F177.

Exploratory, chosen after reading the code: counting the shuffled baseline by characters instead
of glyphs gives every ratio, page count and p of that section to its last digit.

The p tolerances are wide (.14 section, .18 hands) because a new shuffle seed moves p (SD .024
and .032 over 200 seed pairs). Both p values also match exactly, and pass the narrower binomial
form.

## Commands

| Command | Exit |
|---|---:|
| python3.14 -I -B scripts/t1432_recount.py ~/Source/voynich-log/dl/ivtff results/t1432/blind.json | 0 |
| python3.14 -I -B scripts/t1432_checks.py . ~/Source/voynich-log/dl/ivtff results/t1432 | 0 |
| both again into <scratch>, then cmp of blind.json, checks.csv, unstated.csv, values.json | 0 |

Each ran as one process under nice -n 10.

## Unstated steps

unstated.csv gives each step's effect, changed one at a time from the code convention.

| Step | Code convention | Effect of the other reading |
|---|---|---|
| Repeat window | within a line; shuffles refill the line lengths | across lines, ratios fall by .06 to .11 |
| Group ratio | word-weighted obs over word-weighted exp | exp of mean log, ratios fall by .02 to .09 |
| Variance weights | words per page | one per page, section p .31, hand p .54 |
| Page names | f<number> only, so fRos is left out | fRos kept, section p .014, hand p .012 |
| Page set | Currier A or B pages | all pages, p .035 and .069 |
| Page value | .005 added to obs and exp | plain log, p .025 and .049 |
| Small groups | permuted but not printed | left out, p .024 and .056 |
| <~> mark | removed, joining both sides | split, lowest hand 1.20 |
| Braces | kept | deleted, lowest hand 1.21, hand p .072 |
| Seeds | Random(1) shuffles, Random(4) labels | own seeds move p, see above |

Glyph units (ch, sh and benched gallows as one) and the p form matched the blind reading.

No single change takes either p below .01.

## Text slips

- results/t170_176.md:63-73: the T175 table and p values predate the map fix and nothing there
  points to results/t175_rerun.md, which F177 cites. Hand p reads .152 there and .054 in F177.
  Line 75 repeats the old p values.
- artifact/index.html:98 (the map's description, not a T175 file): Repeats does not say that only
  words on the same line count.

## Exposure

While looking up the layout of artifact/data.json, the stored f1r values were printed before the
blind pass. The blind script does not read that file.
