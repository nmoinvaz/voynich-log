# T807 · What changes when a reader takes the other branch?

[Issue 410](https://github.com/nmoinvaz/voynich-log/issues/410) · Input sensitivity only, frozen at
`48fab421` through F894. No study scores or verdicts were recomputed.

The raw spelling of labels is more exposed than running text. A finding can use a much
coarser part of a word. In T409, a spelling change counts only if it changes eligibility,
position or membership in the closing class.

## Gate and coverage

The original all-loci check **failed**. The narrow search `\[[a-z]*:` finds a subset.
It misses first branches that include marks outside that range. The coordinator approved
the expanded count after diagnosis. [Gate](gate.csv) retains both. With the first choices
in place, reconstructed inputs agree with vx, T130 and T328, including words and line
identity where supplied. All comparisons below start with those first choices.

| ZL3b check | Count |
|---|---:|
| Narrow subset | 658 |
| All loci | 728 |
| Two choices | 814 groups |
| Three choices | 3 groups |
| Single changes tried | 820 |
| vx lines | 4,118 |
| T130 lines | 4,118 |
| T328 lines | 4,023 |

[Sources](sources.csv) lists hash-verified T783 witnesses, counts by locus type and
non-locus annotations. IT2a, GC2a and other files without alternatives give no evidence
about which choice a reader would make. [Branches](branches.csv) gives the physical file
line and group number (one-based), the native word offset (zero-based), occupancy in the
first reading and each branch length in T442 units. Comments outside loci do not enter.

## Position in the transcription

[Position counts](positions.csv) include every nonempty first-reading slot, including codes
and unreadable words. Periods and commas divide words. Keep letters inside braces. Treat
`<->` as a drawing gap. A word with several groups enters a row once. The rows overlap.

| ZL3b position | Touched | Slots | Share |
|---|---:|---:|---:|
| All | 809 | 39,020 | 2.07% |
| Paragraph text | 650 | 35,069 | 1.85% |
| Line first | 107 | 4,130 | 2.59% |
| Line last | 138 | 4,130 | 3.34% |
| Before a drawing gap | 21 | 746 | 2.82% |
| After a drawing gap | 16 | 746 | 2.14% |
| Either side | 33 | 1,411 | 2.34% |
| Explicit paragraph head | 18 | 740 | 2.43% |
| Including @ | 18 | 744 | 2.42% |
| Label | 70 | 1,199 | 5.84% |

## Exposure of the original inputs

A direct comparison is possible on the same within-paragraph line pairs.
Spelling just clears the flag threshold. Initial glyphs stay below it.

| Frozen frame, normal reader | Affected | Original | Share |
|---|---:|---:|---:|
| A/B paragraph tokens | 571 | 34,190 | 1.67% |
| Line-opening words | 103 | 4,023 | 2.56% |
| Line-opening glyphs | 30 | 4,023 | 0.75% |
| Paired opening words | 166 | 3,311 | 5.01% |
| Paired opening glyphs | 49 | 3,311 | 1.48% |
| T679 seven classes, later-line words | 37 | 624 | 5.93% |
| Readable label spellings | 59 | 1,159 | 5.09% |
| T409 eligible label closers | 13 | 1,072 | 1.21% |
| T294 transitions, paragraph edges only | 23 | 225 | 10.22% |
| T294 transitions, full eligible sides | 47 | 225 | 20.89% |
| T294 quire joins, full eligible sides | 6 | 17 | 35.29% |
| T790 pooled three-word windows | 1,029 | 17,512 | 5.88% |
| T790 and T799 B windows | 503 | 9,425 | 5.34% |

The T409 row includes four category changes and nine losses. Eight slots become
eligible. A word can switch spelling while keeping its class. In the A/B word
frame, all three positions reached by third choices already appear among the
second-choice changes. A different choice can still turn a respelling into a loss.

T294's paragraph screen follows T763. The full row restores all labels on the
left page and applies the four-letter minimum to both sides, after selecting
the last three words of the last paragraph line and the next page's first three
paragraph words. A changed eligible side exposes a transition even if there is
no matching word on the other side. T679 uses its later-line class filter.
The T790 frame excludes quire T and pages below its minimum. It keeps each
window's ordinal in a line. A gain or loss can shift later windows in that line.
T799 uses the same B frame.

Every original plant pair in T782 and both smaller sets in T789 have at least
one member page with a changed input word. A whole page is a large target.
This says nothing about whether that token is shared with its partner.

| Inventory coverage | Findings |
|---|---:|
| Named frame, including parent samples and references | 221 |
| General word screen only | 570 |
| No assigned frame | 103 |
| Total | 894 |
| Any flag, including screens and controls | 32 |
| Flag in an input or page-input row | 7 |

The input rows above the bar belong to F296, F373, F763, F874, F880, F884 and
F893. F373's flag is confined to the B herbal paragraph-last sample.
The other flags include label screens, windows, controls and repeated references.
The general screen is deliberately broad. Exact final keys remain unknown for
those rows. No assigned frame means no exposure estimate.

## Reading the tables

* [Inventory](inventory.csv) preserves one row per finding. [Scripts](scripts.csv) traces
  the shared readers, archived paths and related rules. Static reach includes possible
  imports, controls and reference arms. It cannot show which path ran. The freeze matters
  because the script inventory and ledger are inputs.
* [Counts](counts.csv) joins those paths to T763 frames, T792's historical reader map
  and later producers. A parent screen measures exposure in the named source population.
  It can miss concentration in a selected subset. A token screen gives the general A/B
  paragraph-word background only. Neither is an exact changed-unit count for an
  unrecovered fitted subset. Controls do not imply an observed score.
* [Flagged](flagged.csv) keeps rows with **strictly more than 5%** of the original keys
  affected by at least one single flip. A finding may have several rows. Use the stated
  role and projection when interpreting each flag.
* [Units](units.csv) gives the underlying denominators and projections. The normal
  reader keeps brace contents. The early braceless reader drops them. A change in
  selected physical slot counts even when the selected glyph stays the same.
  A junction uses the left final and right initial glyph. A closer uses T409's own
  regex and eligibility. Its locator excludes the slash at fRos.110.
* Branch 2 and 3 rows change just one group at a time. All others keep their first
  choice. `any` takes the union of physical keys. Loss takes precedence over change
  on overlap. Gains are separate and never enter the original denominator. This does
  not estimate a joint choice of all alternatives or weight the choices by probability.
  The event files retain each contributing file line, group, branch, field and key.

## Reproduction

Use a checkout with the frozen ledger, the T763 and T792 tables, T783's witness
cache and pair list, and the local archive. From this worktree's root, set the
paths as appropriate. Use the environment with the existing study dependencies.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t807_branches.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3 -I -B scripts/t807_units.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3 -I -B scripts/t807_findings.py "$REPO" "$DATA/bible" scripts "$DATA"
```

All fifteen CSV files reproduced byte for byte on a second pass. The checks use
the existing readers and T763 frame builder, plus separate word reconstruction
for T294 and T790 checked against their loaders. This shares code with the
producers. It tests consistency with the original inputs.

Each optional final argument below must exit nonzero. The original check
fails on the unchanged manuscript. The other cases deliberately break a fixture.

| Script | Final argument | Check |
|---|---|---|
| t807_branches.py | original | Historical count |
| t807_branches.py | branch | Third branch |
| t807_units.py | glyph | Stable initial |
| t807_findings.py | union | Overlapping keys |
| t807_findings.py | cut | Strict flag boundary |
