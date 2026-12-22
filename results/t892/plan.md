# T892 plan

Written before any check. Independent recount of T867 from its plan.md and README.md only. The
T867 scripts, score.json numbers and fixture are not used until the recount is written to disk.

## Hypothesis

T867's D (-.063 ZL, -.078 IT2a), its SE, p, the 451 and 450 line-end runs and the placebo follow from
its stated rule, recomputed without its code.

## Decision rule

Per reading (ZL3b, IT2a), the decisive checks are, compared with results/t867/score.json:

1. runs kept (line-end 451 / 450; placebo 1181 / 1163), pages (80 / 80; 83 / 82)
2. D, SE and p of the line-end test, to 3 decimals
3. placebo D, SE and p, to 3 decimals
4. input sha256 equals the one recorded in score.json

Also checked, not decisive: total line-end runs (695 / 661), runs with unseen frame (244 / 211),
observed and expected share of long runs, lower bound, and the "beside" rows of the README.

- Supported: every decisive check passes in both readings.
- Refuted: any decisive check fails. The failing case is given as file:line, with the cause traced.
- Undecided: a decisive check cannot run (file missing, hash differs, plan too vague to fix a choice).

A mismatch that disappears under one reading of an ambiguity the T867 plan leaves open is reported as
"plan ambiguous", not as a refutation of the number. It is still a failed check as written (primary
choices below are fixed now), and the variant that matches is named.

## Favors / refutes (against the strongest alternative)

Alternative: the T867 numbers depend on its code's parse choices, not on the plan. That predicts a
primary recount lands off by more than rounding, and some variant lands on. The hypothesis predicts the
primary lands on all numbers. Both outcomes can be delivered: the data and rule are fully specified
apart from the choices below.

## Rule as I read it

- Files: dl/ivtff/ZL3b-n.txt, IT2a-n.txt. All pages, fRos included (the T867 plan says every page).
- Page: a `<fNN...>` header line. Language: its `$L=` value. Currier B is `$L=B`.
- Paragraph line: locus code whose type letter (second char after the comma) is P.
  Ends a paragraph if its text has `<$>`.
- Text to words (primary choices, fixed here):
  - `<->` and `<~>` are word spaces (the filing says so); `.` is a word space.
  - `,` is a word space (uncertain space read as a space).
  - every other `<...>` tag (`<%>`, `<$>`, `<!...>`, `<@H=..>`) is deleted without splitting.
  - `[a:b]` keeps `a`.
  - `{...}` braces are dropped, the letters inside stay (so `{ith}` holds an i); `'` stays a plain glyph.
  - `@NNN;` is one plain glyph, neither e nor i.
  - a word with `?` is unreadable: it gives no runs and still counts for positions.
- Run: maximal run of `e`, or of `i`, in one word. Mark = 1 if length >= 2.
- Frame: (glyph, word with that glyph's runs collapsed to one char, run index among that glyph's runs).
- Mid-line word: index 1 .. n-2 of any paragraph line (both languages), n = words in the line.
- Frame mean: mean mark over mid-line runs of the frame, both languages, all pages.
- Line-end run: run in the last word of a B paragraph line with n >= 3 and no `<$>`.
  Residual = mark - frame mean; dropped if the frame has no mid-line run.
- Page level: mean residual (standard frame means) of mid-line runs on the same B page, any paragraph
  line. A page with none is dropped.
- D: pooled mean over kept line-end runs of (residual - page level).
- SE: delete one page at a time (pages with a kept run); per-run values fixed; jackknife
  SE = sqrt((m-1)/m * sum (D_-p - mean)^2). p = Phi(D / SE), one-sided.
- Placebo: same lines, word at index n // 2. Frame mean omits that run itself (dropped if nothing is
  left). Page level omits all those middle words. Same D, SE, p.
- Beside: e only, i only (page level on the same glyph), A lines (A pages), paragraph-final B lines
  (n >= 3, `<$>`), last word.

## Controls (my code, run first, kept whether they pass or not)

C1 Hand fixture: a small text with D worked by hand; my code must reproduce it exactly.
C2 Unplanted: 100 copies with marks exchanged within frame (Random('892:null')); mean D near 0 and
   at most 5 percent supported by the T867 rule (p <= .005 and placebo D > D/2).
C3 Plant: 20 copies with 10 points of the line-end long marks set to short; D should fall by about
   .1 and most copies be called.
C4 Determinism: two runs, byte-identical output.
If a control fails, the recount is reported control-failed and not scored against T867.

## Exploratory variants (labeled so; run after the primary)

V1 `,` joins neighbours (not a space). V2 mid-line = index 0 .. n-2. V3 frame collapses both e and i.
V4 `{...}` is one opaque glyph. V5 `@NNN;` makes a word unreadable. V6 jackknife recomputes frame means
without the deleted page. They only locate where a mismatch comes from.

## Monte Carlo

The calls use exact means and an analytic p. Only C2 and C3 use random draws.

## Run

    python3 -I -B scripts/t892_recount.py DL_IVTFF results/t892
