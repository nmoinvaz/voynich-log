# T1365: recount of T169 and T170

**Verdict: supported.** All 52 deciding checks pass under the reviewed code's conventions. No check
fails. Every Voynich count, mean, shortening and share in results/t162_169.md lines 80 to 88,
results/t170_176.md lines 1 to 10, F171 and F172 is reproduced exactly. The interval bounds are
within tolerance. The T170 call follows: B still shortens 6.8% without words ending in m or g, so
the shortening is general. The T169 call follows too (B +6.9%, A -3.1%, control taken as printed).

| | Line-final words | Mid-line words | Shortening | 95% interval (recount) |
|---|---:|---:|---:|---|
| A | 1,315 | 7,354 | -3.1% | -5.4 to -0.5 (printed -5.7 to -0.9) |
| B | 1,975 | 15,900 | +6.9% | +5.2 to +8.5 (printed +5.5 to +8.4) |
| B without m/g words | 1,538 | | +6.8% | |

## Blind pass

results/t1365/blind.txt, committed and pushed as dbac27fe before any reviewed code was opened. It
used the natural readings in plan.md and did not give the exact values:

| | Blind | T169/T170 |
|---|---:|---:|
| A line-final / mid-line | 1,321 / 7,457 | 1,315 / 7,354 |
| B line-final / mid-line | 1,990 / 16,024 | 1,975 / 15,900 |
| A shortening | -3.3% | -3.1% |
| B shortening | +6.5% | +6.9% |
| B without m/g words | +6.3% | +6.8% |

The calls are the same. The gaps come from the unstated steps below.

## Unstated steps

unstated.csv gives each step's effect when changed one at a time. All numbers below are
exploratory. Three choices matter:

| Reading changed | A | B | B without m/g |
|---|---:|---:|---:|
| reviewed convention | -3.1% | +6.9% | +6.8% |
| comma joins instead of splitting | -6.9% | +1.8% | +1.4% |
| every EVA letter is a glyph | +1.3% | +10.3% | +9.8% |
| first word of a line counted as mid-line | -0.6% | +8.1% | +8.0% |

Splitting at commas (uncertain spaces) was also the blind reading. It is not stated in either report
or task row, and B's shortening depends on it. With commas joined, B's shortening falls to 1.8%,
2.6 points over the control where T169 asks for 5. T170's "general" call would not stand either:
1.4% is under its 2% line.

The other steps change B's shortening by 0.2 points or less: where a paragraph ends, the three-word
minimum, when non a-z words are dropped, the `<~>` break and the bootstrap unit.

## Text slips

- tasks.csv:170 (T169) requires "bootstrap p < 0.01". scripts/t162_169.py computes no p, and
  results/t162_169.md lines 82 to 86 report none. The recount's share of B line draws at or below
  the control is 0 of 2,000, so the call holds.
- results/t162_169.md:88 and results/t170_176.md:10 are raw Python return values left in the report.
- results/t170_176.md:8 does not say the last-glyph shares are B only. It lists the six commonest
  line-final glyphs and omits g, one of the two endings removed.
- results/t162_169.md lines 80 to 86 do not state the three-word line minimum or the 200 draws.

## Run

From the worktree root, Python 3.14, one process. Data dl/ivtff/ZL3b-n.txt, the same bytes as
the copy the reviewed scripts read.

    nice -n 10 python3.14 -I -B scripts/t1365_count.py                        # exit 0, blind.txt
    nice -n 10 python3.14 -I -B scripts/t1365_recount.py                      # exit 0, run1.log
    nice -n 10 python3.14 -I -B scripts/t1365_recount.py results/t1365/run2   # exit 0, run2.log
    cmp results/t1365/checks.csv results/t1365/run2/checks.csv                # exit 0
    cmp results/t1365/unstated.csv results/t1365/run2/unstated.csv            # exit 0
    cmp results/t1365/run1.log results/t1365/run2.log                         # exit 0

scripts/t1365_count.py is the blind pass as it was run. The Latin control was not recounted. The
runs were on macOS, not the machine and Python version named in the issue.
