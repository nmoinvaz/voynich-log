# T1031 · Independent recount of T912's interior positions

**Supported for reproduction.** Both failed control counts reproduce exactly, and all
four B effects agree at the published precision under the code's index convention.
T912 remains **control-failed**. Its printed index formula would put both B effects
under the length-held null above the .03 floor. The code puts both below it.

[Issue #634](https://github.com/nmoinvaz/voynich-log/issues/634) · [Plan](plan.md)
· [Six deciding checks](checks.csv) · [T912 report](../t912/README.md)

## Failed IT2a-A length controls

| Control | Published | Recount | Required in 1,000 | Original result |
|---|---:|---:|---:|---|
| Plain null fires | 828 | 828 | ≥ 900 | Fail |
| Both tests call template | 41 | 41 | ≤ 30 | Fail |

The [length calibration](length.csv) reached mean d .069924 on eight fixed draws
after 16 bisections. For each of the [1,000 plants](plants.csv) I sorted tokens
inside their lines by a uniform draw minus the fitted weight times glyph count.
I used 10,000 plain and 10,000 length-held random arrangements for comparison.
A hit requires upper p at most .0025 and d at least .03. The second row counts
joint hits. The IT2a-A manuscript itself remains unscored.

## Plan defect

[T912's plan](../t912/plan.md#L8) puts the first interior word at one-based position 3
and says the scale starts at 0. Substituting 3 into the printed formula gives 1/(n−5).
The [code](../../scripts/t912_template.py#L35-L44) starts at zero, as intended by the endpoints.

| Choice | Reviewed convention |
|---|---|
| Index origin, inconsistent in the plan | For one-based j in 3 through n−2 use (j−3)/(n−5). The formula (j−2)/(n−5) is shifted. |
| Page and line admission | T865 numbered folios, alphabetic P subtypes with the original locator pattern. Sort page names as strings and retain file order within each page. |
| Token handling | Split drawing gaps and commas, resolve the first bracket branch, strip other tags and braces and keep whole lowercase words. |
| Glyph length | Count ch and sh as one each. For length matching cap the count at 63. |
| Length-plant draws | Seed Random with the prefixed label, draw a 64-bit seed, then generate PCG64 uniforms. The two nulls share one continuous stream. |
| Held-null comparison | Recompute the held mean on each sorted plant. Compare Q minus that mean plus the unplanted held mean with the held draws. Both calls must pass for a template hit. |

## Descriptive B recount

| Reading | Scale | Lines | Types | Q | Plain E0 | Held E0 | Plain d | Held d |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a | Endpoints | 2,074 | 52 | 161.51 | 71.30 | 117.15 | .037772 | .026490 |
| IT2a | Printed | 2,074 | 52 | 2697.98 | 2634.72 | 2620.11 | .031632 | .035093 |
| ZL3b | Endpoints | 2,058 | 58 | 193.76 | 78.88 | 137.25 | .040989 | .028748 |
| ZL3b | Printed | 2,058 | 58 | 2827.29 | 2687.67 | 2742.30 | .045188 | .035257 |

Both held effects cross .03 under the printed formula. This comparison concerns effect
sizes only. It supplies no template call. IT2a's endpoint held value .026489502 rounds
to .0265 at the published precision. Each deciding d agrees even at four decimal places.

[Scores](scores.csv) give both position grids. [Rational values](rational.csv) give the
exact Q and null expectations. For each common spelling, the centered position sum has
a mean and variance under the shuffle. Its expected square equals the variance plus the
squared mean. The plain mean vanishes on the endpoint scale. On the printed scale the
line's shift depends on its word count, so the squared mean must be included even in
the plain expectation. Subtracting just the variance would greatly inflate d.

## Independence and controls

I inspected T912 for its index and draw conventions. T1017 had also inspected the
separators. The new parser, rational expectation, random stream and sorting code use
only the Python standard library. They share the input files, conventions and seeds
with T912. They import no implementation from that study.

The [gate](gate.csv), committed before manuscript counts at 1b38d068, enumerates
permutations of a seven-word toy with a repeated type. Both exact expectations agree
on each grid. The deliberate one-place mutation fails the endpoint check. The first
PCG64 outputs match both reference seeds in the local NumPy random test data
(`pcg64-testset-1.csv` and `pcg64-testset-2.csv`).

## Replay

Set `DATA` to the directory containing `ivtff/` and run from the worktree root.
The last command should fail. The review checks its saved synthetic gate before
opening [manuscript inputs](inputs.csv). Verification compares every generated file
byte for byte.

```sh
nice -n 10 python3 -I -B scripts/t1031_recount.py gate --verify
nice -n 10 python3 -I -B scripts/t1031_recount.py review "$DATA"
nice -n 10 python3 -I -B scripts/t1031_recount.py review "$DATA" --verify
nice -n 10 python3 -I -B scripts/t1031_recount.py gate --mutate
```
