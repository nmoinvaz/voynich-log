# T583 plan: where T535's interior y comes from

Issue #199. Written before any script ran. Descriptive, no verdict.

## Question

T573 (F654) found 6 to 8 times the Voynich's interior y in T535 B. Interior = a `y` that is neither the first nor
the last character of a written word (the T573 definition, on characters). Which step of the cipher scribe's
physical process puts it there?

The scribe has tables on the desk, one per quire. A plaintext letter is written as one table spelling. A pair of
letters is written as a prefix spelling followed by a suffix spelling, run together as one word. With chance f
(.08) the scribe also does not lift the pen between two plaintext units, so the next unit's spelling is run on to
the same word (a run-together join).

## Hypothesis (from the issue)

Most of T535's interior y comes from a few table spellings that end in y and are followed by another spelling
inside one written word (prefix ending in y, then its suffix), not from run-together joins. And unlike the
Voynich, T535's y-initial words do not favor line starts.

## What would favor it over the strongest alternative

Strongest alternative: the excess comes from run-together joins (f = .08) of units whose spelling ends in y, or
from y inside long table entries.
- Favors the hypothesis: the pair-seam label holds the largest share of interior y, the join label a small one,
  and the ten top spellings are mostly prefix entries ending in y.
- Favors the alternative: join (or inside-entry) holds the largest share.
- Refutes the first clause: the pair seam holds less than the join and inside-entry labels together... stated as a
  descriptive check only; the task fixes no numeric bar.

## Rule (fixed before running)

1. Regenerate T535 B seeds 610-614 with `t535_combined_edge.generate`, unchanged, and record for every plaintext
   unit the spelling written (units from the hook on `F.place`; the table entries are matched against the tables
   on the desk when the unit is written). Control: lines and layout equal `results/t535/B_seed61N.*` byte for byte.
   If not, stop and report; nothing is scored.
2. Map each written word to its units (a fused word holds two or more consecutive units). Control: the units tile
   every written word exactly, and the units used equal the units consumed.
3. For every interior y, assign one origin, in this order:
   a. join: the y is the last character of a unit's spelling and the written word continues with the next unit;
   b. seam: the y is the last character of a pair's prefix entry and its suffix entry follows;
   c. other: the y lies inside a single table entry (reported as unigram / prefix / suffix, and as inside a fused
      word or not). This includes a y that is the first character of a suffix entry or of a fused-on unit.
   Control: join + seam + other = interior y total, per seed, and the total equals the count made from the stored
   `.lines.jsonl` independently.
4. List the ten table spellings (entry kind and glyph string) with most interior y, pooled over the five seeds,
   with the count and the share of interior y. The attributed entry is the one holding the y, except for the
   join and the seam, where it is the entry ending in y.
5. Report the share of y-initial words (word's first character is y; also with length 2 or more) that are the
   first word of a line: T535 B (five seeds), T535 A (stored, seeds 610-614), Voynich B and A (ZL3b via
   `scorecard.structure`, as T573). Also the share of all words that open a line, as the baseline.

Anything beyond this (the share by quire, by letter code, the fused-word split of "other") is exploratory.

## Abstain

If the seam match leaves more than 1% of pair units without an exact entry decomposition, label that share
"unmatched" and report it. Verdict wording: favored, refuted or undecided on the two clauses separately; there is
no numeric bar, so the report states the numbers and what each alternative predicts.

## Clarification (added after the first run; the counts are unaffected)

The refute line above was left unfinished. The reading used in the report: the first clause (interior y comes from a
spelling ending in y followed by another spelling, not from joins) is favored if the seam share exceeds the join
share, refuted if the join share exceeds the seam share. The second clause (T535's y-initial words do not favor line
starts) is favored if their line-start share is at or below the share of all words that open a line, refuted if
above. The matcher also had to allow the scribe's last-glyph change (chance m .25, `t466_unfitted.Modifying`),
found when 5.5% of pair units did not match a table entry; after that all pair units match exactly one entry.
