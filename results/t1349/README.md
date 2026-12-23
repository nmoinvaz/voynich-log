# T1349 · Recount of T709

**Supported.** All 25 deciding checks pass, and the reading follows. All 464 other checks pass too.

T709 is exploratory, and this recount does not change that. The reading depends on T369's word
division and its 40×40 part table (see [Sensitivity](#sensitivity)).

## F797

GC and IT minus ZL in the ending link R. "Other draws" uses other shuffle seeds and another page
bootstrap generator.

| Section | Lines | Difference | F797 | Recount | Other draws |
|---|---|---|---|---|---|
| A | agree | GC−ZL | +.011 (−.009 to +.032) | +.0108 (−.0090 to +.0315) | +.0074 (−.0138 to +.0291) |
| A | differ | GC−ZL | +.040 (+.021 to +.079) | +.0403 (+.0212 to +.0787) | +.0398 (+.0199 to +.0760) |
| A | differ | IT−ZL | −.018 (−.043 to +.016) | −.0180 (−.0425 to +.0160) | −.0188 (−.0429 to +.0135) |
| B | agree | GC−ZL | +.003 (−.003 to +.009) | +.0031 (−.0032 to +.0093) | +.0031 (−.0036 to +.0099) |
| B | differ | GC−ZL | +.024 (+.016 to +.035) | +.0241 (+.0157 to +.0354) | +.0242 (+.0163 to +.0356) |

B differ, ZL to GC: 693 splits and 62 merges, as F797 states.

Under T709's own streams, every value in `tables.md` reproduces to its printed digit, and so do
all counts and final glyphs. [`judged/checks.csv`](judged/checks.csv) lists each check with its
tolerance. None fails.

## Independence

- The first pass used only T709's `plan.md`, `README.md`, `tables.md`, task row, F797, issue #952
  and the IVTFF files. It was committed and pushed (d1816d13) before any reviewed code was opened.
- A handover note from earlier tasks was read at start. It states two parse conventions from other
  recounts: benched glyphs as one, and P loci only.
- No memory of T709's code from an earlier task.
- The judged pass was written after reading `t709_spaces.py`, `t709_boot.py` and what they import.
  It imports none of them. It reads the pooled v101 table from
  `results/t442/t442b_tables.json` as data.
- NumPy's `default_rng(709).integers` is rewritten in the standard library. NumPy is not installed here, so it was
  not tested against it directly. The bounds matching `tables.md` to six decimals confirms it.
- The first pass pooled its word division over lines aligned from ZL, not over the three full
  readings as its plan said. It does not enter any judged number.

## Unstated steps

Judged under the reviewed code's convention. Each row switches one step back to the first-pass
choice. Intervals in this column come from 200 draws. Full values are in
[`judged/unstated.csv`](judged/unstated.csv).

| Step left open | Reviewed convention | Effect of the first-pass choice |
|---|---|---|
| Word division | T362 hard EM, no random start | A and B differ GC−ZL intervals include 0; A rule flips |
| Part table | 40 commonest initials and endings, rest pooled | A differ GC−ZL interval includes 0; A rule flips |
| v101 table | pooled T442 table | B ZL to GC splits/merges 99/10, not 693/62 |
| Drawing gaps | neighbors pair across them | A agree GC−ZL +.001, not +.011 |
| Unreadable words | dropped, neighbors pair across | differences move by .004 or less |
| `'` in a word | word unreadable | same-to-differ and differ-to-same move; differences by .0021 or less |
| `<~>` | joins the two sides into one word | B counts move by 1; differences by .001 or less |
| T646 readable counts | compared across all three readings | A 133/205, not 158/31 |
| fRos pages | excluded | B missing 12, not 1; no difference moves |
| Shuffle and draw generators | `random.Random(seed)`, NumPy PCG64 | at 2,000 draws, A agree GC−ZL +.007; flags unchanged |

## Sensitivity

The reading holds under T709's choices, but not under every reasonable one. With a soft EM division
instead, A differ GC−ZL is +.020 (−.017 to +.112). With every part kept, it is +.024 (−.016 to
+.100). Both intervals include 0, so A would no longer read as spacing-dependent.

## Text slips in T709's files

None changes a verdict.

1. `findings.csv:798` gives the upper bound for A agree GC−ZL as +.032. The value is +.031453
   (`results/t709/tables.md:48`), which rounds to +.031. The report's +.0315
   (`results/t709/README.md:10`) was rounded a second time.
2. `results/t709/README.md:33-34` says "Counting readable words alone as in T646". The counts below
   it (158/31 and 145/39) compare readable words across all three readings. T646 compared ZL and
   GC2a only, which gives 133/205 and 128/278. Both directions still occur.
3. `findings.csv:798` says the link "follows GC's word spacing, not the glyphs". That is stronger
   than `results/t709/README.md:25-26`: "without proving that spaces alone caused the difference".

## Run

Python 3.14 standard library, `-I -B`, one process at `nice -n 10`. Run from the worktree root.

```sh
nice -n 10 python3.14 -I -B scripts/t1349_first.py ~/Source/voynich-log/dl/ivtff results/t1349/first-pass/first.json > results/t1349/first-pass/first.log
nice -n 10 python3.14 -I -B scripts/t1349_judged.py ~/Source/voynich-log/dl/ivtff results/t1349/judged > results/t1349/judged-run.log
```

| Command | Exit |
|---|---:|
| first pass | 0 |
| judged pass, run 1 | 0 |
| judged pass, run 2 into a scratch folder | 0 |
| `cmp` of `values.json`, `checks.csv`, `unstated.csv` and the log between runs | 0 |

Self-checks cover a split and merge example and page-weighted information against direct counting on
a repeated page.
