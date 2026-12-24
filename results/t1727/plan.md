# T1727 plan: recount of T801's "eight producers read IT2a's own paragraph marks"

Review only. Python standard library only. Not read before the counts are saved: any t801 or t794 script.
Read: results/t801/*, results/t794/* (reports, plans, csv) and the T801, T794, F903 rows.
Solver: not used (`git log -1 --format=%h -- solver` = 0a8cf33b, VOYNICH_APPROX unset).

## Hypothesis
T801's values follow from its stated rule when recomputed from the IT2a file alone.

## Targets (from T801 README, items.csv, audit.json; fixed now)
| id | value | row type |
|---|---|---|
| D1 | IT2a P lines 4,118; on A/B pages 4,023; off A/B pages 95 | deciding |
| D2 | T625 reader reads 4,117 IT2a P lines; skips 1 (f67r2.51) | deciding |
| D3 | paragraphs: S reader 746, T625 reader 774, E reader 744; E heads A 253, B 491 | deciding |
| D4 | T625 section S paragraphs 298 | deciding |
| D5 | role differences IT2a roles vs T794 `lines.csv` IT2a roles: S 0, E 0, T625 1 (f67r2.50 last vs middle, outside section S) | deciding |
| D6 | control, ZL3b read by the same readers vs IT2a roles: S 133 of 4,022; T625 133 of 4,116; E 139 of 4,023 | deciding |
| D7 | ZL paragraphs: S 712, T625 740, E 710 | deciding |
| D8 | IT2a paragraphs with the same line set as a ZL paragraph: S 648, T625 675, E 644 | supporting (T801 labels it exploratory) |
| D9 | T705 breaks 550 (same-page unit starts; T794 has 516 for ZL3b); T658 within-paragraph links 3,277 | supporting |

Not recounted (need word-level or glyph semantics outside the stated rule): q above ch 62, T707 edge counts 717/648/1,420/492,
T760 pairs 136/409, T767 626, T774 434, T775 3,265. Listed as not rebuilt, not as failures.

## Tolerance
Every deciding value is an integer count from one file. Exact match required. There are no draws and no shuffles.
Hash-order: lists and dicts in insertion order only. Run over PYTHONHASHSEED 0 to 4 and require identical output.

## Readers (rebuilt from the report text)
* S (T658, T705, T707): P loci on pages whose `$L` is A or B. Unit starts at `<%>`, locator `@`, or a page change. Ends ignored. Mode start-only.
* T625: all P loci; lines with no word skipped; starts as S. Section from the page's `$I`. Mode start-only.
* E (T760, T767, T774, T775): P loci on A/B pages. Unit starts at `<%>`, a page change, or after a line with `<$>`. Mode explicit.
* Roles, precedence only, first, last, second, middle. A two-line unit's second line is last.

## Unstated steps (taken from the reports; each is a plan defect, not a failing check)
| step | my convention | basis |
|---|---|---|
| page identity | folio token before the first `.` of the locus | T794 plan "folio panel" |
| line type | only loci typed `P` (second letter of the locator, e.g. `+P0`); `L` labels excluded | T794 "numeric P locus"; 4,118 P lines |
| word, T625 and S reader | split text on `.` and `,`; delete `<..>` markup; a token counts if it fully matches `[a-z]+` | items.csv "no [a-z]+ word" |
| `{..}` | variant V1 keep raw (token fails); V2 delete the braces and contents; V3 keep letters, drop `'` | task note on the pre-T796 loader |
| `[a:b]` | V1 raw (fails); V2/V3 keep the first alternative | same |
| `?`, `-`, `<->`, `<~>` | `?` stays in the token (token fails); `<->` and `<~>` deleted, so the pieces join | f67r2.51 `dacsa?ry?` must fail |
| `fRos` | treated as any other page; read only if its header has `$L=A/B` | none stated |
| `@` locator | any locator character `@` on a P locus starts a unit | "start `<%>` or `@`" |
| ZL control line match | same folio.number locus in both files; compare roles where the line is read in both | T801 control wording |

IT2a has no `{`, `[` markup (checked after the counts), so D1 to D5 do not depend on V1 to V3. D6 and D7 may. For those I report each variant and judge
under the variant that reproduces; the others are shown beside it.

## Controls (run and saved before IT2a is scored)
1. Synthetic IVTFF text with known roles: only, first, second, middle, last, `<$>` without a following `<%>`, `@` start without `<%>`, page change,
   a `$L=C` page, a label line, a no-word line. Expected role lists are written in the script. Any miss stops the run.
2. Planted merges: in an in-memory copy of IT2a, delete the `<%>` and the preceding line's `<$>` and any `@` at k = 25 chosen non-page-first unit starts
   (random.Random(1727)). Paragraph count must fall by exactly k in the S, T625 and E readers.
3. Self comparison: roles of IT2a read twice give 0 differences.
Positive control passes only if all three hold. If one fails, IT2a is not scored.

## Verdict rule
supported: D1 to D7 all match exactly, controls pass, and the T801 call (none of the eight arms takes ZL boundaries) follows, in that each reader's
roles on IT2a differ from ZL-read roles by about the logged 133/139 and from IT2a's own T794 roles by 0, 0, 1.
refuted: any deciding value differs, with the locus.
undecided: a check cannot run. D8, D9 and the code check below do not decide.

## After the counts are saved (non-blind, labeled)
Read the eight producers' scripts only for the path of the IT2a file they open. Compared with the logged claim "each arm opens only IT2a-n.txt".
