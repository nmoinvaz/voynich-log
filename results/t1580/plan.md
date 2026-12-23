# T1580 plan: independent recount of T783's star and plant-ID comment stability

Written before any script ran. Not committed (no commit rights on this runner);
the sha256 of this file and its timestamp are recorded in `checks.csv` row `plan_sha`.

## Question

Does a reader who did not write T783, T781 or T782 get T783's counts from its stated
rule? Editorial stability of the comments, not botany and not the manuscript's meaning.

## Inputs read before the recount

`results/t783/README.md`, `results/t781/README.md` and `plan.md`, `results/t782/README.md`
and `plan.md`, the T781, T782 and T783 rows of `tasks.csv`, row F878. Nothing else from
T783 (no csv, no plan, no script). No t781, t782 or t783 script, no `vx.py`.

Data: `dl/ivtff/ZL3b-n.txt`; `dl/t748_zl/` ZL_ivtff_1b, ZL_ivtff_1c, ZL_ivtff_1r,
ZL_ivtff_2b, ZL3a-n. Python 3.10 standard library, one process.

## Targets taken from the reviewed text (stated values)

| Item | Stated value |
|---|---|
| Star starts reconstructed in 3b | 233 |
| Points units | 214 (128 seven, 86 eight), 18 pages |
| Dot units | 191, 16 pages with 40% or more dotted |
| Points units lost in 1b 1c 1r 2b 3a 3b | 5 4 4 0 0 0 |
| Dot units lost, same editions | 5 4 4 0 0 0 |
| Scored plant pairs changed or lost | 0 in every edition, of 14 |
| Matched stars that change class | none |
| Candidates / scored pairs | 18 in 10 groups / 14 in 9 groups |
| First match | f107r.34 in 1c; f105r.11, f112r.42, f112v.45, f114v.8 in 2b |
| Arum | f27r-f42r has no literal Arum match in any edition |

## Rule for my recount (fixed here)

Text lines are `<page.n,flags>  text`. Comments are lines starting `#`.

1. Pages. Quire T pages of ZL3b with `$H=3` and `$L=B`, minus f108v, f111r, f111v, f116r.
2. Paragraphs. A paragraph ends at a line with `<$>`. It starts at the first text line of
   a page or the line after an end. This uses no `<%>`, so it applies to every edition
   (1b and 1c carry no `<%>`). In 3b it is checked against `<%>`.
3. Star comment. A comment line whose text matches `^#\s*(Light|Dark|Darkish|Lightish) star`.
   It attaches to the next text line. Pending comments clear at a page header.
4. Owner of a comment, by the line it precedes in paragraph k:
   first line of k: k; last line of k, when k has 2 or more lines: k+1;
   a middle line: k. If a paragraph gets several comments the last one in file order wins.
5. Units. In each page drop the first paragraph. Key = page and first line number.
6. Points class: the comment has `N points` with N 7 or 8, with no `?`, `/`, `[` or `|`
   touching it. Anything else (6, 9, `7?`, `7/8`, `[9|8]`) is not a unit.
7. Dot class: `dotted` without a following `?` is dotted; no `dotted` is not dotted;
   `dotted?` is not a unit. Dark stars (comment starts `Dark` or `Darkish`) are left out.
   A page counts if at least 40% of its dot-eligible paragraphs are dotted.
8. Edition match. A 3b unit matches an edition if the edition's paragraph with the same
   key has a star comment of the same class. Lost = no such paragraph or no star comment
   or the comment is not a unit. Changed = a unit with a different class. Both are
   counted as "lost or changed"; changed is also reported alone.
9. Plant pairs. The 14 page pairs are those in the T782 report table. The group keyword
   is matched case-insensitively in the page's `# Plant ID:` note (the next comment line is
   appended when the Plant ID line ends with a comma; set after reading the notes, before any run): scabiosa, silene, thistle, boragine,
   tamus, `herba` plus `paris`, crassulatea, `\barum\b`, artichoke, primul. A pair is kept in an
   edition when both pages have a note and both match the group keyword. A second,
   stricter column: both notes are identical to 3b after lowercase and whitespace collapse.
10. Re-derivation of 18 candidates and 14 pairs: herbal pages are `$I=H`, language A or B,
    40 or more paragraph words (`[a:b]` first alternative, `{..}` unwrapped, `@n;` removed,
    separators `.` `,` and drawing gaps split, words with `?` kept out of the count of
    certain words but counted as words); pairs closer than 4 herbal pages dropped;
    compare with the T782 "Apart" column.

## Variants (reported as sensitivity, not as the rule)

Each unstated step above has an alternative; the recount is repeated under each:

| Step | Alternative |
|---|---|
| Darkish counts as dark | Darkish and Lightish read as light |
| `dotted?` | counted as dotted; counted as not dotted |
| Several comments on one paragraph | first wins |
| Comment before a last line | stays with its own paragraph |
| Dot denominator | all non-first paragraphs with a star, not only the eligible ones |

## What favors, what refutes

- Favors T783 (supported): every stated value above reproduced under the rule as written
  (variants may differ and are reported).
- Not reproduced by the rule but reproduced under a variant: undecided, the unstated step
  is a plan defect (listed in the table in README.md).
- Refuted: a stated per-edition count, a unit total, or a "no class change" claim fails
  under the rule and under every variant.
- The 5% claim is judged on the largest loss share.
- Whether the data can deliver both outcomes: yes. The editions are different files, so
  losses can be larger or smaller than stated. Limits: the editions share editorial
  history, so agreement shows stability of the comments, not independence.

## Controls

1. Self-match: ZL3b against itself loses 0 and changes 0.
2. 3b paragraph starts by end marks equal the `<%>` starts.
3. A planted edit (class of 5 random 3b comments flipped in a copy, seeded) must be counted
   as 5 changes by the same matcher. A planted deletion of 5 comments must count as 5 lost.
If a control fails, no edition is scored.

## Output

`scripts/t1580_recount.py DL OUT`, writes `counts.csv`, `units.csv`, `checks.csv`,
`pairs.csv`, `controls.csv`. Run twice; outputs compared byte for byte.
Counts are saved before any t781, t782 or t783 script or csv is read.

## Amendment 1 (after the first run, before any score)

The first run stopped at control 2: end-mark starts differ from `<%>` starts on 64 of 227
3b pages (kept in `controls_run1_failed.csv`). The differences are on pages outside the
18 analysis pages: pages with a trailing line after the last `<$>`, pages without `<%>`, and
label pages. Cause found by printing the page lists (f2r, f17r, f41v, f49v, f57v, f116v).
The control is restricted to the 18 analysis pages; the all-page count stays in checks.csv
as information. Nothing about the star rule changed. No edition was scored in run 1.

## Amendment 2 (after the second run's control failure, before any score)

Run 2 (page filter widened, see Amendment 3 below) stopped at the planted-deletion control: 4 of 5
deletions counted lost (`controls_run2_failed.csv`). Cause: a deleted comment sat on a
paragraph that owned a second, superseded comment, which then took over. The control now
removes every comment the paragraph owns. The matcher is unchanged.

## Amendment 3 (made after reading run-1 totals; labeled exploratory)

Run 1 of the score step (never printed as a verdict) gave 203 points units (126 seven, 77 eight)
on 18 pages against the stated 214 (128, 86). The 8-point comments on my 18 pages number
82, fewer than the 86 stated, so the stated set must hold more pages. Cause found by
listing quire T headers: f115r has `$H=@` (hand switches inside the page, `<@H=2>`), so my
`$H=3` filter in step 1 dropped it. The plan text "hand 3, B" in T781 does not say how
to treat a page with a hand switch. The default now takes quire T pages with `$L=B`
(19 pages after the four drops). The plan's original filter stays as the variant
`planned_h3_only`. Both are in counts.csv. Scoring against stated values is therefore
partly post hoc and is labeled so in README.md.

## Amendment 4 (post hoc, after the counts above were printed; exploratory)

Two more steps were unstated and are scored as sensitivity, not as the filed rule.

- Class of a unit with several comments. Added variant `pick_rank`: the comment on the unit's
  first line outranks one before the previous paragraph's last line, which outranks a
  comment inside the paragraph. The plan's default (`last` in file order) lets a later
  comment inside a paragraph override the first-line one, which is an artifact wherever
  an older edition lacks a `<$>` that 3b has.
- Plant pair status. The plan's "both notes match the group keyword" fails on f27r in every
  edition, including 3b (note reads Asarium, not Arum), so it cannot show change. The status
  now compares each endpoint's keyword match with its own match in 3b, plus note presence.
  The identical-text column is unchanged. My keywords also add f15r (Saw/Some thistle?)
  and f66v (Primula?) and drop f27r relative to T782's groups, which the report lists.

## Amendment 5 (after reading the reviewed script, as the task allows)

After the counts above were saved (`counts.csv` rows for the default rule and variants, `units.csv`),
I read `scripts/t783_comments.py` and the paragraph reader in `scripts/t781_stars.py` for the
unstated steps, and re-implemented their reading from the description in `conv_entries`
and `conv_design` of my script (no import). Those rows are tagged `conv_t783`.
