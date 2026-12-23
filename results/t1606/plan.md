# T1606 plan: is the vowel after ch and sh a per-page switch inside each Currier language?

Issue #1209. A new test, after Parisel (arXiv 2604.25979), read only through the issue's summary.
Committed and pushed before any page share, fit or control is computed. Seen before writing: the
alphabets of the two files, their locus types, their page header fields, and the earlier v101 table.

## Data

* `ZL3b-n.txt` (exploratory, T083 used it) and `GC2a-n.txt` (deciding), from `dl/ivtff`.
  SHA-256: ZL3b `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`,
  GC2a `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f`.
* Reader: `scripts/t442_ivtff.py` (`read`). `[a:b]` reads as `a`, braces and comments are dropped,
  and `.` `,` `<->` `<~>` all end a token.
* **GC2a is in Glen Claston's v101 alphabet, not EVA.** The issue and the runner message assume EVA
  strings. Each v101 unit is rendered with the pooled v101 to EVA table of T442b
  (`results/t442/t442b_tables.json`, audited by T852). A unit without a mapping becomes `?`.
  In that table ch is `1`; sh is `2 3 5 % + !`; o is `o A`; e is `c`, `C` (ee) and `d` (eee).
  The table was learned by aligning GC with ZL and IT2a, so GC2a is a second reading of the glyphs
  through a shared table.
* Loci: types `P*` (paragraph) and `L*` (label). Circle and radial text is left out.

## Unit and counts

A page is one folio page id (`f1r`, `f67r2`). Within each token, every match of the regular
expression `(ch|sh)(o|e)` is counted. `cth`, `ckh`, `cph` and `cfh` hold no adjacent `ch`, so they
never match. A following `?`, apostrophe or any other character does not count, and nothing is
matched across a token break. Tokens are not dropped for holding an unreadable unit elsewhere.

* n = matches on the page. k = matches whose vowel is `o`.
* Eligible: n of 20 or more.
* Language, hand, section, quire: `$L`, `$H`, `$I`, `$Q` of that file's page header.

## Model and fit

Beta-binomial with mean mu and overdispersion rho: a = mu(1-rho)/rho, b = (1-mu)(1-rho)/rho.
mu is held in [0.001, 0.999] and rho in [0.0001, 0.99]. Standard library only (`math.lgamma`).

* One state: (mu, rho). 2 free parameters.
* Two states: weight, and each state's own mu and rho. 5 free parameters.
* EM from 20 fixed starts drawn once from `random.Random(1606)` (mu in .05-.95, rho in .01-.3,
  weight in .2-.8), the same starts for every fit. The M step is a damped Newton step on
  (logit mu, logit rho) with numeric derivatives that only accepts a higher likelihood. A start
  stops when the log likelihood gains less than 1e-7, or after 2000 rounds. The best start wins.
* BIC = -2 log L + p ln N with N pages. dBIC = BIC(one) - BIC(two).
* A page's state is the one with posterior over .5.

## Languages

Currier A and B, fit separately. A language with fewer than 15 eligible pages in a file is
undecided there and gets no control.

## Controls (scored first, both files)

Page sizes n stay as observed. 20 draws each, seeded `1606-<control>-<file>-<language>-<draw>`.

* Positive. mu and rho come from the language's one-state fit. The planted gap d is half of
  |mu_A - mu_B| of the one-state fits in the same file. A random round(.6 N) pages get
  mu - .4d and the rest mu + .6d, which keeps the language mean; both use the language's rho.
  Each page's k is redrawn. A draw passes if dBIC is over 10 and at least 85% of pages get their
  planted state (states matched by the order of their mu). Bar: 18 of 20 draws.
* Negative. Each page's k is redrawn from the language's one-state fit. A draw passes if dBIC is
  under 10. Bar: 19 of 20 draws.

The one-state means and overdispersions of the manuscript are computed to build the controls.
No two-state fit of the manuscript is run before both controls are committed.

A GC2a control that misses its bar in any language makes the verdict **control-failed** and nothing
is scored. A ZL3b control that misses drops that ZL3b language from the report and leaves the GC2a
verdict alone.

## Score and decision

A switch is present in a language when all three hold: dBIC over 10, the smaller state holds at
least 5 pages, and the two fitted mu differ by at least .10.

Verdict, from GC2a only:

* **supported**: a switch is present in A or in B.
* **refuted**: both languages are eligible and neither has a switch.
* **undecided**: otherwise.
* **control-failed**: as above.

## Reported, not deciding

* Per language: cross tables of state against `$H`, `$I` and `$Q`, each with its adjusted Rand index.
* All eligible pages of a file, `$L` or not: a two-state fit, and its agreement with `$L` on the
  labeled pages (share matched under the better of the two namings, and adjusted Rand index).
* A sensitivity fit with one rho shared by the two states (4 parameters) on the real pages only.
  It has no control and cannot change the verdict.
* ZL3b, the whole score.

## Reproducibility

Both the gate and the score run twice, with `PYTHONHASHSEED` 0 then 1; the outputs must be
byte-identical. Commands run with `python3.14 -B -s` at `nice -n 10`, at most 2 processes.
