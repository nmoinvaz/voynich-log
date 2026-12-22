# T783 · The notes are stable, but one pair lacks literal support

[Issue 386](https://github.com/nmoinvaz/voynich-log/issues/386) · [Plan and amendment](plan.md) · [Tables](tables.md) · [Flags](flags.csv)

**No edition crossed the 5% change rule.** No matched star changed
class. Every scored plant pair retains the same endpoint assignments
back to 1b, the earliest cached ZL edition. This comparison tests
editorial stability. It cannot validate a botanical identification.

| ZL edition | Point units lost / 214 | Dot units lost / 191 | Scored pairs changed or lost / 14 |
|---|---:|---:|---:|
| 1b | 5 | 5 | 0 |
| 1c | 4 | 4 | 0 |
| 1r | 4 | 4 | 0 |
| 2b | 0 | 0 | 0 |
| 3a | 0 | 0 | 0 |
| 3b | 0 | 0 | 0 |

## What changed

The same missing paragraph keys affect both star comparisons. The
assignment at f107r.34 first matches in 1c. Those at f105r.11,
f112r.42, f112v.45 and f114v.8 first match in 2b. These dates refer
to the aligned entry. A different boundary or locus number could also
delay a match. Extra older units are outside the reference set.

The [star matrix](stars.csv) gives the first record, the first current
class and every edition's value per locus. The [notes](star_notes.csv)
show eligibility and normalized wording for each comparison.

## What the plant notes support

T782's spacing rule kept 14 pairs in nine groups from 18 candidates
in ten groups. This corrects the original issue denominator. The
[plant matrix](pairs.csv) keeps the nearby pairs visible. The
[endpoint notes](plant_notes.csv) preserve wording and alternatives.

| Page | Wording relevant to the arum group |
|---|---|
| f27r | Asarium Europeum |
| f28r | Arum or Arisarum |
| f42r | Tropical Arum sagittarium |

In **every** edition the scored pair f27r–f42r lacks a literal Arum
match. That is one of the two scored arum pairs. The nearby pair
f27r–f28r has the same issue. The other scored pair, f28r–f42r,
has the word at both ends, with an alternative at f28r. T782 reports
that this group carries most of its excess. This audit leaves the
effect of changing the group unmeasured.

## Checks and sources

The [first check](gate.csv) failed because a star can appear before
the previous paragraph's last line. A second comment can supersede
it. The approved reconstruction from end marks recovered all 233
reference keys and comments exactly. The [alignment log](alignment.csv)
lists intervening loci and unused comments. The original pair-table
reader also encountered two post hoc headings. Selecting the spacing
heading explicitly restored the archived candidate count.

[Sources](sources.csv) gives URLs, file dates where available, cache
dates and verified hashes from T748 and T442. The latter copied ZL3b
and IT2a from the archive. The seven other IVTFF files have neither
record type in their header comments or inline notes. Their
[coverage losses](coverage.csv) cannot corroborate or contradict ZL.
The editions share editorial history.

From the worktree root with DATA set to the ignored dl directory,
use the project Python environment.

```sh
nice -n 10 python3 -I -B scripts/t783_comments.py "$DATA"
```

The only T781 functions called read the comments and apply the fixed
unit rules. T782 contributes the archived table. Neither study ran.
Appending `ambiguous`, `literal`, `threshold` or `alignment` triggers
the corresponding deliberate failure.
