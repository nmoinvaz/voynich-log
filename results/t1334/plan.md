# T1334 plan: recount of T402's manuscript end lock

Written before any count. Read so far: issue #937, results/t402/t402.md, T402's task row, finding F426.
No t402 or t401 script or log has been opened.

## What is counted

End lock of a transcription and Currier language, for ZL3b and IT2a, A and B.
V = the lower of the unrounded ZL A and ZL B means.
The Bible languages, gibberish, Timm, Naibbe and Latin groups are out of scope.

## Parse steps

1. Read `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt` in file order. A page header `<page> <! ...>` gives the
   language from `$L=A` or `$L=B`. Pages without `$L` are left out.
2. Take every locus line `<page.n,code> text`, of every locus type.
3. Remove `<!...>` comments, `<%>` and `<$>`. Turn any other `<...>` tag (`<->`, `<~>`) into a word break.
4. `[x:y:...]` keeps the first reading. Remove `{`, `}` and apostrophes.
5. Split words at `.`, `,` and white space.
6. Drop a word holding anything but the letters a to z after lowercasing (`?`, `@nnn;` codes).
7. Symbols: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one symbol each, every other letter is one.
8. Keep words of 2 or more symbols.

## Windows and statistic

- A window is 150 consecutive kept words of one language. It may cross lines and pages.
- 200 windows, start drawn uniformly from 0 to n-150, `random.Random(1334)`, one generator per text.
- In a window, P(final | s) = words ending in s / all occurrences of s in the window's words.
- Window value = mean of P(final | last symbol) over the 150 words. End lock = mean over the 200 windows.

Steps 2 to 8 and the window rules are not stated by T402 except for the 150, the 200 and the 2 symbols.
They are first readings. After the first pass is committed, the reviewed code's convention replaces them
where it differs, and each is listed in unstated.csv.

## Rows and tolerances

Deciding rows: ZL A .777, ZL B .807, IT2a A .770, IT2a B .808, and V = .777.

- SE = sd of the 200 own window values / sqrt(200). T402 reports no SE and uses 200 windows, so SE_target = SE.
- A mean matches if |recount - T402| <= 4 * sqrt(2) * SE + 0.0005 (the issue's fixed rule).
- V matches under the same tolerance, with the SE of the ZL A or B row that gives the minimum, and
  only if the ZL A recount is the lower of the two.
- A second, stricter column, |recount - T402| <= 3 * SE, is recorded as asked in the runner's brief.
  The two rules differ. The issue's rule decides; a miss under the stricter one is reported as a miss.
- No exact counts are published for these values, so no row is matched exactly.
- Not deciding: the exact mean over all n-149 window starts, as a check on the draws.

## Verdict

supported: every deciding row passes and V follows. refuted: a deciding row fails under the reviewed
code's convention, with the concrete case. undecided: a check cannot run.

## Runs

`nice -n 10 python3.14 -I -B scripts/t1334_recount.py`, run twice and compared with `cmp`.
The issue names surface-laptop-4 and Python 3.10; this run is on a Mac with Python 3.14.
