# T1010: independent recount of T953 (#613)

**Refuted, on one third decimal.** All eight line and paragraph counts and three of the four R
reproduce. `IT2a-A` R is .786484 under T953's seed, which rounds to .786, not the .787 filed in #613.
T953 itself publishes .7865, and that reproduces: .787 is .7865 rounded a second time.

The B cells, which decide T953's verdict, reproduce in full. This recount finds no error in T953's
computation. The rule in `plan.md` was fixed with .787 as a bar, so it is applied as written.

| cell | interior lines | paragraphs | R filed in #613 | R published by T953 | R here, T953's seed | R here, own seed, 10,000 shuffles |
|---|---|---|---|---|---|---|
| ZL3b-B | 2,131 | 104 | .789 | .7893 | .789323 | .789214 |
| IT2a-B | 2,227 | 104 | .814 | .8142 | .814235 | .814249 |
| ZL3b-A | 1,175 | 138 | .764 | .7643 | .764281 | .764398 |
| IT2a-A | 1,237 | 138 | .787 | .7865 | .786484 | .786811 |

Line and paragraph counts equal T953's in every cell, in both passes. The null's relative sd also
matches T953's four decimals in all four cells.

## The third decimal depends on the seed

The text-only pass gives .787 for `IT2a-A`, and all four filed values. Its standard errors are
.00006 (B) and .00009 (A). A 1,000-shuffle R has a standard error of .0002 (B) and .0003 (A).

| cell | chance a new 1,000-shuffle seed prints another third decimal |
|---|---|
| ZL3b-B | 7% |
| IT2a-B | 9% |
| ZL3b-A | 37% |
| IT2a-A | 16% |

These are normal approximations around the 10,000-shuffle R. Four decimals of a 1,000-shuffle R
carry about one decimal more than the seed supports.

## Unstated steps

Pass 1 used my reading of the plan alone (commit 345aed2a, made before T953's code was opened).
Pass 2 takes T953's convention wherever the plan is silent, and it decides.
No interior line differs between the two passes (`parse_diff.csv` is empty).

| step | pass 1 | T953, used in pass 2 | effect |
|---|---|---|---|
| U1 P lines | type starts with `P`, `Pt` included | same | none |
| U2 word break | `.` and `,` | same | none |
| U3 markup | `<->`, `<~>` break words; other tags removed | same | none |
| U4 braces | all `{}` removed | paired `{}` unwrapped | none |
| U5 unclean token | any non a-z character | same | none |
| U6 line with no a-z word | a line, not interior | dropped before paragraphs form | one line, `ZL3b-n.txt:5157`; no interior line changes |
| U7 4-line minimum | every P line | lines with an a-z word (from U6) | none |
| U8 language | `$L=` in page header | same | none |
| U9 shuffle | `Random.shuffle` per paragraph | stable sort of paragraph index + uniform double | draws only |
| U10 label | `1010:{cell}` | `953:score:{cell}` | draws only |
| U11 page names | any `f…` page | `f<n>[rv]<n>` only, so `fRos` is out | no interior line changes |
| U12 paragraph order | file order | pages sorted by name | draws only |
| U13 generator | Python `Random` | numpy PCG64 seeded by `Random(label).getrandbits(64)` | draws only |

U13 is rebuilt in the standard library (`seed_words` and `PCG64` in the script). A separate check
outside the recount matched numpy's `random()` on three seeds.

## Disagreements with the text

* `tasks.csv:1011` and #613 give A as .787 for IT2a. The published value is .7865 and the unrounded
  value .786484.
* `results/t953/plan.md` names the seed `Random(f'953:{label}')`. It does not say that the draws come
  from numpy, that the label is `score:{cell}`, or that a line with no a-z word is dropped.
* #613 says the shuffle null is not needed. R is divided by its mean, so M was computed. No p call,
  plant or medieval witness was run.

## How independent

Pass 1 is the independent evidence: it was written from the plan, and it matches every count.
Pass 2 is fitted. Its conventions and generator follow T953's code, so its match to four decimals
shows that the code and the published numbers agree, not that a second method found them.

## What ran

One process at below-normal priority, Python 3.10.0, standard library only. All runs exit 0.

| run | output |
|---|---|
| `t1010_recount.py text results/t1010/text` | pass 1, twice |
| `t1010_recount.py reviewed results/t1010` | pass 2, twice |

`determinism.csv`: 8 of 8 files byte-identical. `checks.csv`: 1 failing check of 12 under the rule,
and 8 information rows that pass. Line-by-line widths and word counts are in `lines.csv`.
Inputs are `dl/ivtff`; their hashes (`text/inputs.csv`) equal the research checkout's copies.
