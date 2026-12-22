# T939 · Do more P lines fall on rectos or versos?

[Issue 542](https://github.com/nmoinvaz/voynich-log/issues/542), base e4333d63.
Use T787.load unchanged on dl/ivtff ZL3b-n and IT2a-n. Count P records,
including lines outside marked paragraphs. Keep ordinary leaves matching
f[0-9]+r with a corresponding v. Exclude f101 as in T741. Require a P line
on both faces, identical nonempty Q, B, H, L, I within each leaf, H 1–5 and
L A or B. Use all quires. Group one or two eligible leaves per (Q,B) sheet.
Sum P lines on each side separately. A sheet contributes one vote, regardless
of the number of eligible leaves. Record ties and omit them from the test.

## Controls before direction

Reproduce T787's original ZL totals with its original sample, then verify
the pilot hashes below. Hash the UTF-8 repr of sorted tuples of sheet key,
leaf IDs in lexical order and the unordered (ascending) pair of totals.

| Reading | Leaves | Sheets | Untied | SHA256 |
|---|---:|---:|---:|---|
| ZL3b | 81 | 46 | 39 | e8d1727a7d7a9b858aa95b0b989ed3453e395147b54c5f26d3d93f932d6705ef |
| IT2a | 81 | 46 | 39 | 42cf8c82b429ef77f7f1e185c539e13ae85f8b1a2ce032a3d9eda60ae689460a |

Exhaust joint flips of toy sheets, including a tie and leaves favoring opposite
sides. A swapped face must fail. Use Random(939) once, ZL then IT, each with
200 draws at equal odds, then 200 at 4:1 favoring recto, then 200 at 4:1
favoring verso. Randomly assign each untied sheet's larger total to a side
using those odds. The exact null call rate must be ≤.05, both correct-direction
powers ≥.80. Require at most 16 null calls and at least 160 calls in the
planted direction per plant and reading. Any miss means control-failed.
Commit this gate before counting any actual signs.

## Decision

Flip all faces on one sheet together, independently across sheets. Under
equal odds the count X of recto wins on n untied sheets is Binomial(n, 1/2).
Use the inclusive doubled smaller tail capped at one. Supported in either
direction if p ≤ .05 in ZL3b. Otherwise refuted at the gated strength.
IT2a is a sensitivity check because both files describe the same layout.
The measurement is line count. Matching illustration type does not hold
the area of drawings fixed.
