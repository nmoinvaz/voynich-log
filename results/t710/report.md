## T710: does the pair end a paragraph on a long word when paragraphs end with the plaintext's verses?

**Verdict: partial, and the route the hypothesis names does not work in this cipher.** Closing at verse ends lifts
median paragraph-final D from +.093 to +.189 in A and from -.119 to -.038 in B, short of +.23 and +.13. Places drawn
with no regard to the text give +.133 and -.039.

![Paragraph-final D](t710.svg)

### Paragraph-final D

| Section | Voynich ZL | As T595 | Verse ends | Shuffled places | Bar | Plain Latin, verse ends, section | whole Bible |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | +.465 | +.093 | +.189 | +.133 | +.23 | +.287 | +.255 |
| B | +.265 | -.119 | -.038 | -.039 | +.13 | +.166 | +.260 |

Cipher figures are medians of seeds 980-984. Per seed:

| Section | Arm | 980 | 981 | 982 | 983 | 984 |
|---|---|---:|---:|---:|---:|---:|
| A | verse ends | +.109 | +.190 | +.194 | +.167 | +.189 |
| A | shuffled places | +.193 | -.044 | +.064 | +.133 | +.200 |
| B | verse ends | +.030 | -.039 | +.026 | -.059 | -.038 |
| B | shuffled places | -.039 | +.001 | -.120 | -.035 | -.041 |

"Shuffled places" was added after arm b was read, and takes no part in the verdict. It closes at places drawn by
putting the verses' letter counts in a random order.

### Why it rises a little

A close falls on the unit that holds a given letter. A two-letter unit holds twice the letters, so it is picked more
often than its share of units. Its word is longer.

| Share of units that hold two letters | A | B |
|---|---:|---:|
| all units used, arm b | 53% | 53% |
| last unit at T595's closes | 54% | 52% |
| last unit at verse ends | 70% | 70% |
| last unit at shuffled places | 71% | 69% |

In B the verse ends and the shuffled places give the same median. In A they differ by +.056, inside the spread of the
shuffled seeds. Nothing here says the verses' words add to it.

### The plaintext has the trait, the cipher does not carry it

| Latin words | Verse-final, mean letters | Other words | Difference |
|---|---:|---:|---:|
| whole Bible | 6.26 | 5.31 | +0.96 |
| the letters the cipher reads | 5.63 | 5.22 | +0.42 |

Chapter-final words are longer too (+0.64 and +0.97). Poured into the Voynich's lines, the plain Bible gives positive
paragraph-final D at verse and at chapter ends in both sections ([tables](tables.md)). A cipher word holds one or two
letters, whatever word they came from.

T667's line rules were made for manuscripts and drop many poured lines. With no line rule the verse-end pour gives
+.213 and +.103 on the section's amount, +.230 and +.238 on the whole Bible.

### Traits

| Section | Kept at verse ends | Lost | Neither |
|---|---:|---|---|
| A | 9 of 12 | R (.069 to .063), near-repeat (.324 to .379), halves (.237 to .248) | none |
| B | 11 of 12 | none | halves (1 seed to 0) |

### What the arm also changed

A paragraph takes at least one verse, about 57 units, which is more than a Voynich paragraph's 48 words. The code
changes only the close, but the text grows.

| Median | A, T595 | A, verse ends | B, T595 | B, verse ends |
|---|---:|---:|---:|---:|
| words | 11194 | 13770 | 23025 | 32479 |
| paragraphs | 234 | 234 | 478 | 478 |
| lines | 1640 | 2027 | 2609 | 3699 |
| units moved per close | 0 | 20.2 | 0 | 24.8 |

38% of A's closes and 37% of B's fall inside a unit, which is kept whole.

### The rule's refute clause

"At or below 0 in both" could not be met without arm b pulling A down: T695's records already had T595's A at +.093.
The rule was kept as written.

### Controls

All pass ([controls](controls.md)).

- Arm a equals T595's ten texts byte for byte, with its trait values and T695's D.
- Arm b's code with every unit counted as a verse end gives the same ten texts byte for byte.
- ZL gives D -.245 and +.011, paragraph-final +.265 and +.465.
- Every arm b and r text reads back and passes T595's checks. Every close is at a listed place.
- A rerun of B 980 at verse ends gave the same record.

### Files

`scripts/t710_{cut,run,controls,pour,report}.py`, [plan](plan.md), [tables](tables.md), `t710.json`, `pour.json`,
`controls.json`, `runs/`. Text hashes are in the run records.
