# T1125 · Exact recount of the ten-label groups

**Supported for reproduction.** F561 stays supported. In both readings the
same eight pages contain a group of ten labels. Uniformly dividing each
page's labels into its observed number of nonempty groups gives about
1.54 such groups in total. All deciding checks passed.

| Test A | ZL3b | IT2a |
|---|---:|---:|
| Diagram pages in the ZL frame | 23 | 23 |
| Pages with labels | 17 | 16 |
| Groups | 164 | 45 |
| Groups of ten | 8 | 8 |
| Exact mean, rounded | 1.54235646 | 1.54235614 |
| T482 simulated mean | 1.545 | 1.538 |
| Allowed absolute difference | .036232 | .036232 |
| Exact probability of at least eight, rounded | .00011892428 | .00011892410 |
| T482 simulated p | .0002 | .0003 |
| Compatible reported p | .0001–.0007 | .0001–.0007 |

### What is repeated

| Group sizes in file order | Pages in both readings |
|---|---|
| 19, 10, 1 | f70v2 |
| 10, 5 | f70v1, f71r, f71v, f72r1 |
| 20, 10 | f72v1 |
| 4, 16, 10 | f73r, f73v |

The statistic counts runs of label loci. It cannot confirm physical ring
boundaries. The two transcriptions describe the same pages. Half the hits
share one ordered layout. An exact probability under independent page
divisions does not measure how often a scribe reused a template, or why.

### Descriptive test B

Neither reading has a page with groups of sizes one, two, three and four
all present. This test had low power in T482 and does not decide this review.

| Test B | ZL3b | IT2a |
|---|---:|---:|
| Observed pages | 0 | 0 |
| Exact mean, rounded | .45044142 | .25928793 |
| T482 simulated mean | .452 | .262 |
| Allowed absolute difference | .018164 | .013647 |
| Exact and simulated upper tail | 1 | 1 |

The small difference in A and the larger difference in B come from fRos.
In ZL, 136 labels there form 117 groups. IT has no admitted label loci there.
With so few spare labels per group, fRos adds just .000000318 to the expected
number of tens but about .19115 expected pages to B. The other differing
page, f67v2, cannot contribute to either statistic in either reading.
See [per-page contributions](pages.csv).

## How the check works

For each page start with one label per group. Distribute the remaining
labels in order. Count ways with the same number left, number of tens and
set of small sizes present. Each complete allocation represents one ordered
composition. Check that their count equals the number of ways to place
k − 1 cuts among N − 1 spaces. Combine the page counts by summing products
of counts for every way to obtain a given total.

[Distribution](distribution.csv) gives integer counts and exact probabilities.
[Scores](scores.csv) gives rational means, variances and inclusive tails.
[Checks](checks.csv) compares the published simulations to those laws.
The mean tolerance is half the rounding unit plus three Monte Carlo standard
errors for 10,000 draws. For published p, the equal-tailed 99.73% binomial
count interval runs from zero through six hits for A. Apply the original
add-one rule and rounding to those endpoints. The quantile recurrence uses
70-digit decimal arithmetic. No simulation or seed search is needed.

## Unstated steps

Count each row as a plan defect. I inspected the corresponding conventions
in T482 and T459. This review imports neither. T883 exposed me to both
locator patterns, T866 to the word counter, and T904 to its handling of
question marks. I saw the published plan and results. T482 was run by
voynich-sprite in a159bb98. No original controls, word windows, letter
values or alternative samples are included.

| Step | Convention |
|---|---|
| Shared frame | Apply ZL header membership to both readings, including fRos. Only pages with labels contribute random groups. |
| Locator grammar | Numeric locus IDs and optional @, +, =, *, & or ~ flags. Skip unsupported rows without interrupting the current run. |
| Resets | Headers reset the run. So do admitted non-L loci on selected pages. Consecutive @ labels form separate groups. |
| Files | UTF-8 headers. Replace invalid bytes in locus text. Count label loci even if their contents are unreadable. |
| Printed tail | Include ties, then add one to numerator and denominator of the simulated p. Print four decimals. |

## Replay

The [plan](plan.md) and [toys](toy.csv) were committed as 9f937987 before
accessing either transcription. Exhaustive enumeration covered every
positive composition through twelve labels. Suppressing @ restarts merges
the planted four groups into a spurious ten. The mutation exits 1. The
unmodified replay matched all five CSVs byte for byte.

From the branch root on the review host run

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1125_recount.py --toy --verify
nice -n 10 python3 -I -B scripts/t1125_recount.py --verify
nice -n 10 python3 -I -B scripts/t1125_recount.py --mutate
```

Omit both `--verify` flags to regenerate the tables.

| File | SHA-256 |
|---|---|
| `$DATA/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `$DATA/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
