# T1594 · Recount of T654: supported

T654 reproduces. On the excluded lines the three readings agree on the first word's initial in 1,873
of 1,905 and on the last word's in 1,476, a gap of +20.840 points (95% interval +18.716 to +23.029),
undecided by rule. All 46 deciding checks pass. One of the 168 other checks fails, a rounding slip
in the report.

[Plan](plan.md) · [All checks](checks.csv) · [Convention toggles](toggles.csv) · [Spreads](spreads.json)

## Acceptance

| Deciding value | Logged | Recount | Verdict |
|---|---:|---:|---|
| Excluded lines / with readable ends | 2,148 / 1,905 | 2,148 / 1,905 | pass |
| Pages / single-word lines | 195 / 20 | 195 / 20 | pass |
| First-word agreement | 1,873 (98.320%) | 1,873 (98.320%) | pass |
| Last-word agreement | 1,476 (77.480%) | 1,476 (77.480%) | pass |
| Gap in points | +20.840 | +20.840 | pass |
| Interval low (tolerance 0.336) | +18.716 | +18.716 | pass |
| Interval high (tolerance 0.312) | +23.029 | +23.029 | pass |
| Call | undecided | undecided | pass |

| Gate | Logged | Recount | Verdict |
|---|---:|---:|---|
| T653 included lines | 1,876 | 1,876 | pass |
| ZL against itself, both ends | 3,912 / 3,912 | 3,912 / 3,912 | pass |
| Opening control, drops of 4 points or more | 20/20 | 20/20 | pass |
| All-position control, gap under 2 points | 20/20 | 20/20 | pass |
| Included first-minus-last gap | positive, 1,782 lines | +0.898, 1,782 lines | pass |

| Control extreme, not deciding | Logged | Recount |
|---|---:|---:|
| Opening, min / max | -5.010 / -4.959 | -5.010 / -4.959 |
| All positions, min / max | -1.022 / +0.844 | -1.022 / +0.844 |

The coverage table, the other eight gap rows, the six unanimous-opening shares and the six gap-mark
lines also match.

## The failing check

`results/t654/README.md:29` gives the unequal-count gap as +20.96. The value is 395/1,885 =
20.9549, which rounds to +20.95. `tables.md` has +20.955 and is right. The T654 replay (#808) found
the same slip. It changes nothing.

## Unstated steps

Each was taken from the reviewed code. The last two columns flip that one choice and count the logged
values that move, then the deciding checks that fail.

| Step | Convention used | Flipped to | Moved | Deciding failed |
|---|---|---|---:|---:|
| Pages read | `f<n>r/v` only, so no fRos | all pages | 21 | 6 |
| `<~>` in the alignment reader | splits words | joins | 89 | 23 |
| `<~>` in the T632 reader | joins | splits | 4 | 0 |
| Spaces inside a locus | removed | split words | 0 | 0 |
| `{...}` braces | letters kept | letters deleted | 160 | 27 |
| `,` | splits words | joins | 172 | 38 |
| T632 paragraph start | `<%>` or `@`, kept on readable lines | `<%>` or new page | 0 | 0 |
| T632 line opening | first readable word | position 1 | 6 | 0 |
| Bootstrap page order | ZL file order | name order | 22 | 0 |
| Bootstrap draw | `choices(range(n), k=n)` | `randrange` | 22 | 0 |
| Replacement glyph | `choice` over every opening but the old | weighted `choices` | 1 | 0 |
| Replacement mix | openings of the control lines | first readable of every line | 2 | 0 |
| Control trial order | opening then all, per trial | two blocks | 3 | 0 |

Also from the code and not toggled: readable is `[a-z]+` after conversion; GC is converted per
character or `@nnn;` with the stored pooled table, unmapped units as `?`; sample size is
`(n + 10) // 20`; percentiles are linear.

## Loader

One set of values. The committed `t442_ivtff.py` has not changed since before T654 was logged, and it
already keeps brace letters.

## How independent

- The [first pass](blind/recount.json) was pushed (d61728fe) before `t654_endpoints.py`,
  `t653_agreement.py` or their imports were opened. All counts, shares and interval bounds matched.
  Its all-position control maximum was +0.997 against +0.844, inside tolerance.
- The first pass was **not** blind to T653's and T632's conventions. It used my handover notes from
  the recounts of T653 (T1340), T632 (T1256) and T637 (T1197), which were fitted from that code. The
  bootstrap page order and draw call are among them, so the exact interval match is fitted.
- Read beyond the listed sources before the first pass: `results/t442/sources.md`, the T637 plan and
  report, the pooled table in `results/t442/t442b_tables.json`, the T796 row and finding, and closing
  comments on #263, #435, #808 and #943.
- Earlier sessions read coords.py, fold.py and the T405, T119, T056, T560 and T387 code. None is in
  [T654's import chain](../../scripts/t1594_imports.py).
- No reviewed script and no earlier recount script is imported or was run.

## Reproduction

Python 3.10.0 standard library, one process, below-normal priority. From the repo root:

```sh
sh scripts/t1594_run.sh ../../voynich-log/dl/ivtff <scratch-dir>
```

Exit 0. The second run is byte-identical, and `recount.json` is identical under hash seeds 0 to 4
([log](run.log)). A planted error of one first-word hit and one point on the low bound fails the
comparison.

## Recommended tasks

- None.
