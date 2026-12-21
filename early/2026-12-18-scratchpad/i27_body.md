T383 investigates the marks a scribe adds above or onto a base glyph and analyzes them structurally. Candidates: the plume that turns `ch` into `sh` (EVA's standalone `s` looks like the plumed `c`); the loops of the gallows `k`/`t`/`p`/`f`; the benched gallows `cth`/`ckh`/`cph`/`cfh` (a gallows written over a `ch` bench); and any rare marked glyphs the transcriptions code as `@nnn;` or `{...}`. Question: does an overmark act as a diacritic or modifier with rules of its own, separable from the base letter, and if so, what do those rules track?

**Earlier results that bear on this**
- T378 (F387): `k`/`t` is the glyph pair whose one-glyph minimal pairs share contexts most. It clears the free-variant bar in ZL (z 7.9 vs 6.9) but not in IT2a (6.3 vs 7.2). `ch`/`sh` z 5.1 ZL / 4.3 IT2a.
- T379 (F392): deleting `sh` from a line-initial word leaves a mid-line word 78% of the time, against 56% mid-line (z 5.6; IT2a 77% vs 46%, z 7.9). Matched for length the gap is +.13/+.23; `ch` +.13 (z about 3).
- T312, T314, T315 (F315, F317, F318): no Bacon-style biliteral message in nine paired variant choices (ch/sh, k/t, p/f, a/o, final r/l, e/ee, i/ii, y/dy, o/qo), whether counted for the whole book or restarted at each page.
- T002: rollover/modulus schemes (marks as a count of wraps) do no better than a surrogate. T017: modifier test (a glyph that never starts a word).
- T376/F390: body-line `p` words show the same swap lift as first-line ones; the "display class" reading of `p`/`f` was withdrawn.
- F090: Currier A and B split on `-dy` and on `ch`/`sh` before `or`/`ol`.
- STRUCTURE.md item 8: line-final `m` stands mostly for `r` (T375, T377).

**Method:** AGENTS.md in `~/Source/voynich-research`. Before each test, post its question, decision rule, positive control (the effect planted in Bible text poured into Voynich lines, or into the Voynich itself) and negative control here. Report a control failure before scoring the Voynich. Run both transcriptions (ZL3b-n, IT2a-n). Label anything decided after seeing data exploratory.

**Checkout and files:** worktree `/Users/nathan/Source/voynich-log-t383`, branch `exp/t383-marks`. Write only `scripts/t383_*.py` and `results/t383/`.

**Budget:** 2 processes at `nice -n 10` on this Mac; about 3 hours, 3–6 tests.

**Push:** commit and push the branch at least every 10 minutes of work. Post progress here at least every 30 minutes. The closing comment gives one table row per test (question, rule, controls, result, verdict) and the commit hash. Leave the issue open.

**Depends on:** T378, T379.
