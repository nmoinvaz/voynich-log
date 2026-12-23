# T1586 plan: recount of T140 (Psalm verses as lines)

Written before any count of coupling or information. Only verse and length counts had been taken.

## Sources read before the counts

Issue #1189, results/t138_141.md, results/t117_122.md, the T140 and T119 rows, F138 and F116,
and the one-line docstrings of t138_141.py, t117_122.py and vx.py.

## Parse (blind pass)

- Latin: `dl/bible/Latin.xml`; Hebrew: `dl/bible/Hebrew.xml`. Each `seg` with id `b.PSA.*`, in file
  order, is one line.
- A word is a maximal run of letters after NFD with combining marks dropped, lowercased.
- Verses of 3 to 25 words are kept. The report gives 2,510 and 2,460 verses but no length rule.
  This rule gives both counts. It was chosen from them, so those two rows are not blind.
- `dl/oshb` Hebrew gives 2,527 verses and cannot give 2,460. It is reported beside, not judged.

## Measures (blind pass)

- Coupling: mutual information between the last letter of a word and the first letter of the next,
  minus its mean over 200 shuffles of the second letters among the pairs.
- Within pairs are adjacent words in a line. Across pairs are the last word of a line and the first
  word of the next, over all consecutive kept lines.
- Kept across lines: across excess over within excess.
- Last info: mutual information between a word's last letter and "is last in its line", over the
  entropy of that flag, minus the mean over 200 shuffles of the flag. First info: the same with the
  first letter and "is first".
- Cuts: the same words in order, cut into lines of 8, a short tail dropped. The report's last column
  is their kept share.
- Seed 1586.

## Adopted pass

Where the reviewed code, read after the blind pass is pushed, differs, its convention is taken,
listed in unstated.csv, and judged. Its loader and draw counts are used.

## Tolerances

- Verse counts: exact.
- First info, last info, kept and cuts kept: within 4*sqrt(SE_target^2 + SE_own^2) plus half the last
  printed digit (0.05 point for infos, 0.5 point for kept shares). SE_own is the Monte Carlo error of
  my value from its shuffle draws. SE_target is that error scaled to the target's draw count. A value
  the target's code computes without draws has SE 0 and must match to its last digit.
- Values that depend on set order are run with hash seeds 0 to 4 and judged by the spread.

## Deciding rows

For Latin and Hebrew: verses, first info, last info, kept, cuts kept (10 rows). Then the gates
(kept <= 30% in either; last info >= 1.0% in either; kept >= 60% in both) and the call.

## Decision rule

Song-like if kept <= 30% and last info >= 1.0% in either language; not song-like if kept >= 60% in
both; else undecided. The recount is supported if every deciding value matches and the gates and the
call follow, refuted if one fails, undecided if a check cannot run.
