# T1495 plan: independent recount of T717

Written before any count. Sources read: results/t717/, results/t693/, results/t667/ (reports), the
T717, T693 and T667 task rows, F805, issue #1098. No t717, t693 or t667 script is opened before
the first counts are pushed. Solver built at task start from origin/main (73d38a1c); this task does
not call it.

Python 3.14 standard library, `-I -B`, one process, nice 10. Data: ~/Source/voynich-log/dl/ivtff
(ZL3b-n, IT2a-n, GC2a-n).

## What is counted

1. Per reading (ZL3b, IT2a, GC2a) and Currier language: T667's line inventory (physical, no-last,
   split, unknown, short, final, main).
2. Per cell (reading, language, hand) and per section group (at least 20 paragraph-final lines):
   pages, paragraph-final lines, word SD, null SD, mean D, 95% page-bootstrap interval.
3. The power gate: 20 planted trials, detections, testable at 16 or more.
4. The calibration: 200 shuffles per cell, pooled mean and variance of the standardized means.
5. The call per reading.

## Parse steps

The reports do not state these. Each is my first choice. Where a choice has alternatives, pick the
one that matches T667's and T693's printed line inventories (and then word SD), never D, an interval
or a gate count.

- Page variables $L, $H, $I from ZL3b's page headers, used for all three readings.
- Physical line: a locus of type P* on a page with $L A or B.
- Paragraph-final: the line carries `<$>`.
- Cleaning: drop `<!...>` comments, `<%>`, `<$>`; other `<...>` tags break words; `[a:b]` takes the
  first reading; braces go, their letters stay; `'` goes; `.` and `,` break words.
- Units: cth, ckh, cph, cfh, ch, sh count as one glyph in EVA; `@nnn;` is one glyph; every other
  character is one. In GC2a every character is one.
- No-last: the last word holds `?`. Unknown: another word holds `?`. Short: under four words.
- Split: the line has a next line in its paragraph, and its last word joined to that line's first
  word occurs as a word in that reading and language.
- Order of exclusion: no-last, split, unknown, short, then final or main.
- Hand: $H in 1-5. Pages with another or no $H (f115r among them) are left out and counted.
- Cell SD: population SD of all word lengths on the cell's main (continuing) lines. A section group
  uses its own main lines.
- D of a line: (last length - mean of the others) / SD. Cell D: mean over paragraph-final lines.
- Null SD: sqrt(sum of (n*sum x^2 - (sum x)^2)/(n-1)^2 / SD^2) / L.
- Interval: resample the cell's pages that hold a final line, with replacement, 2,000 times,
  random.Random(663) per interval, pages in file order; D is sum over lines / line count; linear
  2.5% and 97.5% endpoints.
- Gate: random.Random(717) restarted per cell; 20 trials; each shuffles each sorted final line and
  adds .23 (A) or .13 (B) SD to the last length. Detected when the lower endpoint is above 0.
- Calibration: random.Random(663) restarted per cell; 200 shuffles of each sorted final line;
  z = shuffled mean D / null SD; pooled mean and population variance over all cells.
- Call: hands 1 (A), 2 (B), 3 (B), testable ones only. Under two: untestable. All lower endpoints
  above 0: shared. Exactly one: one hand's. Else mixed.

## Tolerances

- Line counts, D without draws and null SD: exact to the last printed digit.
- Draw-based values (interval ends, gate counts, calibration mean and variance): within
  4 * sqrt(SE_target^2 + SE_own^2) plus half the last printed digit. SE_target = SE_own, since own
  draws equal the target's (2,000 per interval, 20 trials, 3,000 calibration draws); if T717's code
  ran another draw count, SE_target = SE_own * sqrt(own draws / target draws).
- SE_own: interval end, SD of that end over 40 further bootstrap seeds (10000-10039). Gate count,
  sqrt(20 p (1-p)). Calibration mean, sd(z)/sqrt(3000); variance, sqrt((m4 - var^2)/3000).
- A gate count at 0 or 20 in either run: each SE is 20 * sqrt(pbar(1-pbar)/20), with
  pbar = (hits_target + hits_own + 1)/(20 + 20 + 2). The same pooled form for any other share at
  0 or 1 or at the floor 1/(draws+1).
- A value that depends on set or dict order is reported over hash seeds 0-4 and judged by the spread.

## Decision

Deciding rows: every number in F805 and in the issue's hypothesis (hands rule, line counts
132/139/257 and 11, D .474/.207/.310/-.354/.477/.324, the three intervals, ZL gate counts 16/8/12
of 20, null SD .066-.086, 1.5-2 SD, the gate outcomes of hands 1-3 in ZL3b, IT2a and GC2a, every
section group failing, calibration 3,000 draws, mean +.028, variance .998, the untestable call).
Beside: the other rows of T717's score and gate tables.

- supported: every deciding value matches and the gate outcomes and the call follow.
- refuted: a deciding one fails under the reviewed code's convention, with the concrete case.
- undecided: a deciding check cannot run.

After the first counts are pushed, T717's code may be read. Every step it takes that this plan left
open or chose otherwise goes to unstated.csv with its effect, and the judged values follow the
code's convention. If the logged values need the loader as it ran when T717 was logged, judge under
it and report the committed loader's values beside them.

The issue names surface-laptop-4 and Python 3.10; the coordinator assigned the Mac mini and
python3.14.
