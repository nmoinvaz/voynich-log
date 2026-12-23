# T1520 plan: independent recount of T122 (F119)

Written before any count.

## Read so far
- results/t117_122.md, results/t113_116.md, the T122 and T116 rows of tasks.csv, F119 and F113 in findings.csv, issue #1123.
- The top docstring only of scripts/t117_122.py and scripts/t113_116.py. Neither states the rule.
- The head of dl/ivtff/ZL3b-n.txt, for its format.

## Targets
| id | value | source | decides |
|---|---|---|---|
| n_all | 2,385 pairs | F119 | yes |
| n_cut | 1,681 pairs | F119 | yes |
| kept_all | 6% | F119 | yes |
| kept_cut | 3% | F119 | yes |
| call | kept_cut <= 20%, so refuted | T122 row | yes |
| n_all_braced | 2,384 pairs | F119 note | no |
| n_cut_braced | 1,687 pairs | F119 note | no |
| kept_all_braced | 7% | F119 note | no |
| kept_cut_braced | 2% | F119 note | no |
| b_lines | 2,467 | T113 table | no, sanity check of the line set |

The "braced" rows use the committed loader, which keeps letters inside {...}. The others use the
loader as logged, which deletes them.

## Parse steps
The allowed files do not state these. Each is a first choice, to be replaced by the reviewed
code's convention after the counts are pushed.

1. Source: dl/ivtff/ZL3b-n.txt.
2. A page is B when its header comment has $L=B.
3. A line is a locus whose type letter is P.
4. Remove <!...> comments, <%> and <$>. Turn <-> and <~> into a word break.
5. Replace [a:b] by a. Remove @NNN; codes.
6. Logged loader: delete {...} with its content. Braced loader: delete only the braces.
7. Split words at "." "," and spaces. Delete every character outside a-z. Drop empty words.
8. Drop lines with no words.
9. Across pair: last word of a line and first word of the next line on the same page.
10. Within pair: two neighboring words of one line, over all B lines.
11. Adjusted end: the line's last word ends in m or g, or has 1 or 2 EVA characters.
12. Cut set: across pairs whose upper line has no adjusted end.
    Also report: (b) delete adjusted lines and pair the remaining neighbors, (c) drop a pair when
    either line is adjusted, (d) count ch, sh, cth, ckh, cph, cfh as one glyph in step 11.
13. Coupling: mutual information between the left word's last character and the right word's
    first character, minus its mean over 200 shuffles of the right characters (seed 1).
14. Kept: across excess divided by within excess. The cut row uses the within excess of all lines.

## Tolerances
- Pair counts and b_lines: exact.
- Kept shares: |T122 - recount| <= 4 * sqrt(SE_T122^2 + SE_own^2) + 0.5 percentage points.
  - SE of an excess is sd(shuffle MI) / sqrt(draws). SE of kept follows by the delta method from
    the across and within SEs.
  - SE_own uses 200 draws. SE_T122 uses the same sd with the draw count T122's code ran, read
    after the counts are pushed.
  - No p or share is compared, so the pooled-value rule should not apply. If a share sits at 0 or
    1 in either run, it applies as the issue states.
- A value that depends on set or dict order is run over hash seeds 0 to 4 and judged by the spread.
  Those runs drop -I, which ignores PYTHONHASHSEED.

## Decision
- supported: n_all, n_cut, kept_all and kept_cut match, and the call follows.
- refuted: one of them fails, with a concrete case.
- undecided: a check cannot run.

The first counts may miss only because of an unstated step. The verdict is judged after adopting
the reviewed code's convention, and every such step goes in unstated.csv.

## Runs
python3.14 -I -B, one process, nice -n 10, standard library. The issue names surface-laptop-4
and Python 3.10. The coordinator assigned this Mac.
