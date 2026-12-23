# T1498 plan: independent recount of T119 (issue #1101)

Frozen before any count. Surface-laptop-4, Python 3.10.0 standard library, one process, below
normal priority. Solver at 73d38a1c (built per the standing rule; not used).

## Read so far
- results/t117_122.md section T119 (a table only), tasks.csv rows T106 and T119, findings.csv
  F102 and F116, the `##` heading lines of t117_122.md, and the issue.
- The report does not say how verses are cut or which files are used, so I printed only the top
  docstring of scripts/t117_122.py. It says neither.
- scripts/t117_122.py and scripts/t106_verse.py stay closed until the blind counts are pushed.

## Blind pass (my own choices)
- Files: dl/bible/{Latin,Italian,German,Finnish,Vietnamese}.xml.
- A verse is one `<seg>`; NFC, lowercase, words are runs of letters and combining marks.
- Lines: verses of 3 to 15 words, the first 4,000 in file order.
- Coupling: mutual information of (last letter of a word, first letter of the next), minus its
  mean over shuffles. Within = pairs inside a line, across = last word of a line with first word
  of the next. Kept = across excess / within excess.
- Last info: excess of I(last letter; word ends its line) over shuffles of words within the
  file, divided by the entropy of the ends-line flag. First info is the mirror.
- Cut control: the same words in the same order, cut every 8 words.

## Judged pass
After the push, read the two scripts and adopt every convention the report leaves unstated.
Each goes in the unstated-steps table. The judged numbers are those under the reviewed
conventions. Scripts are written fresh, not imported.

## Tolerances
- Counts (verses): exact.
- A value without draws: equal at its last printed digit (whole percent for kept, 0.1 point for
  information).
- A draw-based value: |target - own| <= 4*sqrt(SE_target^2 + SE_own^2) + half the last printed
  digit (0.5 point for kept, 0.05 point for information). SE uses the draw count the target's
  code runs. For a p or share at 0, 1 or 1/(draws+1), the pooled form in the issue applies.
- If a value depends on set or dict order: hash seeds 0 to 4, judged by the spread.
- If the logged values reproduce only under an older loader, judge under it and report the
  committed loader's values beside them.

## Deciding rows
- Verse count, kept, last info and 8-word-cut kept for each of the five languages (20 rows).
- The call: kept <= 50% and last info >= 1.0% in 4 of 5 (supports), kept >= 80% in 4 of 5
  (refutes), else undecided. Logged: undecided, only Latin and Finnish pass both.
- First info (5 rows) is checked and reported but does not decide: neither the hypothesis nor
  F116 quotes it.

## Verdict
supported if every deciding row matches and the call follows; refuted if one fails, with the
concrete case; undecided if a check cannot run.
