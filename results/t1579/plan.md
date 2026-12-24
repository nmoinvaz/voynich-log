# T1579 plan · Independent recount of T762

Written before any count. Nothing in this folder has been computed yet. The only data looked at is the
file layout (locus types, header fields, markup characters).

## Question

Do the logged values of T413d, T418a, T418b and T418f reproduce, and does the count of ZL paragraph heads
that lose their first word (28 of 709) hold, when rebuilt from the reports alone? Do the verdicts stand with
heads read as written (F853)?

## Inputs read

Allowed: `results/t762/rows.md`, `results/t413/SUMMARY.md`, `results/t413d/*`, `results/t418/SUMMARY.md`,
`results/t418a,b,f/*`, `results/t760/README.md` and `plan.md`, the T760 and T762 rows of `tasks.csv`, and rows
F852, F853 and F876 of `findings.csv`. Data: `dl/ivtff/ZL3b-n.txt`, `dl/ivtff/IT2a-n.txt`, `dl/bible/Latin.xml`.

Not read until the counts are saved: `scripts/t762_*`, `t760*`, `t328*`, `t413*`, `t418*`, `vx.py`, the T762 README,
plan, compare and check files. After the counts are saved they are read, only to settle conventions and the
draw counts the code ran.

Commit: the task forbids committing. The plan's sha256 and the time are written to `plan.sha256` before any
count, and the counts' hash is written before any forbidden file is opened. A commit cannot be shown.

## Rule (from the task)

| Kind | Match when |
|---|---|
| Line, page, leaf, paragraph, token and head counts; exact expectations; O/E; z; printed means | equal to the last printed digit |
| Draw-based value (null p, CI endpoint, control count) | within 4 SE of the difference, `sqrt(SE_t^2 + SE_own^2)`, plus half the last printed digit |
| p or share at 0, 1 or the floor 1/(draws+1) in either run | each SE from the pooled value `sqrt(pbar(1-pbar)/n)`, `pbar = (h_t + h_o + 1)/(n_t + n_o + 2)` |
| Control gate decided by one draw | judged by the draw rule, not as exact |
| Value that depends on set or dict order | reported over hash seeds 0 to 4, judged by the spread |

Draws of the target: taken from the reports (T413d null 5000, T418a sign flips 10000 and CI 5000, controls 20 pours).
Confirmed from the code after the counts. My own runs use more draws than the target so that my SE is small.
SE_t for a p: `sqrt(p(1-p)/n_t)`. SE_t for a CI endpoint: the sd of that endpoint over 20 replicate
bootstraps of my own at the target's draw count. SE_t for a control count k of 20: `sqrt(k/20 (1-k/20)/20)` (pooled when 0 or 20).
Half the last printed digit: .00005 for 4-decimal values, .0005 for 3-decimal, .005 for 2-decimal.

## Deciding rows

| Report | Rows that decide |
|---|---|
| Head count | A heads, B heads, total 709; heads dropped by the loader: rare-glyph (16 A, 7 B), and with `?` and apostrophe (28) |
| T413d | 8 rows x (pages, m1 three columns, D m1, null mean, p upper and lower, m2 columns, D m2, p), logged and as written; control gate outcomes; the A and B calls |
| T418a | 4 rows (leaves, recto, verso, dbar, CI, p), half table, control gate outcomes, the A call (undecided) |
| T418b | tested-section rows (A H, A P, B B, B H, B S): pages, D, p; heterogeneity Q and p; the call |
| T418f | 4 rows (leaves, recto, verso, dbar, CI, p), control outcomes, the B call (refuted) |
| rows.md | every "as written" cell for F440, F448, F449, F450, F852; STRUCTURE.md cells |

Not deciding: T413d2 (exploratory), T418b's "not tested" rows, the Latin controls' printed means (my pour is
not theirs; only the gate outcomes and the rates decide).

The verdict is supported if every deciding value matches and the gate outcomes and calls follow. Refuted if one
fails, with the case. Undecided if a check cannot run.

## Unstated steps: my convention first (fixed now)

| # | Step | Convention C0 |
|---|---|---|
| 1 | Lines | loci whose second type character is `P` (paragraph text); labels, circles, rings, radials excluded |
| 2 | Pages | one per `<f...>` header; foldout panels (f85r2 etc.) each their own page; fRos excluded (circle and label loci only; checked) |
| 3 | Language | header `$L` = A or B; other values excluded |
| 4 | Paragraph | a `<%>` line starts one; later P lines up to the next `<%>` or the page end belong to it; P lines before a page's first mark belong to no paragraph |
| 5 | Head line | the `<%>` line |
| 6 | Page head | first line of the page's first paragraph, which must hold 2+ lines |
| 7 | Later heads | first lines of the page's later paragraphs of 2+ lines |
| 8 | Page set | page has a first paragraph of 2+ lines and at least one later paragraph of 2+ lines |
| 9 | Body | every non-head line of qualifying paragraphs |
| 10 | Glyph units | `cth ckh cph cfh ch sh` as one unit each; every other character one unit; `?` one unit; an `@NNN;` code one unit |
| 11 | p/f share | units equal to `p` or `f`, over all units, of a line; bench gallows `cph cfh` not counted (variant V1 counts them) |
| 12 | Page value | mean over pages of the page head's share; later-heads column pooled over all later heads |
| 13 | D | mean over pages of (head share minus the mean share of that page's later heads) |
| 14 | Null | per page, a random paragraph (of the qualifying ones) plays the head; D recomputed; exact null mean by enumeration |
| 15 | p | `(hits+1)/(draws+1)`, upper = null D at least the observed; lower = at most |
| 16 | Words | `.` and `,` split words; `<->` and `<~>` split words; `[a:b]` takes `a`; `{..}` keeps its letters; `<!..>` and `<$>` `<%>` removed |
| 17 | m2 | mean word length in glyph units over the line's words |
| 18 | Word dropped by the logged reader | any word holding an `@NNN;` code, `?`, or `'` (F852, F853, rows.md); dropped from the line entirely |
| 19 | Leaf | recto and verso pages of one folio number (`f12r`, `f12v`) both qualifying |
| 20 | Latin control | words of `Latin.xml` poured in order, from a random start, into the Voynich's own per-line word counts of the same pages; 20 pours per cell for the gate, more for rates |
| 21 | Plants | long words planted in page heads (m2); p/f words planted at page heads (T418a, T418b); recto-only later heads (T418f); sizes from the reports |

If C0 does not reproduce a logged number, variants are tried in this order, each labeled in checks.csv with the
step it changes: V1 (step 11 counts cph and cfh), V2 (step 16 deletes `{..}` letters, the loader before T796),
V3 (step 16: `,` does not split), V4 (step 4: P lines before the first mark form a paragraph), V5 (step 12
pooled instead of mean over pages). A number that matches only under a variant is reported with the variant.
After the counts are saved, the reviewed code's convention is read and every step where it differs is listed in
README.md's unstated-steps table.

## Order

1. Head count. 2. T413d, T418a, T418b, T418f under the logged reader (the logged-reader values must reproduce first).
3. The same under the written reader. 4. Controls first for each test, output kept even if failed.
5. checks.csv, README.md. Two runs of the full script are compared byte for byte.

If a control fails, the Voynich rows of that test are not scored.

## Run

`nice -n 10 python3 -I -B scripts/t1579_run.py DL OUT`, one process, under 20 minutes.
Python is 3.13 on this sprite; the task names 3.10. Standard library only.
