# T1510 · Herbal A page heights

**Recount supported. T1284 remains refuted.** Neither reading has an
eligible type with adjusted p below .01. The controls pass. This tests
recurring heights below paragraph openings. A preference too loose for
these controls, or a pattern confined to first lines, remains open.

| Check | Total | Deciding | Failed |
|---|---:|---:|---:|
| Individual comparisons in checks.csv | 6018 | 934 | 0 |

All ten measurement tables in `results/t1284/run1/` match their
independently computed counterparts in `review/` byte for byte. Every
draw ran. There is no need to invoke an earlier loader.

## Counts

| Reading | Headers | With P lines | P lines | Herbal A | Page cut | Tested | Passing | Strict wins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 227 | 207 | 4130 | 95 | 19 | 47 | 0 | 0/200 |
| IT2a | 225 | 206 | 4118 | 95 | 19 | 46 | 0 | 0/200 |

The heading “Paragraph pages” in my plan at line 11 should read
“Headers” for the target counts. The blind files count pages with P lines.
The reviewed files retain both denominators. No eligible page changes.

| Closest by raw p | Pages | Tokens | Spread | Hits | p from hits | BH p |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b qoky | 20 | 23 | .038406 | 142 | .00714964 | .272586 |
| IT2a qoky | 20 | 24 | .043043 | 326 | .01634918 | .698526 |

| Control | Units | Tested | Found | Requirement |
|---|---:|---:|---:|---|
| ZL3b plant | 28 pages per plant | 20 | 20 | at least 16 |
| IT2a plant | 28 pages per plant | 20 | 20 | at least 16 |
| Macer | 76 | 99 | 3 | at least one |
| Dioscorides | 582 | 42 | 4 | informational |

Macer passes on `gradus`, `si` and `uel`. The Greek comparison gives
δύναμιν, καὶ, σὺν and τε. My first Greek traversal detached chapters
before visiting their descendants and kept extra text. I discarded
that result, traversed all descendants, verified every observed spread
and reran the Greek exchanges. It has no vote in the gate.

| Non-herbal A | Pool | Pages per draw | Draws | Min | Mean | Max | Once only |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 19 | 95 | 200 | 15 | 28.13 | 46 | 0/108 |
| IT2a | 19 | 95 | 200 | 13 | 24.615 | 43 | 0/106 |

Copies repeat observed heights and receive independent exchanges.
Those counts overstate the evidence from the original pages. Herbal A's
zero alone determines refutation once controls pass. The once-only
comparison is exploratory.

## Independence and precision

I wrote neither T1282 nor T1284. I used the permitted reports, ledger
rows and issue for the plan at `391b4ae5`. Toy checks at `c94ef131`
preceded scoring. I committed the blind run at `036fcebb` before reading
the target programs. I did not import or run them.

The blind stage used a conservative upper bound for plant BH, testing
the planted word alone and multiplying its p by the family size. All
plants passed even that bound. Blind draws recorded family sizes and
strict wins only. Zero cannot exceed any comparison count. Those files
do not estimate the draw distribution. The reviewed stage recomputed
the full planted families and tested every draw independently.

The target used 20,000 exchanges per family, 20 plants and 200 draws
per reading (`scripts/t1284_lib.py:5,116`, `scripts/t1284_run.py:10,33,80`).
The rule in plan.md applies to the reviewed values. Each check names
one value. Repeated statements share a check. Exact rows have zero
tolerance. Simulated comparisons use the four-SE allowance and half
the last digit. Boundary rates use pooled hits. BH uncertainty follows
the minimizing rank. Plant BH equals the floor times family size here.
The draw files also get exact per-draw diagnostics. Neither gate is
ambiguous under the actual outcomes. The comparisons share seeds, so
exact agreement measures reproducibility, not independent evidence
for a manuscript effect.

Set membership only affects counts. All sampled inputs are in file
order and tested types are sorted. No value depends on hash iteration.
Both readers retain letters between braces.

## Steps resolved by review

Source locations below are relative to `scripts/`. See also unstated.csv.

| Source | Convention | Effect |
|---|---|---|
| t1284_lib.py:6-7,19-28 | Count all headers. Require a numeric locus, a prefix and P with a following code. Check the raw first-line tag. | Adds 20 ZL and 19 IT headers without P lines. Both line totals and eligible page sets stay fixed. |
| t1284_lib.py:10-16 | Strip internal whitespace and use the first arm only for colon alternatives. | No change in eligible families or observed Herbal spreads here. Braced letters survive. |
| t1284_lib.py:90-112 | Use page indices for coverage. Sort types and assign eligible occurrences in file order. | Each repeated page has its own vote. Set iteration cannot select an exchange order. |
| t1284_lib.py:113-125 | Sample heights without replacement only for eligible occurrences. Skip pages with none. | Same null as a complete shuffle. Consumes a specific random stream. Full blind Herbal hits can be checked directly. |
| t1284_lib.py:87,113-123 | Compute the second moment minus squared mean with a 1e-12 tie allowance. | The independent centered variance and scaled inequality give the same decisions. |
| t1284_lib.py:132-143 | Pick nonempty pages then choose tokens in file order. Skip empty lines and use the first nearest line. | Changes which real tokens are replaced compared with sampled order. A common target yields several realized heights. |
| t1284_run.py:33-38,51-65 | Test the whole planted family. Record the unrounded decision and six-place adjusted p. | Replaces the blind upper bound. Both readings still clear the gate. |
| t1284_lib.py:44-52 | Group Macer by first field in encounter order and tokenize the last field. | Matches the named notice and text fields used blind. |
| t1284_lib.py:55-73 | Read body chapters separately. Keep excluded elements' tails and a short final line. | Prevents double counting nested chapters and defines the informational Greek denominator. |
| t1284_run.py:43-47,77 and t1284_exploratory.py:13 | Set names are macer, dioscorides, herbal and other. | Fixes the exchange streams including the extra once-only comparison. |
| t1284_run.py:80-86 | Use successive single choices for replacement sampling. | Bulk choices use different bits. The reviewed draws rebuild every family and run the full exchange test. |
| t1284_run.py:24,60-65,84-86,95-101 | Read twelve-place adjusted values for the text controls and Herbal verdict. Use full precision for draws. | No threshold crossing changes. Strict wins exclude ties. |

## Text slips and limits

| Location | Correction |
|---|---|
| results/t1284/README.md:10 and findings.csv:1440 | One target per plant. The nearest available lines gave 9–14 distinct heights per plant in each reading. See review/levels_*.csv. |
| results/t1284/README.md:25 and findings.csv:1440 | ZL qoky gives 143/20001. Direct rounding gives .0071. Rounding the six-place .007150 again can give .0072. Within tolerance. |
| results/t1284/README.md:57 | The Greek rows are controls_dioscorides.csv:5,9,18,19. The cited lines exceed the file length. |
| findings.csv:1440 | The plant summary .0023 omits the maxima .0024 in ZL and .00235 in IT. See results/t1284/README.md:54–55. |
| results/t1284/plan.md:15,18–19 | Twelve decimals apply to the general type tables. The plant file still prints six. The gate uses the stored decision from the unrounded value. |
| results/t1282/plan.md:15–17,112–114, results/t1282/README.md:19–20 and tasks.csv:1285 | The BH ratio at the end of a tie is an upper bound. Later ranks can lower it. The floor alone cannot establish that rejection was impossible. The observed failure stands. |

For a counterexample to the last claim, take a family of 48 with one
p at 1/1001, nine at 2/1001 and the rest at one. At rank ten the
adjusted value is at most 9.6/1001, below .01. The comparison script
checks this case. T1284 uses the correct reverse minimum.

## Inputs and reproduction

Base `201f868821c99c92c91f4ffdf17b76bd86b63fa0`. Archive revision
`816e49d80f5451d258511b551060feb070ea9d41`. Input digests match
`results/t1282/plan.md:24–27`. Read the archive file as data.

```text
DATA
├── ivtff
│   ├── ZL3b-n.txt
│   └── IT2a-n.txt
└── dioscorides
    └── dioscorides.xml
ARCHIVE
└── research/2026-11-18-opcheor-paralleles/latin/vers.tsv
```

Run from the worktree root. Set RUN to the version 3.14 interpreter
at niceness 10. Set DATA and ARCHIVE to the roots above. Use at most
two workers. Each verification must exit zero and each mutation one.

```sh
set -e
MACER="$ARCHIVE/research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
for file in scripts/t1510_*.py; do
    "$RUN" -I -S -B "$file" --verify
    code=0
    "$RUN" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for step in controls ZL3b IT2a; do
    "$RUN" -I -S -B scripts/t1510_blind.py "$DATA" "$MACER" results/t1510/blind "$step"
done
for step in controls score; do
    for tag in ZL3b IT2a; do
        "$RUN" -I -S -B scripts/t1510_review.py "$DATA" "$MACER" results/t1510/review "$step" "$tag"
    done
done
"$RUN" -I -S -B scripts/t1510_compare.py
```

Compare the regenerated files with the committed ones, including
checks.csv, blind/ and review/. The timing printed to the terminal is
excluded.

## Repeat check

Both full runs completed. The blind files, reviewed files and regenerated
checks.csv were byte-identical on repeat. The comparison against the
archive also passed for every measurement CSV. Terminal timing was
excluded. No file outside the assigned paths changed.

| Check | Cases | Expected exit | Observed exit |
|---|---:|---:|---:|
| Verification | 3 | 0 | 0 |
| Mutation | 3 | 1 | 1 |
| Archived measurement file comparisons | 10 | 0 | 0 |
