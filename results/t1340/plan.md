# T1340 · Independent recount of T653 (issue #943)

Written and pushed before any count. Python 3.10.0 standard library only, one process at below-normal priority.
Solver commit recorded, not built (stdlib task, write scope is `scripts/t1340_*` and `results/t1340/`): `73d38a1c`.

## Sources read before the blind pass

- `results/t653/plan.md`, `README.md`, `tables.md`, T653's row in `tasks.csv`, F732 in `findings.csv`.
- To rebuild GC2a's adapter (T637, "T442's stored pooled conversion"): `results/t637/plan.md`, `results/t442/plan.md`,
  `results/t442/sources.md`, the `GC` table of `results/t442/t442b_tables.json` (the stored pooled table: GC unit to EVA string)
  and the word-agreement table of `results/t442/t442b_map.md` (read only to see the table's shape).
- My own notes from earlier recounts that used the same readers (T637, T632, T651): the T632 and T442 line readers skip `fRos`,
  `<~>` splits in T442's reader and is stripped in T632's, a word is readable only if entirely `a-z`. They are listed as
  "taken from earlier notes" in the unstated-steps table, not as independent confirmation.
- Not opened before my counts are committed: `scripts/t653*.py`, any T653 log, `scripts/t442_ivtff.py`, `t632_shares.py`,
  `t637_openings.py`.

## Reading (blind pass, fixed here)

Files: `ZL3b-n`, `IT2a-n`, `GC2a-n` in `dl/ivtff`.

1. Page header `<fNNN...>`; section = ZL's `$L` (A or B); other `$L` values and pages without one are not inventory.
   Primary reading takes every page ZL labels A or B whose name is `f<n>r|v` plus digits (toggle: also `fRos`).
2. Line = locus `<page.N,<m>P<t>>` with a `P` type letter after the marker. Lines match across files by page and N.
3. Line text: strip `<!...>`, `<%>`, `<$>`, `<@H=n>`; `<->`, `<~>`, `,`, `.` and whitespace split words
   (README says T442's reader splits at `<~>`); `[a:b]` takes `a`; `{xy}` keeps `xy`; empty words dropped.
4. GC word: each character, or each `@nnn;`, is one unit mapped through the stored pooled table to an EVA string; an unmapped
   unit, `?` or `@nnn;` gives `?`. ZL and IT2a words are the EVA text as written.
5. Word is readable iff entirely `a-z`. First glyph = first token of `cth|ckh|cph|cfh|ch|sh|[a-z]`.
6. Equal count: same nonzero word count in all three before any readable test. Position 1 compares if all three readable;
   position k > 1 likewise. A line is kept if position 1 compares and at least one later position compares.
7. First-word agreement x/n over kept lines; Rest x/m over all comparable later positions of kept lines.
8. Gap = 100 x (x/n - y/m). Page bootstrap: pages that contribute a kept line, 2,000 draws, `random.Random(653)` restarted per row
   (A, B, AB), draw as many pages as contribute, pool counts, percentile 2.5 and 97.5 with linear interpolation.
9. Decision: less reliable if gap <= -5 points and the interval excludes zero; as reliable if low >= -3 and high <= +3; else undecided.
10. Controls (Random(653)): three copies of ZL gives 100% in both groups; 20 opening trials (5% of eligible openings, nearest
    integer, replacement glyph drawn from the section's empirical opening distribution with the old glyph conditioned out)
    need drop >= 4 points in 20/20; 20 all-position trials (5% of eligible positions) need |gap| < 2 in >= 18/20.
    Synthetic tests: missing positions, unequal lengths, multiletter initials, a known gap.
11. Secondary (T632 reader, tag `<~>` stripped, `'` kept so the word is unreadable): later lines = lines that do not start
    a paragraph (no `<%>`, locus marker not `@`). Opening = first word of the line, must be readable. Share for initial g =
    lines whose opening has initial g / all ZL words with initial g in the sample. Samples: Test = kept lines that are later
    lines; Test-unanimous = Test lines whose three first words are readable and equal; All-unanimous = later lines of ZL
    without the equal-count condition whose first words in all three readings are readable and equal. T632 reference =
    the same share on all ZL later lines. Relative change = share / T632 - 1, within 20% inclusive.

## Tolerance (fixed before any count)

- Exact counts must match exactly: inventory, position coverage, agreement numerators and denominators, secondary
  open/total counts, ZL self-control counts, the opening-control gap.
- A draw-based value (the six interval bounds) matches if |own - target| <= 4 x sqrt(SE_target^2 + SE_own^2) + half its last
  printed digit. Printed digit: 3 decimals in `tables.md` (0.0005 point), 2 decimals in the README and issue
  (0.005 point). The target used is `tables.md`'s 3-decimal value; the issue's 2-decimal values are checked for rounding.
- SE_own = standard deviation of the bound over 50 independent repeats of the 2,000-draw bootstrap per row (seeds 10000+k,
  separate from the judged Random(653) draw). SE_target = SE_own, since both use 2,000 draws.
- Gap is exact from counts; printed to 3 decimals by float formatting and also by exact decimal; both reported.
- Percent comparisons and the 20% test use exact fractions.
- The `Any` control min and max gap are draw-based and descriptive; only the criterion (>= 18/20 below 2 points) is decided.

## Deciding rows

1. Inventory table (lines, missing, unequal, equal, unreadable-open, no-rest, kept) for A, B, AB.
2. Position coverage (ZL, equal, readable-all, used) for First and Rest.
3. Agreement counts, gap, interval bounds and decision label for A, B, AB.
4. The six T632 reference shares and the 18 secondary rows (open/total, share, relative change, within 20%).
5. ZL self-control counts, opening-control drop and pass counts.

## Verdict rule

supported if every deciding value matches and the calls follow (as reliable; secondary within 20%; largest change +18.65% for
t in B); refuted if one fails under that reading, with the concrete case as file:line in `checks.csv`;
undecided if a check cannot run. Conventions fitted after the blind pass are listed in the README as fitted.
