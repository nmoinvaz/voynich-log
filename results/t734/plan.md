# T734 · GC word divisions and the ending link

Exploratory follow-up to [T646](../t646/README.md) and
[T728](../t728/README.md). Freeze before any joined reading is scored.

## Reproduction gate

Use T646's original conversion, gap flags, full A and B paragraph samples
and T369's ratio R. Reproduce ZL and GC2a single-seed R, the ten-seed
means, ranges, jackknife SEs and paired GC minus ZL statistics at the
precision of T646's original table and exploratory report. Check the other
original rows by running the T646 scorer on its archived output and comparing
the full table. Verify native gap counts, chains, drawing breaks, compound
glyphs, unreadable pieces, targeted selection, paired blocks, decision
boundaries and deliberate errors. Stop on failure. Commit the controls
before measuring either joined version.

## Two readings for 7b

Keep all T646 lines, including those outside the T722 subset. Use GC's
native commas as uncertain spaces. Keep periods and drawing breaks.
Within a joined group, parse the pieces as glyphs separately before
concatenating them, as in T711. A group with any unreadable component is
unreadable. Use T369's usual omission of unreadable groups.

- All joins every comma-linked group.
- Only joins individual marked cuts inside one-ZL-word divisions on
  T722's matching lines. Use T713's original 1:2 splits plus T722's
  1:3 and 1:4 spans as defined between shared boundaries. Keep unmarked
  cuts even within the same span. Never join shifts or mergers here.
  Require the 1:2 and 1:3 mark and event counts to match T728.

For the main comparison fit each reading's own word division anew. Use
T646's mean over seeds 368 through 377. Retain the full original page
blocks in first-seen order, pooling ZL, IT2a and original GC2a. For each
jackknife replicate delete the same one of twenty blocks from each
reading, use seed 368 and refit. Use T646's jackknife SE on paired
differences for distance from ZL. Report each reading's own SE and
single-seed value too.

Only A with all joins decides. Use the fixed agreement line 0.062 from
T646's report. Call spacing explains 7b if and only if the absolute
GC minus ZL difference is at most one paired SE and GC R is strictly
below the agreement line. The selective comparison and B are descriptive.

## Other structural rows

Use the archived GC2a outputs as the original after validating all scores.
For all joins only, rerun the T646 scored panel through its historical
scripts. Include rows that indirectly use token counts, vocabulary,
readability or filtered lines. Rows already assigned elsewhere by T646
remain out of scope. Report each original and joined value with the
original script's checks. Flag control failures explicitly.

The historical scripts read serialized EVA. Remove commas only inside
locus text, retaining metadata. Audit how often re-parsing a joined
readable group changes its glyphs relative to joining pre-parsed pieces.
Show this serialized version of T369 beside the primary glyph-preserving
calculation. A change may reflect both spacing and unreadable-group loss.
No ancillary row changes the primary decision.
