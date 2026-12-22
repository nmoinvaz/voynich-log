# T945: does an independent recount reproduce T928's left-neighbor restriction?

**Answer: supported.** From `results/t928/plan.md` and `README.md` alone, with no use of T928's code, all 12 X and L values of the four cells land within .0011 of T928's printed values (bar .005), and all four calls match. The plan itself does not fix the parse: three steps (which words count, whether fRos counts, what order the pages come in) had to be found by matching the plan's cell sizes. Each moves L by .002 or less.

Plan: `plan.md` (hash in `plan.sha256`, written before any count). Scripts: `scripts/t945_parse.py`, `t945_recount.py`, `t945_checks.py`, `t945_sens.py`, `t945_order.py`, `t945_bible.py`.

## Result

L, X_common and X_rare use the exact null mean. T928 used the mean of 200 shuffles.

| Cell | Words (mine = plan) | X_common (mine / T928) | X_rare (mine / T928) | L (mine / T928) | p_low (mine / T928) | Call |
|---|---|---|---|---|---|---|
| ZL3b-B | 23,002 | -.1359 / -.136 | -.0232 / -.023 | -.1127 / -.113 | .001 / .001 | below natural |
| IT2a-B | 22,797 | -.1439 / -.144 | -.0233 / -.023 | -.1206 / -.121 | .001 / .001 | below natural |
| ZL3b-A | 11,194 | -.0758 / -.075 | -.0217 / -.022 | -.0541 / -.053 | .001 / .001 | below natural (info) |
| IT2a-A | 11,081 | -.0541 / -.054 | -.0199 / -.019 | -.0343 / -.034 | .001 / .002 | below natural (info) |

Largest gap: .0011 (ZL3b-A L, IT2a-A right-neighbor L). Right-neighbor L (report only) also matches: -.1135, -.1162 (B), -.0771, -.0729 (A) against -.114, -.117, -.077, -.074. `checks.csv` has 28 rows and no failing case.

Exact null: the formula for the expected distinct left neighbors was checked by brute force over all arrangements of an 8-word toy text (`run1/toy.txt`, difference 0 to float precision). The 200-shuffle Monte Carlo mean of L sits at -.0006 to +.0007 (`run1/log_*.txt`, field `mc_L`), as it should.

## What depends on Monte Carlo draws

* p_low. Mine is .001 in all four cells (no shuffle of 1,000 reaches L). T928's IT2a-A is .002, one shuffle. The null sd of L is .0095 there, so L -.034 is 3.6 sd out and either draw gives p_low <= .0025. The call does not turn on it.
* The last digit of T928's X and L. Its 200-shuffle mean has an error near .001. With pages in T928's order (below) my IT2a-A and ZL3b-A X_rare read -.0193 and -.0223, which round to T928's -.019 and -.022.

## Calls and the Bible reference

Calls need T928's Bible reference (19 languages, 57 stretches per cell). This checkout has six Bibles, so the reference was not rebuilt and the call check takes T928's printed minima (.057, .059, -.014, -.032). Against those, all four calls match.
Exploratory, not part of the rule: six languages x positions .05, .45, .85 at each cell size, my own tokenizer (letters, lower case). B size (23,002): L from +.057 (Latin) to +.421, median +.227. A size (11,194): L from -.033 (German) to +.299. T928's minima for 19 languages are +.057/+.059 and -.014/-.032, its B maximum +.42. The six-language range agrees with them (`run1/bible_exploratory.json`). The reference itself is neither confirmed nor contradicted at 19 languages.

## Unstated steps

The plan says "T865 parse, all words, labels excluded". The T865 task row gives only: P lines, `<->` and `<~>` as word spaces. Everything else below was unstated. "T928 code" is what `scripts/t928_leftnbr.py` and `t865_alternation.py` do, read after the recount.

| Step | Plan says | My reading | T928 code | Effect if read the other way | Size check |
|---|---|---|---|---|---|
| Words kept | "all words" | words with `?`, `@NNN;` or `'` dropped, the rest rejoined | keeps only `[a-z]+` words | ZL3b-B L -.1141 and ZL3b-A -.0537 (keeping `@`/`'` words); ZL3b +106 words in A, +89 in B | only this reading gives 11,194 / 23,002 / 11,081 / 22,797 |
| fRos | silent | excluded | excluded (page id regex needs digits) | ZL3b-B +37 words, L -.1123 | needed for 23,002 |
| Page order | "page order" | file order | page names sorted as strings (f100r, f101r, ..., f10r, f11r, ..., f1r, f1v) | L moves .0006 at most; changes tie order of first appearance | none |
| Null mean | "mean of 200 shuffles" | exact | 200 shuffles | .0011 at most | none |
| `[a:b]` | silent | first branch | first branch | second branch: ZL3b-A L -.0595, 6.5e-3 off T928 (fails the .005 bar) | 11,189 against 11,194 |
| `{..}` | silent | braces dropped, letters kept | same | none found | none |
| Comma | silent | word space | word space | joined: ZL3b-B L -.1081, X_rare -.0181 (on the bar); sizes 10,387 and 21,372 | wrong sizes |
| Drawing gaps `<->`, `<~>` | silent (T865 row: word space) | word space | word space | joined: ZL3b-A -.0562, IT2a-A -.043 (.009 off); sizes 10,672 etc. | wrong sizes |
| Apostrophe, `@NNN;` | silent | inside the word, then the word is dropped by the first row | dropped with its word | none beyond the first row | none |
| Line types | "running text", "labels excluded" | locus type starting P | same | rings, circles and labels never read | none |
| Pages in a cell | "by page language" | each file's own `$L`; pages with no `$L` out | same | none | none |
| Glyph units (cth, ckh, cph, cfh, ch, sh) | silent | not needed: the statistic works on whole-word strings | not used | none | none |
| Pairs across page gaps | "pairs across line and page breaks are counted" | counted, across the cell's flat sequence | same | none | none |

Plan defects, not failing checks: "all words" is wrong (unreadable words are dropped), fRos and the page order are not fixed, and the whole parse is referred to T865 whose own row omits these. The sensitivity table `sensitivity.csv` has L under each other reading. The B cells stay within .005 of T928 under every reading except comma-joined, which is on the bar and misses the sizes; ZL3b-A moves out under the second branch and IT2a-A under joined gaps, and both readings miss the sizes.

## Verdict

**Supported.** Every X and L reproduces to two decimals and every call matches under the reading the plan's own cell sizes force. Not independently rechecked: the 19-language Bible reference, the gates and the controls (outside this task's rule).

## Files

* `plan.md`, `plan.sha256`
* `checks.csv`, `sensitivity.csv`, `order_sorted.csv`
* `run1/`: `recount_*.json`, `log_*.txt`, `toy.txt`, `bible_exploratory.json`

## Deviations

* The plan's alternate-parse grid did not contain the dropped-word and fRos steps. They were found by comparing page sets and counts of the parse against the plan's cell sizes, before any L was computed for the matching reading. Earlier L values were not computed under any reading.
* The page-order variant (`order_sorted.csv`) was added after reading T928's code, and is labeled so.
