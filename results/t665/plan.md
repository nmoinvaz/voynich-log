# T665 · Directed opening pairs in ordinary prose (#274)

## Hypothesis

A prose scribe copying from an exemplar breaks a line where the margin falls. The first
letter of the next line is then the first letter of whatever word comes next. It should
not depend on the first letter of the line above. If that holds, T658's seven replicated
pairs mark the Voynich scribe out. If real manuscripts also show many directed pairs, for
example through formulas that recur at line starts, the Voynich pairs are ordinary.

Falsifying outcomes are both possible. A powered manuscript can show seven or more excess
pairs, or none can reach three.

## Frozen procedure

This commit precedes every manuscript count. A second commit will append the power gate
and null control results, and the list of manuscripts that pass, before any observed pair.

**Units.** T652's 21 qualifying manuscripts, read through T652's loader unchanged.
`scripts/t665_load.py` runs `t652_power.screen`, requires its output to equal
`results/t652/candidates.md` byte for byte and takes the admitted blocks. A paragraph is a
T652 text block. Its line openings are the first letters of each kept line, as in T652's
adjacent-line comparison. Lines that lost their first token to the split filter open with
the next token. Lines that became empty are absent. Mid-block lines starting with ¶ stay in
their block, as in T652. The first, second and last line of each block stay fixed. The
loader writes only opening strings, to a cache outside the repository. For the gate it
sorts the middle openings of every block with more than four lines before writing.

**Classes.** The 11 most common opening letters of the manuscript plus other. Rank by
count over all kept lines, ties by code point. The ranking uses only the multiset of
openings. Other is coded X, so manuscript letters keep their own labels.

**Test.** Import from `scripts/t658_pairs.py` and `scripts/t658_screen.py` unchanged:
`means`, `profile`, `count`, `tests`, `audit_hits`, `filter_hits`, `power`, `measure` and
the fixtures in `check`. Eligible pairs are ordered pairs of different classes with exact
expected count at least 5, from the blinded blocks. The exact forward distribution, both
inclusive tails, the doubled smaller tail capped at one and BH at .05 run over all eligible
pairs of one manuscript. Within it, a passing deficit is displaced when a passing excess
in the same row or column has a strictly smaller raw two-sided p. Excesses are never
displaced. The count for the decision is the number of passing excesses. Deficits are
reported raw and after displacement, outside the decision.

## Controls

1. **T658 through this path.** Run T658's fixtures. Load ZL3b, GC2a and IT2a, recompute
   the eligibility list, the q above ch baselines (63/23 in ZL, 62/25 in GC) and the full
   ZL3b, GC2a, IT2a and replication tables through the imported functions. Require the
   output to equal `results/t658/tables.md` from its ZL3b section to the end, including
   seven replicated pairs. The power column of that table is read from the T658 record
   rather than rerun. If this fails, stop and report before any manuscript gate.
2. **Null shuffles, per manuscript.** Random(665), twenty within-block shuffles of the
   middle openings of the blinded blocks. A manuscript passes if at least 18 give no BH
   call. Each draw also runs T658's integer cross-check of the BH cutoff.
3. **Power gate, per manuscript.** T658's `power` unchanged on the blinded blocks:
   Random(658), each eligible pair planted alone at 1.70 times its exact mean, rounded
   half up, twenty draws, BH over the whole list, detection only in the planted direction.
   Unreachable targets count zero. A manuscript passes if at least 16 pairs reach 16/20.

A manuscript failing control 2 or 3 is reported with its numbers and set aside. Its
observed pairs are not counted.

## Decision

Only manuscripts passing both gates are scored. **Ordinary-like** if at least 25% of them
have at least 7 excess pairs after the amendment. **Unusual** if none has 3 or more.
Otherwise **mixed**. If no manuscript passes the gates, the result is untestable. If
control 1 fails, the result is control-failed and no manuscript is scored.

## Limits fixed in advance

- The threshold of seven comes from T658's replication across ZL3b and GC2a. ZL3b alone
  has ten passing excesses in T658's table. A single prose transcription has no second
  reading, so its count is compared with seven, as the issue fixes.
- A larger manuscript has more power. Several Herne witnesses exceed 5,000 lines, against
  4,023 lines in 712 ZL3b paragraphs. Small effects can pass there. Ratios of observed to
  expected are reported beside each count, outside the decision.
- Blocks differ by source: TEI pages for Berlin, PAGE regions for Vienna and Paris, ALTO
  main-zone blocks for CREMMA and Liber, paragraph regions for Herne. Several Herne
  witnesses share works or scribes. Each manuscript gets one vote.
- Topic or language shifts inside a block, lists and formulas make neighboring openings
  depend on position. That would give pair excesses without any line-to-line rule. This
  test does not separate those mechanisms. It only measures whether ordinary prose shows
  such pairs at all.
- Classes differ between scripts. Letters are not Voynich glyph classes, and the
  comparison is of counts of directed pairs, not of particular pairs.

## Gate results

Appended after the gates ran on shuffles and before any observed pair was counted.
Clean counts unplanted shuffles without a BH call. Powered counts pairs detected in
at least 16 of 20 single plants. Per-manuscript tables are in [gate](gate/).

| ID | Language | Blocks | Lines | Eligible | Clean | Powered | Gate |
|---|---|---:|---:|---:|---:|---:|---|
| F1 | French | 131 | 5951 | 132 | 20/20 | 96 | pass |
| B2 | French | 20 | 1039 | 75 | 19/20 | 2 | set aside |
| B3 | Latin | 37 | 1735 | 105 | 19/20 | 13 | set aside |
| V06 | Latin | 70 | 1464 | 94 | 20/20 | 14 | set aside |
| VA | Latin | 32 | 1189 | 80 | 19/20 | 11 | set aside |
| VC | Latin | 57 | 1573 | 116 | 19/20 | 13 | set aside |
| D1 | German | 21 | 1544 | 86 | 20/20 | 11 | set aside |
| D2 | German | 27 | 1368 | 82 | 20/20 | 9 | set aside |
| D3 | German | 36 | 2252 | 114 | 19/20 | 27 | pass |
| D4 | German | 26 | 1382 | 87 | 19/20 | 12 | set aside |
| P1 | Latin | 30 | 1652 | 87 | 19/20 | 15 | set aside |
| H1 | Middle Dutch | 244 | 11626 | 132 | 20/20 | 115 | pass |
| H2 | Middle Dutch | 62 | 1403 | 90 | 20/20 | 11 | set aside |
| H3 | Middle Dutch | 152 | 2912 | 127 | 19/20 | 37 | pass |
| H4 | Middle Dutch | 283 | 6722 | 132 | 19/20 | 83 | pass |
| H5 | Middle Dutch | 186 | 5773 | 132 | 19/20 | 78 | pass |
| H7 | Middle Dutch | 454 | 9982 | 132 | 19/20 | 116 | pass |
| H9 | Middle Dutch | 88 | 1669 | 88 | 20/20 | 13 | set aside |
| H11 | Middle Dutch | 240 | 5445 | 132 | 20/20 | 67 | pass |
| H12 | Middle Dutch | 613 | 10076 | 132 | 20/20 | 101 | pass |
| H13 | Middle Dutch | 367 | 11165 | 132 | 20/20 | 116 | pass |

Passing manuscripts: F1, D3, H1, H3, H4, H5, H7, H11, H12, H13.
