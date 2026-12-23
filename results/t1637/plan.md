# T1637 plan: does verse-per-line Latin drift as the Voynich does?

Issue #1240. A new test, not a recount. Measure only. Written 2026-12-23, before any position of any text here is computed.

## Question

If each written line is a unit, Latin grammar alone may give twin words different places in the line. Prose broken at arbitrary points should show none.

## Amendments, recorded 2026-12-23 10:20 PST, before any position is computed

The coordinator made all three, after type counts and line lengths showed the issue's rule could not be run as written.

1. **Plant size.** The issue's +.03 per class forecasts Q/k 4.66 on CREMMA against a reference of 8.08, so the control could not pass. The plant is now the smallest per-class D whose forecast, from type counts and line lengths alone, reaches the reference in at least 19 of 20 subsamples: **+.0485**. The control then shows that prose with a drift at least as strong as the Voynich's reaches the reference. The +.042 first quoted is the size at which the mean forecast reaches it (50% of copies).
2. **Unit lines are the Vulgate only.** The Regimen has no twin pairs at these cuts.
3. **Pliny 20-27 is not deciding.** Its twin tokens (3,409) are below the cut of 9,185. It is reported at its own size. Deciding prose is Dioscorides and the CREMMA lines.

## What has been seen

Type counts, words per line and line lengths of every text (`classes.md`). The forecast (`forecast.md`). Shuffle SDs (`sdcheck.md`), which do not depend on where a word sits. GC2a's D, SD and Q from T1633. No D of any Latin or Greek text.

## Texts

Words are casefolded, combining marks dropped, æ and œ opened, j read as i and v as u. Letters only. Lines under 4 words are dropped. Positions 0 and last are never read.

| Name | Lines | Role |
|---|---|---|
| vulgate | `bible/Latin.xml`, one verse a line, verses of 6 to 14 words | unit, deciding |
| regimen | `regimen/`, one `<p>` block a line | unit, no twin pairs |
| dioscorides | `dioscorides/dioscorides.xml`, poured | prose, deciding |
| cremma | every folder of `t641_CREMMA-Medieval-LAT`, the manuscripts' own lines, T641's block filter | prose, deciding |
| pliny | books 20 to 27, poured | prose, reported |

The Dioscorides on disk is Greek. There is no Latin one.

**Pour.** T373's scripts pour into the manuscript's herbal pages, one chapter per page cut at the page's end, not into GC2a B's line lengths. No GC2a B pour exists in the repo. So its two text readers are copied, and each text is poured as one stream into the word counts of GC2a language B's lines, in file order, cycled. The last partial line is dropped.

Inputs and their SHA-256 are in `SHA256SUMS`, relative to `dl/`. Phases stop if they differ.

## Classes

T1619's `classes` and `eligible`, unchanged, with one letter as one unit: two types differing in one letter at the same place, each with 30 or more mid-line tokens, and 5 or more such pairs in a class. T1607's excluded pairs are manuscript glyphs and are not applied. The lists are in `classes.json` and `classes.md`, committed with this plan. A reading without the 5-pair floor is reported and decides nothing.

## Statistic

T1600's D per class. T1633's Q, the sum over classes of (D / SD)^2, divided by the number of classes k.

**SD.** T1633 shuffled 10,000 times. One CREMMA subsample takes 65 s that way, so 200 subsamples a text would take many hours. SD is computed exactly instead: the SD over every within-line shuffle of the mid-line words. It agrees with T1633's stored SDs on GC2a within 1.7%, and with 10,000 shuffles of one CREMMA subsample within 1.3% (`sdcheck.md`).

**Subsample.** Of a text's mid-line tokens of twin words, 9,185 are kept at random (`random.Random("1637:<text>:sub:<k>")`). The others are blanked and keep their slots. 9,185 is GC2a B's mid-line count for T1633's 12 classes. 200 subsamples a text. SD and D are computed on each subsample. CREMMA holds 9,320, so its subsamples are nearly the same and its share is close to all or nothing.

**Reference.** T1633's GC2a Q over 12 classes: 96.99 / 12 = 8.0825. It came from all 12,773 twin tokens, more than the cut. The Vulgate is also scored at 12,773, not deciding.

## Forecast of the plant size

20 CREMMA subsamples, 200 within-line shuffles each. A forecast copy's D per class is +size or -size at random plus one shuffle's D, over that subsample's exact SD. The size is the first step of .0001 at which 95% of the 4,000 copies reach Q/k 8.0825. "19 of 20" is read as that share of all copies.

## Positive control, scored first

CREMMA, T1619's plant as T1633 runs it: all classes at once, a random direction per class per copy, mid-line words shuffled within lines. Move probabilities start at .1 and are calibrated as in T1633 (200 copies, 6 rounds) to a signed D of +.0485. 20 planted copies, each cut to 9,185.

| Arm | Pass bar |
|---|---|
| planted | Q/k at or above the reference in 18 or more of 20 |
| unplanted (shuffled, no plant) | at or above it in 1 or fewer of 20 |

The negative arm is this plan's addition. Either bar missed: **control-failed**, and no text is scored. Calibrated D is reported beside the size.

## Decision

Unit share: the share of the Vulgate's 200 subsamples with Q/k at or above the reference. Prose share: the same over the 400 subsamples of Dioscorides and CREMMA.

| Unit share | Prose share | Verdict |
|---|---|---|
| under 1% | any | refuted |
| 50% or more | under 1% | supported |
| any other | | mixed |

Each prose text is also reported alone. **Undecided** if the runs under PYTHONHASHSEED 0 and 1 differ in any byte.

## Reported, not deciding

- Q/k per text, and each class's D, SD and share of Q.
- Ending and stem pairs: a pair differing in one of its last 2 letters is an ending pair. Classes are rebuilt from each set and Q/k is reported for both.
- Pliny, the Vulgate at 12,773, and every text without the 5-pair floor.

## Code and commands

`scripts/t1637.py`, `scripts/t1637_load.py`, `scripts/t1637_run.sh`. They reuse T1600, T1619 and T1633 unchanged. Python 3.14, standard library, 2 processes at `nice -n 10`.

```
python3.14 -B -s scripts/t1637.py check
bash scripts/t1637_run.sh classes  <dl> <scratch>
python3.14 -B -s scripts/t1637.py sdcheck <dl>
bash scripts/t1637_run.sh forecast <dl> <scratch>
bash scripts/t1637_run.sh control  <dl> <scratch>
bash scripts/t1637_run.sh score    <dl> <scratch>
```

`t1637_run.sh` runs a phase under hash seeds 0 and 1 and compares the outputs byte for byte. `sdcheck` prints run times and is run once.
