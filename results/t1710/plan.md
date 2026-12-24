# T1710 · Independent recount of T693's last word by hand

Fixed before any count. Sources read before counting: results/t693 and results/t667
README.md and plan.md, and the T693 and T667 task rows. No t667, t693, t663 or t668 script was
opened, imported or run. Python 3 standard library only, one process.

## Question

Does the rule in T693's report, applied by a second runner, give T693's short last word by hand?
Deciding values (blind.csv): ZL B hands 2 and 3, plus the hypothesis' own values (ZL hand 1,
IT2a hands 2 and 3, GC2a hands 2 and 3).

## Rule rebuilt from the report

* Readings ZL3b-n, IT2a-n, GC2a-n (dl/ivtff). Page hand from ZL3b header `$H`, language A/B from `$L`.
  Hand 1 on A pages, hands 2, 3 and 5 on B pages, every reading mapped by page through ZL.
* Lines: text lines of paragraph type (locus code second character P). Eligible continuing line:
  at least four words, last word not a possible split, not paragraph-final. Paragraph-final lines
  kept apart.
* D = last length minus mean of the other lengths on the line, over the population SD of all word
  lengths on the hand's eligible continuing lines (fixed). Mean of D equally over lines.
* Null SD: exact, sqrt(sum_lines var_line / SD^2) / n_lines with var_line = (n sum x^2 - (sum x)^2)/(n-1)^2.
* Page bootstrap: 2,000 whole-page draws with replacement, Random(663) restarted per interval,
  95% endpoints by linear interpolation of sorted means ((n-1)p).
* Calibration: Random(663) restarted per sample, 200 draws, each draw shuffles every sorted line;
  standardized mean = mean D / null SD. Pooled over the 12 samples (2,400): mean and population variance;
  per text mean and mean x sqrt(200).
* Plants: first 20 of the 200 draws; last length minus 0.12 SD; detect = upper page endpoint (2,000
  page resamples, Random(663) per trial) < 0. Testable when at least 16 of 20.
* Decision (ZL B hands testable): shared if all testable intervals < 0 and at least two testable.

## Conventions the reports leave unstated (blind pass, my reading)

| Step | Blind convention |
|---|---|
| Hand-less B pages (f115r), fRos | omitted from hand rows |
| Word separators | `.` and `,` and drawing gaps |
| Glyph units | ZL, IT: cth ckh cph cfh ch sh count 1; other characters 1 each |
| GC characters | each character 1; `@NNN;` 1 |
| `[a:b]` | first alternative `a` |
| `{..}` | letters deleted |
| apostrophe | removed |
| `?` | counts 1 |
| Possible split | no rule applied (not stated) |
| Paragraph-final | line carrying the `<$>` paragraph-end marker (the `=P` code is too rare: 36 A lines against the 137 logged) |
| Pages with no eligible line | not resampled |
| Short line | fewer than four words |

A second pass takes the reviewed code's conventions after blind.csv is saved. Both are reported.

## Tolerances (written before counting)

| Quantity | Match rule |
|---|---|
| Line, page and token counts, word SD, null SD, mean D, mean/null SD, omitted lines | exact to last printed digit (mean D, SD: 5e-7) |
| Bootstrap endpoints (2,000 draws) | within 4 sqrt(2) x 0.0598 x s + 5e-7, s = (high-low)/3.92 of the target |
| Standardized shuffle mean per text (200 draws) | 4 x sqrt(2/200) + 5e-7 = 0.4 |
| Per-text variance of shuffles | 4 x sqrt(2) x sqrt(2/200) = 0.566 |
| Mean in SE (x sqrt 200) | 5.66 |
| Pooled mean (2,400 draws) | 4 x sqrt(2/2400) = 0.1155 (SE of mean 1/sqrt 2400 each) |
| Pooled variance | 4 x sqrt(2) x sqrt(2/2400) = 0.163 |
| Detections of 20 | within 4 sqrt(2 n pbar(1-pbar)) of the other with pbar = (a+b+1)/42 (pooled, n=20 each) plus 0.5; status (testable or not) also compared |
| Gate and decision outcomes | must follow: same testable set, same call |
| Hash seeds | no set or dict order enters; checked over PYTHONHASHSEED 0 to 4 |

## Deciding rows

ZL3b-B hands 2 and 3: lines, pages, word SD, null SD, mean D, interval, mean/null SD, power status,
decision. Hypothesis values: ZL3b-A hand 1; IT2a-B and GC2a-B hands 2 and 3 means. Hand 5, paragraph-final
lines and the remaining A rows are descriptive and do not decide.

## Verdict rule

supported if every deciding value matches and gate outcomes and call follow (under the reviewed
loader if only that reproduces); refuted if one fails, with the concrete case; undecided if a check
cannot run.

## Addendum after blind.csv (blind.csv sha256 5e8c1491...d24 saved first)

Unstated steps were then resolved by reading scripts/t663_lines.py, t659_final.py, t442_ivtff.py,
t442_load.py, t668_hands.py, t693_hands.py and t667_length.py. The recount scripts were rewritten from
that reading (scripts/t1710_recount.py). The blind script is kept as scripts/t1710_blind.py.

* Two loaders are scored: `{..}` letters kept (the committed loader) and deleted (the older one the task
  names). Both sets of checks are reported.
* Tolerance not in the table above, added before the second pass: Min-upper and Max-upper of the 20
  planted trials use the bootstrap endpoint rule with s from that row's interval. Paragraph-end rows use
  the same tolerances as continuing rows.
* Exploratory, chosen after seeing results: bootstrap seeds 1 to 4 instead of 663 (seed_N.md).
