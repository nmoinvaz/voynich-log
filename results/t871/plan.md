# T871 · Independent recount of T849's clear and drawing paragraph labels

Written before any check was run. Review of T849 (F935), using T846's labeling rule (F932).
The only files read before this plan were the plans and READMEs of T849, T846, T841, T794, T832,
T632, T442 and T786, plus the first lines of the IVTFF files for format. No T849, T846 or T841
script was imported or run. Scripts read afterwards (not before the recount) are listed in README.md.

## Hypothesis

T849's paragraph labels (clear, drawing, text only, recipes), its line glyph counts and its fill
reductions (clear about -22%, drawing about -40%) follow from the stated rule when recomputed
from the IVTFF files without its code.

## Stated rule, as reimplemented (`scripts/t871_recount.py`)

1. Data: `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt` (sha256 checked against T841's gate.csv).
2. Page map from ZL3b headers: language `$L` in A or B only. Panel type `$I` (T, S, H, B, P, C).
   The same page map applies to both readings (T786 reference).
3. P lines only, native order. A paragraph breaks at a page change, at a line carrying `<%>`,
   and after a line carrying `<$>` (T794 explicit mode). First and last line are dropped.
   Keep paragraphs with at least four interior lines, all nonempty. An empty interior
   rejects the paragraph. Never bridge a break.
4. Line glyph count (T832): per P line, take the first alternative of `[a:b]`, keep ligature
   `{..}` contents, drop comments `<!..>` and tags `<@..>`, drop `<%>` and `<$>`. Treat `.`, `,`,
   `<->` and `<~>` as word spaces. Concatenate the words without separators, split letter runs
   into EVA glyphs, count every other unit (`?`, `@nnn;`, anything else) as one glyph.
   EVA glyphs: benched gallows `cth ckh cph cfh`, then `ch`, `sh`, then single letters.
   The glyph table is not written in any plan. It is taken from EVA convention and is
   pre-declared as an assumption. Sensitivity variants (below) are reported separately.
5. Label from the reading's own P lines of the full paragraph, first and last included:
   marked = any `<->` or `<~>`. Page type T or S and not marked: clear (T = text only, S = recipes).
   Page type H, B, P or C and marked: drawing. Everything else: excluded.
6. Per group: pairs n = sum of (interiors - 1). S = sum of |difference| over adjacent interior
   pairs. E = exact mean absolute difference of two distinct random positions, taken as the
   sum over paragraphs of 2/m times the sum of all unordered pair differences, divided by n.
   R = 1 - (S/n)/E.

## Checks (all decided before running)

| Id | Check | Pass if |
|---|---|---|
| C1 | controls on my own code: tied toy enumerated over all permutations, reversal, no bridging across a break, empty-interior rejection, deliberate bug (bridge, drop a mark) changes the output | all pass; otherwise report control failure and stop |
| C2 | source hashes equal T841 gate.csv | equal |
| C3 | page-type census among A/B pages equals {H 127, B 19, P 16, C 4, T 6, S 25} (T846 stated) | equal |
| C4 | paragraph counts per reading and group (clear, drawing, T, S, excluded) and pages vs T846 samples.csv and T849 score.csv | equal |
| C5 | paragraph-level label for every paragraph (page, first, last) vs results/t846/inventory.csv | zero differences |
| C6 | paragraph interior glyph counts, sorted, vs results/t841/inventory.csv | zero differences |
| C7 | edges, sum, S, E, R per reading and group vs results/t849/score.csv | equal to 3 decimals (R as a fraction, e.g. .232) |
| C8 | numbers in results/t849/README.md tables and prose vs my recount and its own score.csv | equal to the printed precision |
| C9 | gap parse: no word joined across `<->` or `<~>` in the tokenization that feeds the counts | zero joins |
| C10 | set iteration in t849_*, t846_*, t841_*, t794_* does not change any output | no order-dependent output |

Verdict rule: supported if every check passes. Refuted if any fails, with a concrete case at
file:line. Undecided if a check cannot run. Control failure if C1 fails.

## Sensitivity (labeled exploratory, not part of the verdict unless the primary rule is silent)

* V1 glyphs split per word, then summed (no merge across word spaces).
* V2 one glyph per letter.
* V3 only `ch` and `sh` merge.
Reported as R deltas and the number of lines whose count changes. A variant that changes a count
only where a word space or gap mark separates two letters is listed as a case for C9.

## Out of scope

The permutation p values, the 2,000 page draws and the calibrated plants depend on T849's seeded
generators and are not recomputed. Only the labels, the line counts and R are tested.
No image data. No inference about cause.

## Erratum (added after run 1, before the verdict; the text above is unchanged)

The sentence under the title is wrong. Before this plan was written I had also read
`t849_score.py`, `t846_gate.py`, `t841_gate.py`, `t832_gate.py` (the `glyphs` function),
`t442_ivtff.py` and `vx.py`/`song_check.py` (for the EVA glyph pattern). Consequences:

* The EVA glyph table in step 4 is not independent. It matches the pattern in `song_check.py:22`
  (`cth|ckh|cph|cfh|ch|sh|[a-z]`), which I had seen. No plan states it. Sensitivity V2 and V3
  show how much R depends on it.
* The census in C3 was copied from `t846_gate.py:45-46`, not from T846's plan text. T846's plan
  says to freeze T786 `pages.csv` ref_L A/B, which includes the page fRos. C3 compared that
  census to a map built from ZL3b headers. C3b and C3c were added after run 1 to isolate the
  difference. They are exploratory.
* Run 1 had two bugs of mine in the C8 comparison (a regex with an extra group, and R rounded
  before the contrast). They were fixed and the full run repeated. Nothing else changed.
