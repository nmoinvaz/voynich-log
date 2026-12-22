# Unstated steps in T890's plan

Each row is a plan defect, not a failing check. "Code" is where `scripts/t890_run.py` fixes the step.
Effect columns come from `recount_*.csv` (own code, variants run after the first-pass recount).

| # | Step the plan leaves open | Code | Convention judged | Effect of the other reading |
|---|---|---|---|---|
| 1 | Lines "opening with `<%>`": what stands before it | `:55-56` (`"<%>" in` text, comments stripped at `:45`) | `<!...>` comments before `<%>` are ignored | Literal start-of-text reading drops 8 ZL lines (`<!N>`, `<!E>`, `<!S>`, `<!W>` on f85r2 and f86v3). ZL 728 first lines, p/f 511 lines, 288 pairs, E 256.59, p .0015. IT2a unchanged. Verdict unchanged |
| 2 | ZL `[a:b]` markup | `:46` | first alternative kept | Second alternative: ZL p/f unchanged. ZL t E 208.57 (was 208.87), p .00067. ZL k 406 pairs, E 389.54, p .095 (was 407, 388.77, .073) |
| 3 | ZL `{..}` markup | `:47` | braces dropped, content kept | none on a contains test |
| 4 | Other markup: `<!..>`, `<$>`, `<%>`, any `<..>` | `:45` | removed | none |
| 5 | Drawing gaps `<->`, `<~>` | `:44` | word separators, same as `.` in the word list; `<%>` pairs then keep them adjacent | none in first lines (no `<~>`). 7 gap pairs in each reading |
| 6 | Whitespace, empty pieces | `:48` | split on whitespace too; empty words dropped before counting slots | none found |
| 7 | "folio pages only (the T442 page pattern)" | `:21` | `f\d+[rv]\d?`; fRos out | fRos in: ZL 740 first lines, p/f 517 lines, 292 pairs, E 260.70, p .0016. t and k unchanged |
| 8 | "type `P`" | `:21` (`.P.`) | any P locus: P0, Pb, Pc, Pr, Pt, any marker | P0 only (exploratory): ZL 701 lines, p/f 288 pairs, E 256.52, p .0015; IT2a 710 lines, 298 pairs, E 262.87, p .00046. O/E 1.12 and 1.13, verdict unchanged |
| 9 | What "Lines" counts | `:64-65` | lines with 3 or more slots and 1 or more marked word | not varied |
| 10 | Glyph units (`cth ckh cph cfh ch sh`), apostrophes, `@NNN;`, `?` | none | no unit logic; `?` is an ordinary unmarked letter | none: `p`, `f`, `t`, `k` tests are on characters. `@NNN;` holds digits only |
| 11 | How the five weights are fitted | `:110-126` | scaling to a 1e-6 weight change, mean 5 | exact scaling to 1e-13: E differs by at most 1.5e-5 relative, p by at most 1e-3 relative |
| 12 | Which lines the "marked share by fifth" counts | `:321-323` | the fitted lines (1 or more marked word) | all lines with 3 or more slots, ZL: .149 .175 .209 .200 .190 (against .20 .24 .29 .27 .26). The README does not say. Both rise to the middle |

Rows 1, 2, 7, 8 and 12 change a printed number under another reading. None changes the verdict.
Row 1 is the only one inside T890's own stated rule: the plan's wording leaves it open.
