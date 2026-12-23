# T957: does an independent recount reproduce T942's one-off words at line edges?

**Answer: supported.** From `results/t942/plan.md` and `README.md` alone (no T942 or T865 code until after the first recount), the lines, one-off types, length-matched expectation, E and null sd were rebuilt. Under the reviewed code's parse conventions all 52 checks pass: every eligible-line count matches exactly, all 8 E match to 4 decimals, all 8 null sd sit within 10% of T942's (within 2.5%). The plan alone does not reproduce them: its a-priori reading fails 27 of 52 checks, because three parse steps are unstated (table below). That is a plan defect, not a failing check.

Plan: `plan.md` (hash in `plan.sha256`, written before the first count, not edited since). Scripts: `scripts/t957_recount.py`, `t957_checks.py`, `t957_examples.py`. Nothing committed.

## Result (reviewed conventions, `recount_rev.csv`)

| Cell | Stat | Eligible lines (T942) | E (T942) | E recount | Null sd (T942) | Exact sd, within-page | 1,000 shuffles | Exact sd, within-line |
|---|---|---|---|---|---|---|---|---|
| IT2a-B | first | 2,437 (2,437) | +.0683 | +.0683 | .0060 | .0060 | .0058 | .0059 |
| IT2a-B | last | 2,437 (2,437) | +.1062 | +.1062 | .0061 | .0060 | .0061 | .0059 |
| ZL3b-B | first | 2,439 (2,439) | +.0685 | +.0685 | .0059 | .0059 | .0059 | .0059 |
| ZL3b-B | last | 2,439 (2,439) | +.1125 | +.1125 | .0060 | .0059 | .0059 | .0059 |
| IT2a-A | first | 1,515 (1,515) | +.0430 | +.0430 | .0084 | .0083 | .0083 | .0083 |
| IT2a-A | last | 1,515 (1,515) | +.0771 | +.0771 | .0082 | .0083 | .0083 | .0083 |
| ZL3b-A | first | 1,514 (1,514) | +.0354 | +.0354 | .0081 | .0082 | .0079 | .0081 |
| ZL3b-A | last | 1,514 (1,514) | +.0802 | +.0802 | .0080 | .0082 | .0083 | .0081 |

Also exact: pages, lines (1,557 A, 2,466 B), tokens (11,081; 22,797; 11,194; 23,002) and the hapax token share in `reader.csv`. `checks.csv` holds all rows, 52 per convention (`rev`, `guess`).

Notes on the call:
* The null sd needs no Monte Carlo. A within-page shuffle draws the edge words of a page's eligible lines without replacement, so Var(E) = sum over pages of m s^2 (N-m)/(N-1), divided by M^2, with s^2 the page's variance of h minus e. The 1,000-shuffle run (seed `957:cell:stat`) is a cross-check only; its largest gap to T942's sd is 3.8%, so the call does not rest on draws.
* The task row says "within-line shuffle"; T942's plan says within-page. The within-page null is the plan's and is the one judged. The within-line sd agrees to within .0002, so the wording does not change the call.
* The exact null mean is -.0008 to -.0011 (0.1 to 0.2 sd), not 0; the plan says "about 0" and uses E uncentered. No effect on any call.
* Reruns: `recount_*.csv` and `lines_*.csv` byte-identical across three runs (`python -I`).

## Unstated steps

The plan says "T865 parse, all words, labels excluded". The code keeps only words that are entirely `[a-z]+`. Effects are from toggling one step against the reviewed convention (`recount_v_*.csv`) or, for 1 to 3, against the a-priori reading (`recount_guess.csv`).

| # | Step the plan leaves open | Reviewed code's convention | First case (file:line) | Effect if read the other way |
|---|---|---|---|---|
| 1 | Words with `?`, `'` or `@NNN;` | Dropped from the line: not a type, not in a length. A line left with under 3 words leaves the eligible set | `IT2a-n.txt:9` (`cth?ar`), `ZL3b-n.txt:31` (`{c'y}`), `ZL3b-n.txt:44` (`@192;`); `IT2a-n.txt:173` and `ZL3b-n.txt:6029` leave the eligible set | With step 3, 27 checks fail: eligible 1,516 (IT2a-A), 1,515 (ZL3b-A); tokens +52 (IT2a-A) and +143 (ZL3b-A); E_first of ZL3b-A +.0354 becomes +.0428 |
| 2 | Lines with no legible word | Not a line | `ZL3b-n.txt:5157` (`y{c'th}y`) | Inflates line totals (ZL3b-B 2,478 against 2,466 with step 3) |
| 3 | Page ids | Only `f<num>[rv]<digit>` pages; `<fRos>` (language B, 160 loci in ZL3b) is skipped | `ZL3b-n.txt:5307` | ZL3b-B takes 83 pages, 23,039 tokens and 2,449 eligible lines; E_first -.0007, E_last +.0001; every ZL3b-B count fails |
| 4 | Comma | Word space | `ZL3b-n.txt:25` (`or,y`) | Deleting it moves ZL3b only: eligible 1,501 (A) and 2,434 (B); E_last +.0917 (A) and +.1280 (B) against +.0802 and +.1125. IT2a has no commas |
| 5 | `[a:b]` | First alternative | `ZL3b-n.txt:24` | Not varied |
| 6 | `{x}` | Braces removed, content kept (a word with `'` inside still drops by step 1) | `ZL3b-n.txt:31` | Not varied |
| 7 | `<->` and `<~>` | Word spaces (the plan names this) | `IT2a-n.txt:35`, `ZL3b-n.txt:66` | Not varied |
| 8 | Word length | Letters of the `[a-z]+` string (`ch` is 2) | n/a | Plan says letters; consistent |
| 9 | Eligible | 3 or more words after the drops above | n/a | Stated in the plan |

Steps 1 and 3 explain every a-priori miss (`guess` rows of `checks.csv`; failing cases at `results/t942/README.md:13` to `:20` and `results/t942/reader.csv:2` to `:5`). The a-priori reading keeps every sign and rough size (E +.035 to +.117), so only the 4-decimal check depends on the parse.

Caveat from step 4: ZL's comma marks an uncertain space. Deleting it instead of splitting moves ZL3b's last-word E by up to +.0155. T942's numbers hold under the code's convention; the plan should state it.

## Checks

| Check | Bar | Result |
|---|---|---|
| C1 eligible lines per cell | exact | 8 of 8 |
| C1b pages, lines, tokens, hapax share vs `reader.csv` | exact | 16 of 16 |
| C2 E | 4 decimals | 8 of 8 |
| C3 null sd, exact within-page | within 10% | 8 of 8 (max 2.5%) |
| C3b null sd, 1,000 shuffles | within 10% | 8 of 8 (max 3.8%) |
| C4 reruns | byte-identical | yes |

## Defects to log against T942's plan
* "All words" should read: words wholly in `[a-z]+`; the rest are dropped.
* `fRos` is excluded by the page-id pattern; the plan does not say so. ZL3b has 83 B pages with it, 82 without.
* Comma as word space is unstated.
* The null mean is -.0008 to -.0011, not 0.
