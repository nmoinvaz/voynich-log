# T837 plan (written before any parse or count)

## Hypothesis
Every number STRUCTURE.md quotes in a sentence that names a finding id matches that finding's
row in findings.csv (fields `finding`, `key_numbers`, `controls`, `caveats`) in at least 95% of cases.

## Strongest alternative
STRUCTURE.md cites mostly task ids (T-numbers) and carries numbers from result files and
later corrections, so many quoted numbers sit in `results/` or in rows the sentence does not
name. Under this view the F-id sits beside numbers it does not hold, and the match rate falls
below 95%.

## What favors the hypothesis
Matches at 95% or more of numbers and zero conflicts, with the hand check agreeing with the parser.

## What refutes it
Matches under 95%, or any conflict (a cited row gives a different value for the same quantity).
Both conditions are in the fixed rule. The hand check cannot rescue a failed parser rate
by itself; it only tests whether the parser's classes are right.

## Unit and parsing (fixed now)
- STRUCTURE.md is split into sentences (split at `. ` followed by an uppercase letter, backtick,
  bracket or digit; table rows and list lines are their own units). Line number is the file line.
- Primary scope: sentences that name at least one F-id. T-ids are not finding ids and do not
  put a sentence in scope. F-ranges (`F398–F401`) expand to every id between the endpoints.
  A sentence naming several ids is matched against the union of all their rows.
- Number: integer, decimal (leading dot allowed), thousands comma, percent, signed (`−`, or
  ascii `-` before a digit or dot at a token start), `x`/`×` suffix. A range `a–b` gives two numbers.
- Not counted: ids (T/F numbers), names with digits (IT2a, GC2a, ZL3b, m6, 10c, f103, f82v.44),
  years 1400–2030 written without comma or decimal, label lists after hand(s)/item(s)/step(s)/
  quire(s)/line(s)/row(s)/layer(s)/round/model/phase/words N–N, and spelled-out numbers
  (three, a sixth). These are parser limits and are stated in the README.
- Row numbers come from the four fields with the same tokenizer (labels not masked, ids masked).
- Match test, in this order: (1) exact within half a unit of the digits shown by STRUCTURE.md;
  (2) same after a percent/fraction swap (.62 vs 62%); (3) row value rounds to the quoted value
  or the quoted value rounds to the row's coarser digits (flagged `coarse`); (4) same magnitude
  with opposite sign (flagged `sign`, counted as match, listed separately); (5) truncation
  instead of rounding (flagged `trunc`, counted as match).
- Class `absent`: no row number passes. Class `conflict`: absent, and a cited row holds a number
  with the same quantity (same unit word such as z, O/E, bits, %, p, D, x, SE and at least one shared
  content word within 4 tokens) but a different value. The script lists conflict candidates.
  Every candidate is read by hand against the row and kept or dropped, with a reason, in `conflicts.csv`.
  Candidates dropped by hand become `absent`.

## Decision rule
supported: matches / numbers >= 0.95 and zero confirmed conflicts. refuted otherwise.
Report every absent and conflict case with STRUCTURE.md line and finding id.

## Hand check
30 numbers drawn with `random.Random(837).sample` from numbers.csv rows in file order. I read
each against the cited rows and write my own class; agreement with the parser is reported.
The sample is drawn after numbers.csv is final and before I look at the 30.

## Exploratory (labeled as such, not part of the verdict)
1. Widened rows: a number also counts as matched if it is in a row whose `task_id` is a T-id
   named in the same sentence. Shows how much of the gap is T-id versus F-id citing.
2. Share of sentences with numbers that name no F-id (out of scope).
3. Match rate by STRUCTURE.md section.

## Controls
- Positive: a synthetic sentence quoting a number copied from a known row must class match; a
  negative control with a changed number (value +37%) must class absent or conflict. The script runs these
  on 20 random rows first and prints the result; failure stops the audit.
- Nothing in STRUCTURE.md, findings.csv or other files is edited. No score, gate or solver is run.

## Amendment 1 (after the first run; the run is kept below, the rule is unchanged)
First run counted ISO dates in changelog lines ("2026-12-20:") as numbers: 689 of 926 matched
(74.4%), 229 absent, 8 conflict candidates, with 12, 20, 21 and 22 as spurious tokens.
Dates are not findings numbers, so the parser now masks `YYYY-MM-DD` like years. This is a
parser bug fix, not a change to the decision rule, and was found by reading the absent list.
Further parser artifacts found by reading absents are listed in README.md and counted both ways.

## Amendment 2 (after reading the 44 non-matches of the second run; rule unchanged)
Parser artifacts found: years such as `1443,` followed by a comma and years before 1400 were
counted as numbers (Old Permic 1372, Hangul 1443); a percent range `7-13%` or `77 to 84%`
gave the first end no percent mark, so `7` and `77` missed `.073` and `.77`. The parser now masks
years 1200-2030 not followed by `,digit` and passes a percent mark back along `a-b%` and `a to b%`.
Second run before these fixes: 612 of 656 matched (93.3%), 36 absent, 8 conflict candidates.
Adjudication of all non-matches by hand is in `adjudication.csv`. Paraphrases that sit inside a
cited range ("near 25%" against "23-27%") stay absent under the strict rule and are listed as
consistent-by-range in the README (exploratory).
