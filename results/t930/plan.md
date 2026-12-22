# T930 plan

Committed before the natural repeat, the gate and the score. The rule is the filed one (issue #533),
with Random(f'930:{label}'). No real shape label has been joined to a word type: the pilot used the
labels' totals per stratum for its plants and nothing else.

## Units

T788's loader and design, imported unchanged from scripts/t788_forms.py. GC2a paragraph loci with
the T442b table. Word type is the EVA spelling. Stratum is page x previous and next glyph x line
position x paragraph start. Halves are alternate quires. Types need 3+ tokens in each half.

| Family | Main code | Other codes | EVA | Tokens in mixed strata | Types | Covered | Other share |
|---|---|---|---|---:|---:|---:|---:|
| sh (Q1) | 2 | 3 5 % + ! | sh | 2,499 | 37 | 1,694 | .274 |
| o (Q2) | o | A | o | 13,948 | 223 | 9,614 | .022 |
| y (Q2) | 9 | ( | y | 12,379 | 234 | 8,917 | .024 |
| r (Q2) | y | x Y | r | 4,051 | 65 | 2,915 | .021 |

Every code the table maps to that EVA value is in the family. The script stops if any count differs.

## Test

S is the sum over types of z(half A) x z(half B), z from the exact within-stratum mean and variance.
p = (1 + shuffles at or above S) / 10,001. For Q2, S is summed over o, y and r, and each of the
10,000 null values is the sum of one shuffle from each family.

## Order

1. Natural repeat: Latin Bible words in GC's paragraph layout, two letters written as one sign.
   t/c, i/b and e/o must be called (p <= .01). A long s placed by its position must not be.
2. Gate per question, 200 stand-ins per arm, stratum shares kept. Called means p <= .01.

| Arm | SD (logit) | Passes if called |
|---|---:|---|
| word preference | .75 | in at least 160 |
| no plant | 0 | in at most 16 |
| local copying, page x word | 1 | in at most 16 |
| line drift | 1 | in at most 16 |

3. Both committed. Then the score, for a question whose gate and the natural repeat passed.

## Verdict, per question

| Call | Condition |
|---|---|
| supported | p <= .01 |
| undecided | .01 < p <= .05 |
| refuted | p > .05; excludes word preferences of SD .75 logit or more |
| control-failed | its gate or the natural repeat fails |

Supported means the shape is tied to the spelling, not that it is a separate letter.

## Beside, no verdict

- o, y and r alone.
- Both questions with two glyphs of context each side.
- EVA k/t and ch/sh written as one sign and tested the same way.

## Choices the rule leaves open

- A glyph of context is one EVA character, as in T788. Two glyphs are two characters, and one token
  is kept per word, line and two-glyph context. At width one the loader returns T788's rows exactly.
- k/t is the plain gallows codes. Benched gallows codes keep their own EVA value.
- ch/sh is every code the table maps to `ch` against every code it maps to `sh`.

## Reruns

`scripts/t930_run.sh natural|gate|score`, with and without `-I`, byte-identical. One process at
nice -n 10.
