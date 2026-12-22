# T765 · Does a line's first word match the length of the first word above?

**No: first glyph only (ZL3b).** With page and first-glyph class held, the two
lengths are no more alike than the exchange gives: A -.020 (p .87), B +.011 (p .26).
Both intervals stop short of the planted +.05.

IT2a beside comes out **mixed**: its B shows +.034 (p .023), interval -.003 to +.069.

![Excess length correlation by section, test and transcription](t765.svg)

[Every table](t765.md) · [Plan](plan.md)

## Main test

Spearman of the two opener lengths, against lower openers exchanged within page and
first-glyph class. Excess is observed minus the exchange mean.

| Reading | Section | Pairs | Excess | 95% interval | p |
|---|---|---:|---:|---:|---:|
| ZL3b | A | 1323 | -.020 | -.055 to +.015 | .87 |
| ZL3b | B | 1988 | +.011 | -.027 to +.045 | .26 |
| IT2a | A | 1304 | +.003 | -.025 to +.035 | .42 |
| IT2a | B | 1973 | +.034 | -.003 to +.069 | .023 |

## Gate

A planted +.05 was found in 20/20 (A) and 19/20 (B) copies of ZL3b, and 19/20 in
both sections of IT2a. An excess of about +.029 is enough for p < .05, so setting
every copy to exactly +.05 would pass too. The plan and gate were committed at
d9a5131b, before any observed value.

## Beside (no verdict)

- **Words read as written.** 92 ZL pairs (IT2a 27) differ. The calls stay: ZL A
  p .62, B p .33; IT2a B p .019.
- **Second glyph held too** (one reading of the rule's "second glyph's class"): same
  picture. IT2a B +.025 (p .031).
- **Second glyph's class followed** (the other reading): in B the two openers share it
  a little more than expected, ZL O/E 1.06 (472 against 445.7, p .010), IT2a 1.05
  (p .040). Mutual information agrees in ZL (p .035) and not in IT2a (p .26). A shows
  nothing. This is a lead, not a result.
- **Page held only.** In A the lengths are less alike than the page gives: -.087 (ZL),
  -.058 (IT2a), both intervals below 0. With the first-glyph class held this is gone,
  so it goes with the first-glyph pairing.

## Limits

- A third of A's openers and a sixth of B's have no different partner to exchange
  with, because page and class leave small groups.
- The upper line is a paragraph's first line in 18% of A pairs and 24% of B pairs,
  where openers run long (T704). These were not split out.
- ZL and IT2a read the same pages, so IT2a is not a second sample. Why B differs
  between them by .023 was not traced.

## Checks

- The logged lines equal T328's and the pairs equal T343's (asserted in the script).
- A separate parser and rank correlation give the same four observed values.
- Each simulated exchange mean matches the exact one within four standard errors.
- The fixture passes, and `--mutate=para`, `class` and `cut` each fail it.
- A second run of every step changed no file.

## Reproduction

From the worktree root:

```sh
scripts/t765_run.sh fixture
scripts/t765_run.sh gate
scripts/t765_run.sh score
scripts/t765_run.sh report
uv run --python python3.14 python scripts/t765_graph.py
```
