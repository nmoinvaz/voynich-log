## T1456 plan: recount of T413c (issue #1059)

Written before any count. Read so far: issue #1059, results/t413c/t413c.md, T413's task row, F439.

### Data

ZL3b-n.txt and IT2a-n.txt from dl/ivtff. Latin: dl/bible/Latin.xml.

### Parse steps

The report does not state the steps marked (u). Each is my own choice for the blind pass.

1. Page language is `$L` in the page header (A or B). Pages without it are skipped.
2. Text lines are loci whose type starts with `P` (u), in file order.
3. A paragraph opens at `<%>` and closes at `<$>`. A new page also closes it (u).
4. A body line is not the first or second line of its paragraph, not its last line, and has no
   `<->`.
5. Line text: drop `<!...>` comments and other `<...>` tags. `<~>` is a space. In `[a:b]` keep the
   first reading (u). `@nnn;` codes are dropped (u). Braces are removed and their letters kept
   (u). A second run deletes `{...}` with its letters (the older loader named in the issue).
6. Words split at `.` and `,` (u). Lower case, keep letters a-z only, drop empty words (u).
7. Inner words are all words of a line but its first and last.
8. Glyph units: cth, ckh, cph, cfh, ch, sh, else single letters (u).
9. Halves: a page's body lines in order, h = n // 2, top = first h, bottom = last h, the middle
   line of an odd page dropped (u). A page counts if both halves hold an inner word (u).

### Statistics

- The 20 units are the commonest in the inner words of the counted pages, per text and layout (u).
- d(page, g) = share of g among all units of the bottom half minus the same for the top half.
- t(g) = mean d / (sd d / sqrt(pages)), sd with n - 1. S = sum of t squared over the 20.
- Word length: page mean inner-word length in units, bottom minus top, averaged over pages.
- Sign flip: 5,000 draws, one sign per page applied to all 20 differences; p = (1 + hits) / 5001,
  hits being draws with S at least the observed. The length test uses the absolute mean.
  `random.Random(1456)` (u).

### Controls

- Latin in the Voynich's lines (u): the Bible's words (letters a-z, lower case) fill ZL's body
  lines in file order, A and B pages alike, each line taking its Voynich word count.
- Planted drift (u): each `e` of an inner word on body line j (from 0) of a page with n body lines
  becomes `i` with probability 0.25 * j / (n - 1). The measured shift in the `i` share is
  reported against F439's "1.6-point".

### Tolerances

| Value | Tolerance |
|---|---|
| pages | exact |
| S | equal at 1 decimal |
| t of each listed glyph, and the list of four | equal at 1 decimal, same glyphs in order |
| word length, bottom - top | equal at 3 decimals |
| sign-flip p (S and length) | 4 * sqrt(SE_target^2 + SE_own^2) + 0.00005 |
| F439's rounded p (.72, .60, .14, .062, .002, .0002) | same form, half of its last digit |
| F439's "1.6-point" drift | equal at 1 decimal in points |

SE_own = sqrt(p (1 - p) / 5000). The target ran 5,000 draws by the report, so SE_target = SE_own.
If its code ran another count, that count is used. Where either p is 0, 1 or 1/5001, both SEs come
from the pooled value pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).

### Deciding rows

Every number in the report's table (8 rows) and in F439, the control outcomes (Latin p > .05 and
planted p <= .01 on both layouts) and the call (no consistent drift on A or B, read as ZL and IT2a
not both at p <= .01 (u)).

### Decision

Unstated steps are replaced by the reviewed code's convention after the blind counts are pushed.
Under that reading:

- supported: every deciding value matches and the control outcomes and calls follow.
- refuted: a deciding value or a control or call fails, with the concrete case.
- undecided: a check cannot run.

If the logged values come out only with the brace-deleting loader, that loader is judged and the
committed loader's values are reported beside it.
