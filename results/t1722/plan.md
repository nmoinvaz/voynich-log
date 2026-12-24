# T1722 plan: independent recount of T652 (F736)

Fixed before any count. Inputs read so far: results/t652/*.md and SHA256SUMS, results/t641/*.md
and SHA256SUMS, the T641 and T652 rows of tasks.csv, issue #1328, and (beyond the allowed list)
the F736 row of findings.csv. All pinned inputs under dl/ pass their SHA-256 sums.

## Procedure

Own pipeline, Python 3.14 standard library. Rebuild the 36 screened witnesses from the pinned
files with the region rules of t652/sources.md and t641/plan.md, the split filter, the pooled
interior vocabularies, the sorted-initial power screen (Random(641) per witness, 20 shuffles,
both habits planted), admission (power and at least 1,000 later lines), then the observed
opening counts with exact within-line expectation sum k/n and variance sum p(1-p).

Controls before any score: invented split lines, a synthetic planted habit (found >= 18/20),
synthetic shuffles (flagged <= 1/20). The power stage is written and pushed before the observed
stage. T632's ZL/IT tables are a control of T641's code, not a T652 value; they are not rebuilt.

## Deciding values and tolerances

| Deciding value | Target | Tolerance |
|---|---|---|
| Manuscripts screened | 36 | exact |
| Passed power | 28 | exact |
| Passed power but short | 7 | exact |
| Admitted (power and length) | 21 | exact |
| Admitted Latin | 5 | exact |
| Admitted later lines | 84,556 | exact |
| Witnesses / later lines, French | 2 / 6,838 | exact |
| German | 4 / 6,432 | exact |
| Latin | 5 / 7,358 | exact |
| Middle Dutch | 10 / 63,928 | exact |
| Later lines, each of 36 witnesses | t652.md | exact |
| Power pass and admit, each of 36 | candidates.md | same outcome |
| Each admitted later-line row: total, open | t652.md | exact |
| Same rows: expected, O/E, z | t652.md | last printed digit |
| Voynich-sized among admitted | 0 | exact |
| Letters meeting the shortage rule | 1 (P1 b, O/E .249) | exact, last digit |
| Largest excess | 1.669 (P1 l) | last digit |
| Shuffles flagged, each witness (of 20) | candidates.md | draw rule below, and gate <= 1 |
| Plants found, each witness (of 20) | candidates.md | draw rule below, and gate >= 18 |
| Call | unusual | same |

The issue writes the largest excess as 1.66. The report and F736 print 1.669, which rounds to
1.67. The recount is judged against 1.669; the issue's figure is listed as a slip.

Draw rule: |own - target| <= 4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit,
n = 20 each, with the pooled pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2) where a
share is 0 or 1. At 20/20 against 20/20 this is 3.9 draws plus 0.5. The draw count is checked
against the target's code once read.

Reported, not deciding: physical, first, marked, guessed, removed and empty counts; eligible
letters, chosen pair and its z; first-line rows; adjacent-line O/E; the raw inventory table.

## Unstated steps, verdict, abstain

Where a step is unstated, the blind pipeline states its own choice in unstated.csv. After the
blind push the reviewed code is read; its convention is adopted and numbers are judged under it.
supported: every deciding value matches and the gate outcomes and call follow. refuted: a
deciding value fails under the reviewed conventions, with a concrete case. undecided: an input
is missing or fails its checksum, or a check cannot run. Values that depend on set or dict
order are reported over PYTHONHASHSEED 0 to 4. Outputs must be byte-identical over two runs.
