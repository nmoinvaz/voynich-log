# T1042 · Plan for the recount of T948

[Issue 645](https://github.com/nmoinvaz/voynich-log/issues/645). Reviewed task:
[issue 551](https://github.com/nmoinvaz/voynich-log/issues/551), results/t948 (README and plan only).
Python 3.10 standard library, one process at below-normal priority. No T948 or T748 script is
read, run or imported before the recount is finished. Manuscript transcriptions only.

Before this file was frozen the runner listed the 1998 files' header notes and printed the
first 16 f49v rows of E6 (all witnesses, to learn the format) and the ZL f49v and f76r margin
lines. No comparison had been made.

## Inputs

| File | SHA-256 must equal |
|---|---|
| dl/ivtff/ZL3b-n.txt | no hash is published; the file is read as found |
| E3 interln16e3s.evt.gz | 87aa0aef4ab4a21b92e49d1a70e5b6bf58144bacdd45ff078b03317767a06456 |
| E4 text16e4.evt.gz | e9655b4ed9825776444cedb195aceef32504982379494d288e88115ff39346c3 |
| E5 text16e5.evt.gz | 81dd01e5ddb96fca4c09a0bb406bd0672938d1b0c9ea4a6ff23c17f8ed3c07c1 |
| E6 text16e6.evt.gz | d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da |

The 1998 files are fetched from the URLs in results/t748/sources.md into
dl/t1042_e/ (ignored by git). E6 F decides; E3 to E5 and other witnesses are descriptive.

## Rule taken from the issue and T948

1. ZL3b records: `<page.N,markerTYPE>`. A frozen position is an `L0` record (any marker) whose
   next record in file order, skipping `#` lines, blank lines and header lines, is a `=P0`
   record on the same page. Pages f49v and f76r only.
2. The key of a position is the 1-based ordinal of that following P record among all records
   on the page whose type starts with `P`. No realignment and no content matching.
3. The historical record for a key is `<page.L.key;W>` in the interlinear, witness W.
4. ZL reading of the L0 text: drop `<!...>` comments, take the first reading of `[a:b]`,
   `@NNN;` is one high-code unit, every other character is one unit, trailing spaces dropped.
5. Interlinear reading: drop `{...}` comments except `{&NNN}` (one high-code unit), drop `!`
   fillers, drop one final `=` or `-`. Case kept.
6. Classes, tested in this order for each side:
   absent (no record at the key), ambiguous (two or more records at the key),
   unreadable (empty, or contains `?`, `%`, `*`, or an internal `.`, `,`, `-`),
   multi (more than one unit), high (one high-code unit), plain (one unit `a` to `z`),
   other (any other single unit, including upper case).
7. A position is plain in ZL if the ZL class is plain. It is comparable if the ZL class is
   plain and the F class is plain. It agrees if both signs are equal.
8. Descriptive count: literal equality over positions where both sides are single units
   (plain, high or other), high codes compared by number.

## Decision for the recount

| Check | Pass when |
|---|---|
| Positions | f49v 26, f76r 9 |
| Plain in ZL3b | f49v 20, f76r 9 |
| Comparable (E6 F) | f49v 16, f76r 9, pooled 25 |
| Agreeing (E6 F) | f49v 14, f76r 9, pooled 23 |
| Differences | ordinal 3 and 8 on f49v, `r` against `s` in both directions |
| Omitted plain signs | four, all ZL `e` against F `*` |
| Coverage and pooled agreement | per page coverage 80% or more (integers: comparable x 5 >= plain x 4); pooled agreement 90% or more (agreeing x 10 >= comparable x 9) |
| Descriptive literal count | 23 of 27 for E6 F; E3 F 22 of 26; E4, E5, E6 F 23 of 25 |

Verdict: supported if every plain, comparable and agreeing count matches on both pages and the
differences have the same signs; refuted if one fails under this reading, with the case as
file:line in checks.csv; undecided if a check cannot run.

## Controls

* Classifier self-test on synthetic strings: padding, a comment, a high code, `*`, `%`, `?`,
  an internal break, upper case, two units.
* Forced one-row shift of the key (+1) must change the comparable or agreeing counts.
* Two full runs byte-identical.
