# T923 · Does an independent recount reproduce T904's label closing flip?

Review of T904 (results/t904/plan.md, README.md). Written before any count.
Own scripts only: scripts/t923_*.py. No import of, and no reading of, scripts/t904*.py
or scripts/t409*.py before the blind recount (pass A) is written to disk.

## Hypothesis

T904's restored label counts (ZL 1,093; IT2a 959), closing shares (.912, .918), unknown first and
last counts (ZL 1 / 11; IT2a 3 / 5) and matched running-text intervals (.922-.957, .924-.961)
follow from its stated rule when recomputed without its code.

## Rule, as I read it

Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt (IVTFF 2.0).

T409 (tasks.csv row, results/t409/t409.md): labels are L loci, running text P, R, C loci. Words of
2+ glyphs. Closer = last glyph in y n r l m s g. Each label word is paired with one random running
word of the same illustration type ($I); where the type has under 300 running words, the language
($L) is used. 2000 draws; interval = central 99% (0.5% and 99.5% quantiles) of the draw shares.
Call: as text inside, less below, more above.

T904: restore label tokens matching [a-z?]+ that contain ?; each ? is one position, one opaque
unit per occurrence, never part of a compound across it, matches nothing; a known last glyph
stays usable; an unknown last glyph is a nonmatch but counts in the denominator. Running words
unchanged. Restore a whole group if a marked token alone caused its loss.

## Pass A (blind) and pass B (reviewed convention)

Pass A: my reading of the unstated steps (listed below, chosen before counting).
Pass B: after pass A is on disk, read scripts/t904_core.py and scripts/t409_label_closers.py for
each unstated step; where pass A differs, take the reviewed convention and rerun. Judge numbers under
pass B. Differences are reported in the unstated-steps table, not as failures.

Pass A conventions (fixed now):
* Locus: `<page.num,MARKER TYPE SUB>`; marker in `@ + = * & ~` or none; type letter L for labels,
  P R C for running text. Key (page, num). One admitted line per key used; duplicate keys: keep all lines.
* Drop `<!...>` comments; `[a:b]` keep a; `{..}` drop braces keep content; `<->` and `<~>` word break;
  other `<...>` tags deleted; split on `.` and `,`; `'` kept inside the token and makes it invalid.
* Glyph units: cth ckh cph cfh ch sh as one glyph, else one letter.
* Valid word: `[a-z?]+` (label) or `[a-z]+` (running), at least 2 glyph units, each ? one unit.
* Closer test: last unit is a single letter in y n r l m s g. Last unit ? -> nonmatch.
* Null: per label word, exact mean closer share of its stratum's running words; MC: 2000 draws,
  random.Random seeds 0..4 to show spread; interval from 0.5/99.5 quantiles (nearest rank).
* Stratum: page $I; if that type has under 300 running words in this reading, page $L.

## Checks (checks.csv)

| # | Check | Reference |
|---|---|---|
| 1 | Native label counts 1,072 / 945, shares .924 / .924, interval ends | F433, f433.csv |
| 2 | Restored counts 1,093 / 959 | README |
| 3 | Unknown first 1 / 3, unknown last 11 / 5 | README |
| 4 | Restored shares .912 / .918 | README |
| 5 | Restored interval ends .922, .957, .924, .961 within MC error | README |
| 6 | Calls: as text -> less | README |
| 7 | Gate: eligible 1,180 / 1,046 and marked 21 / 23 (all-L, 1-glyph words included) | gate.csv |
| 8 | Running-text sample identical between native and restored | README claim |

MC error: across seeds 0..9 take the range of each interval end; match if T904's published end lies
within the range widened by one 3-decimal unit.

## Controls (before scoring)

* C1: closer predicate on fixtures (?ch, c?h, a??, ch?, "ch" vs "c?h" units, cth units).
* C2: dropping the placeholder (mutation) must change the restored label count or last-unknown count.
* C3: exact mean vs MC mean agree within 0.002 on native.
* C4: a planted label sample all closing in y gives share 1.0 and calls "more".
If a control fails: report, do not score.

## Decision

* supported: checks 2-6 (counts exact, shares to 3 decimals, interval ends within MC error) pass
  under pass B, and controls pass.
* refuted: one decisive number fails under pass B with a concrete case (file:line).
* undecided: a check cannot run.
Anything after seeing results is exploratory and labeled so. Exact null means are used for the
centre; the interval ends depend on Monte Carlo draws and the call depends on them only if the
share lies within one MC error of an end.
