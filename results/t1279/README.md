# T1279 · Independent recount of T808's page-order exposure audit

[Plan](plan.md) · [Conventions](conventions.md) · [Checks](checks.csv) · [Pass 1](pass1/) · [Pass 2](pass2/pass2.csv)

**Verdict: supported.** Every deciding value in F896 is reproduced exactly from the ivtff transcription and
the two leaf orders. One deciding row (F690, Table 15) failed in pass 1 under my own reading and matches
under the reviewed code's reading. That failure is a plan defect (see the table), not a changed count.

No draws were used, so every tolerance was "exact" (written in plan.md before any count).
Pass-1 counts (own conventions, T808 scripts and logs unopened) were hashed in `pass1.sha256` before the
reviewed code was read. Pass 2 re-implements the reviewed code's parse conventions in `scripts/t1279_pass2.py`;
nothing was imported from T808. Two full runs are byte-identical.

## Deciding rows

| Quantity | F896 | Recount, Table 14 | Recount, Table 15 | Match |
|---|---|---|---|---|
| Next-page pairs replaced | 10 of 225 | 10 of 225 | 10 of 225 | yes |
| Quire-join pairs replaced (f73v>f75r, f84v>f85r1) | 2 of 17 | 2 of 17 | 2 of 17 | yes |
| Sheets leaving T787's sample | same four | M1 to M4 of 26 | M1 to M4 of 26 | yes |
| Sheets whose inner faces become consecutive | all five | 5 | 5 | yes |
| F296 next page flag (>5%) | no, 4.4% | no | no | yes |
| F296 quire-join flag | yes, 11.8% | yes | yes | yes |
| F743 facing pairs replaced | 8 of 81 | 8 of 81 | 8 of 81 | yes |
| F743 same-leaf pairs replaced | 0 of 86 | 0 of 86 | 0 of 86 | yes |
| F877 paragraph pairs exposed (ZL 251, IT 282) | 0 | 0 | 0 | yes |
| F893 B slots exposed (ZL 9,425, IT 9,373) | 0 | 0 | 0 | yes |
| F198 B turns replaced | 9 of 68 | 9 | 9 | yes |
| F199 B openings replaced | 8 of 23 | 8 | 8 | yes |
| F270 adjacent B pairs replaced | 10 of 81 | 10 | 10 | yes |
| F690 eligible cuts changed (gap identity) | 9 and 8 of 15 | 9 | 8 | yes (pass 2) |
| F879 eligible sheets lost | 4 of 26 | 4 | 4 | yes |
| F294 group partner sheets (my 30-sheet frame) | 4 of 30 | 4 | 4 | yes |

Both orders were built from leaf lists S062 (Table 14) and S036 (Table 15) in T808's orders.csv.
Each reproduces the four between-sheet passages printed in docs/ORDRE_DES_PAGES.md and keeps the five
internal openings. The identity order replaces nothing in every frame.

Non-deciding rows, recounted under the reviewed conventions and matching the T808 table:
F400 hand 2 halves 6 and 4 of 46; F276 groups of four 18 and 13 of 82; F292 rank 20 and 14 of 177.
Nesting: the nested row with Table 14's permutation puts sheet 79-80 in the centre (it was already
ineligible, so no eligible sheet is lost); Table 15's puts 78-81 there (one eligible sheet lost).
That agrees with "at most one previously eligible sheet becomes central".

## Flags over 5% that this check reached

Flagged in both orders by recount: F296 (joins), F743, F198, F199, F270, F690, F879, F400, F276, F292,
and the F294 sheet group. F204 and F358 share F198's frame (9 of 68), F303, F305 and F706 share the
F294 sheet frame (4 of 30); that is taken from the T808 README, not recounted. **Not recounted:** F271,
F284, F295 (frames not defined in the allowed documents), and F301 and F302 under nesting
(cross-fold leaf pairs 12 of 45, 48 of 174). The claim of 19 flagged findings is therefore confirmed
for 11 findings by recount, 5 by shared frame, and untested for 3.

## Unstated steps

| # | Step | Plan | Pass 1 (mine) | Reviewed code | Effect |
|---|---|---|---|---|---|
| 1 | Word token | silent | split on `.` and `,` after `<..>` to break, `[a:b]` to a, `{x}` to x, drop `'` | only `[a-z]+` tokens; `<->` is a break, other `<..>` removed | none on exposed counts |
| 2 | Paragraph start | silent | `@` or `*` flag | `@` flag or `<%>` in text | F877 frame 57 (mine) against 251 (reviewed); exposure 0 either way |
| 3 | Page has text | silent | words in P lines > 0 | has a paragraph of `[a-z]+` words | none (81 and 86 under both) |
| 4 | Sheet eligibility for F879 | "30-word minimum", "exclusion of consecutive inner faces" | all four faces 30 words, any quire: 30 sheets | no quire T, hand 1-5, language A/B, P lines, one language, no minimum: 26 sheets | denominator 30 against 26; the four M sheets are the same |
| 5 | F690 changed cut | "show both bounding-leaf identities and split membership" | one row, either differs | two frames: gap identity (9, 8) and split membership (8, 8) | Table 15: 9 against 8; README quotes the gap frame. Only pass-1 failure |
| 6 | F270 adjacency | "in language order" | adjacent in the B-only page sequence (tuned to 81) | same | none |
| 7 | Readable locus page | "including pages with labels only" | any page header (226) | any `[a-z]+` word in any locus (226) | none |
| 8 | Foldout | silent | digit after r or v | last character not r or v | none |
| 9 | F877 lag | silent | pairs of consecutive paragraphs | lag 1 gives 251 and 282; lag 2 is a second frame (120) | none |
| 10 | Hand 2 page set | silent | H=2 | H=2, language B, with paragraph text (46 pages, 22 leaves) | none |

## Limits

- The research archive here has no `research/` folder, so S150's own orders.csv and RAPPORT.md could not
  be read. The two leaf orders come from T808's orders.csv rows, cross-checked against the eight
  passages in docs/ORDRE_DES_PAGES.md. The S150 transcription of Layfield and Davis is not independently
  verified.
- Denominators 81, 86, 68, 23, 81, 15, 46 and 30 were tuned to the quoted values before the replaced
  counts were read. Replaced counts were not tuned.
- Expected values for F400, F276 and F292 were read from T808's exposure.csv after the pass-1 hash.
- T808 plan defects: item 5 (F690) and item 4 (F879 versus the F294 group's frame sizes) are unstated.

## Run

```sh
cd ~/w882 && scripts/t1279_run.sh results/t1279   # scripts/t1279_{lib,recount,pass2,merge}.py
```
