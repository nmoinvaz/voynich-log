# T1198 · Independent recount of T651 (#801)

Fixed before any count. Python 3.10.0, standard library, one process, below-normal priority.
Solver commit at start: 73d38a1c (not used).

## Read before this plan

- T651's README, plan and tables.md, and F729.
- The plans T651 imports by name: T637, T643, T644 and T442 (with t442b_map.md). Conventions taken from them are listed below.
- The GC pooled table in results/t442/t442b_tables.json (an input, named by T651's plan).
- GC2a-n's first 60 lines and its tag and locus-type counts (775 paragraph starts). No opening or pair was counted.
- No script has been opened.

## Parse used for the first pass

- Paragraph loci: every locus whose type starts with P, on pages with $L = A or B.
- Paragraph: from <%> to <$>, in file order, never across a page.
- Words split at `.` and `,` and at <-> or <~>. Other <...> tags are removed. `[a:b]` takes a. Braces are removed.
- GC: each v101 character maps through the pooled table. A word with `?`, `@nnn;` or an unmapped unit is unreadable.
- ZL and IT2a: a word is readable if it is all a-z.
- Opening: first EVA glyph of the first readable word (ch, sh, cth, ckh, cph, cfh are single glyphs).
- A line with no readable word is dropped, so its neighbors become adjacent.
- First, second and last surviving lines of a paragraph stay fixed.
- Agreement: per whole ZL paragraph, join the other two readings on page and locus number.
  A line missing or unreadable in any reading drops the paragraph; this takes priority over a class difference.

Where the reviewed code differs on a step the write-ups leave unstated, the judged pass takes the code's convention.
Each such step goes in the README's unstated-steps table with the first-pass value. The first pass is committed first.

## Exact computation

- F: pairs q directly above ch. R: ch directly above q. D = F - R at lags 1, 2, 3. Rate = D / all pairs at that lag.
- Per paragraph, count every distinct order of the middle classes by (F, R). Convolve in integers.
- Forward p = P(F >= observed). Orientation p is the same with each paragraph held at its observed F + R.
- Both are ratios of integers, converted to a float only for printing.

## Judged values and tolerances

All judged values are exact. No permutation z or null mean is among them, so no Monte Carlo tolerance applies.

| Item | Published | Match |
|---|---|---|
| GC2a paragraphs | 750 | equal |
| GC2a q above ch, reverse | 62, 25 | equal |
| GC2a D at lags 1, 2, 3 | 37, 0, 6 | equal |
| GC2a rates | .0113115, 0, .0032293 | equal at 7 decimals |
| GC2a forward p, orientation p | 6.7e-10, 2.0e-5 | equal at 2 significant figures |
| Agreement: all, missing, different, dropped, kept | 712, 3, 57, 60, 652 | equal |
| Agreeing q above ch, reverse | 52, 17 | equal |
| Agreeing D at lags 1, 2, 3 | 35, 0, 2 | equal |
| Agreeing rates | .0120898, 0, .0012099 | equal at 7 decimals |
| Agreeing forward p, orientation p | 5.3e-10, 2.5e-5 | equal at 2 significant figures |

Reported but not judged: the ZL3b row, the o above q and d above q rows, and the four promoted-word counts.
T651's plant calibration is not part of the hypothesis and is not rerun.

## Verdict

supported if every judged value matches. refuted if one fails under the reviewed conventions, with a concrete case.
undecided if a check cannot run.

## Controls

- The per-paragraph (F, R) counts equal brute-force enumeration on synthetic paragraphs.
- The comparison must report a failure when the direction of q and ch is swapped.
- Two runs give byte-identical output.
