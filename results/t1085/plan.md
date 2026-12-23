# T1085 · Independent recount of T752's 1.37 power gate in FG2a and CD2a (#688)

Written and pushed before any check, count or toy run. Runner: surface-laptop-4, one process at below-normal
priority, Python 3.10.0 standard library only. Solver: `git log -1 --format=%h -- solver` is 73d38a1c on main;
`cargo build --release` in `solver/` finished. This task does not call the solver.

## Inputs (data only)

* `dl/ivtff/FG2a-n.txt` sha256 a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06
* `dl/ivtff/CD2a-n.txt` sha256 edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5
* `results/t442/t442b_tables.json` (keys FG, CD; read as a unit -> EVA-string table) sha256
  c3a7a4e5f382b04fd6eca78a1aa630454816b2e3113a8ed472a1e41adb917eab
* `results/t752/plan.md`, `results/t752/t752.md` and issue #355 for the rule. Nothing else of T752, T742, T658 or T739:
  no script, no `gate_*.json` or `gate_*.log`, until my counts are committed. Soft prior: my notes from earlier
  recounts on this laptop (page-name and flag conventions) are used, and each is listed below as a convention.

## What is computed (gate only)

For each of FG2a and CD2a: pairs, paragraphs, pages, exact E, null SD, cut, mean goal, completed, detected, false.
No manuscript O/E, no ZL, no bootstrap, no score.

1. Lines. Read P-type loci of pages named `f<n>[rv]<k>?`. Tokens are split at `.` and `,`. The line-initial token
   is read after stripping `<...>` tags and `{...}` runs; its first unit is the first character, or the two
   characters when the first is D, H, P or F in FG and the second is Z (FG compounds `DZ HZ PZ FZ`). A unit
   is looked up in T442b's table. The EVA string's first glyph (`cth|ckh|cph|cfh|ch|sh|` else one letter)
   gives the class. A unit mapped to `?` or missing is unreadable.
2. Classes. y, o, d, q, s, ch, sh, other (every other mapped glyph), unreadable. Only the first seven matter
   to the count; other and unreadable never form a counted pair.
3. Paragraphs. A new paragraph starts when the page changes, a line carries `<%>`, or the line above carries
   `<$>`. Pairs are adjacent loaded lines of one paragraph. Pages counted are pages holding at least one paragraph
   of two or more lines (the alternative, any loaded line, is a toggle).
4. Statistic: adjacent pairs among y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
5. Null: positions 1, 2 and last of each paragraph fixed (zero-based 0, 1, L-1), the L-3 lines between
   shuffled uniformly. E is the exact sum over paragraphs of expected counts. The null SD is exact from second moments.
6. Cut: smallest total t with exact null tail P(X >= t) < .05, from the exact distribution of X (sum of independent
   paragraph pmfs, exact by dynamic programming over the class multiset).
7. Plant (T752's gate as written): per trial, one fresh null draw; goal ~ Binomial(n, min(1, 1.37 E/n)); repeat
   "swap two middle lines of a random paragraph, keep the swap if the total moves toward the goal without
   passing it" until total = goal or the attempt cap (2,000,000 swaps) is hit. Completed = total = goal. Detected =
   completed and total >= cut. False = fresh draw >= cut. Fixed lines and each paragraph's inventory are
   asserted unchanged after each trial. Twenty trials per reading. Testable if detected >= 16.
8. My seeds: `random.Random("t1085:<reading>:<trial>")`; goal drawn as a sum of Bernoulli(p); paragraph chosen
   uniformly among those with at least two middle lines, then two distinct middle positions uniformly. Mean goal
   under these seeds is reported next to the one under the reviewed code's convention (read after counts are
   committed).

## Toy checks, committed first (`scripts/t1085_toy.py`)

1. First-unit mapping with FG compounds (DZ, HZ, PZ, FZ vs D, H, P, F; unmapped Y; leading tags).
2. Paragraph boundaries (start flag, end flag, page change, flag on the first line of a page).
3. Exact expectation and exact variance against brute-force enumeration of every permutation on toy paragraphs
   and on every real paragraph with at most 8 middle lines.
4. Feasible swaps (raise the total by one, keep) and impossible swaps (same class, passes the goal, fixed line).
5. A failing mutation: each of `first` (shuffle position 0), `second`, `last`, `compound` (ignore Z), `flag`
   (ignore `<$>`) and `pair` (drop q>sh) must make the matching toy check fail. A mutation that passes is a
   failure of the fixture.

## Unstated steps (each is a toggle; the README table gives the measured effect)

* Page filter (`f<n>[rv]<k>?`, plain `f<n>[rv]`, all pages) and locus types (P only, all).
* Unreadable first unit: dropped line vs kept as non-counting line.
* `{...}` and `<...>` stripping before the first unit; `@NNN;` as one unit.
* Page count rule (paragraphs of 2 or more vs any loaded line).
* Flag source (`<%>`/`<$>` text vs locus markers).
* Fixed positions when L < 4.
* Null estimate for SD and cut (exact vs sampled), plant move choice, cap, goal draw, seed convention.

## Rule, fixed before running

* supported: pairs, paragraphs, pages and cut are exact in both readings; E and the mean goal match T752's within
  .05; the null SD within .005; completed, detected and false match; both readings detect at least 16 of 20.
  Seed-dependent values (mean goal, completed, detected, false) are judged under the reviewed code's convention
  once read, and shown under mine.
* refuted: a check fails under every reading of an unstated step I tried, with the concrete case.
* undecided: a check cannot run.
* Exploratory; T752 stays exploratory.

## Output

`results/t1085/{plan.md,checks.csv,unstated.csv,README.md}`; each failing case in checks.csv as `file:line`;
two runs byte-identical.
