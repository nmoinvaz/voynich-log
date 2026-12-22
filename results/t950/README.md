# T950 · Takahashi's two releases

**Supported on fully readable running lines.** All comparable lines
agree in case-folded letters. Every interior word break also agrees
on those lines. The [registered coverage minimum](plan.md) was 95%.

| Shared P keys | Plain pairs | Coverage | Letter differences | Equal letters with moved cuts |
|---:|---:|---:|---:|---:|
| 4,118 | 4,051 | 98.37% | 0 | 0 |

[The census](census.csv) includes all numeric P records read by T442,
across all page and P subtypes it accepts. Matching used page and line
number without realignment. There were no unmatched keys or empty
streams. Token counts had no role in eligibility.

## What the unreadable marks explain

| Comparison | Equal token counts | Unequal token counts | Total |
|---|---:|---:|---:|
| Plain, same letters and cuts | 4,051 | 0 | 4,051 |
| IT marks each replaced by one letter | 0 | 0 | 0 |
| IT marks match only with deletions allowed | 62 | 5 | 67 |
| Unresolved | 0 | 0 | 0 |

Every [exception](exceptions.csv) has question marks in IT2a and a
plain VT0e stream. The optional match consumes zero or one letter
per mark, preserving all other letters in order. On **each** of
these lines the length difference equals the number of marks. Thus
only deleting all 129 marks can recover VT0e's letters under this
rule. VT0e supplies no replacement letters for these marks.

The [length breakdown](lengths.csv) is descriptive, added after
scoring. The original census, exceptions, summary and call remained
byte-identical. All five lines omitted from T442a's equal-count word
comparison are in this group. IT2a has one more token on each.

A possible follow-up is to remove question marks within each IT2a
token, drop tokens left empty and compare the resulting token lists
with VT0e on those marked lines. Lengths alone cannot establish where
the word breaks fall. That comparison remains unrun.

## Scope and replay

This checks the archive's VT0e-n note in
`voynich_20261028/data/000_README.txt` for native running text under
T442's parser. Case, separator kinds, paragraph marks, non-P text
and loci outside its numeric page pattern are outside the claim.
The comparison establishes neither accuracy against the manuscript
nor independent readings.

The [gate](gate.csv) at 6cbbea09 checked [both inventories](inventory.csv)
and file digests against T442, reproduced [T442a](../t442/t442a_survey.md)
and passed the fixtures before the [split](summary.csv). The deliberate
deletion failed at case and gap identity. The score also checks cut
identity by comparing space-separated words and checks the optional
matches with an anchored regular expression. These checks share the
T442 tokens. Both stages verified byte for byte.

Run from the branch root with the cached sources. Omit `--verify`
to regenerate the selected stage. The score always verifies the gate.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t950_gate.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t950_score.py "$DATA" --verify
```

This deliberate mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t950_gate.py "$DATA" --mutate=drop
```
