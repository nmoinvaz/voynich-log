# T704 · Long first words on continuing lines

Exploratory. [T667](../t667/tables.md) already reported First for all six readings
by section and all 21 manuscripts. Several manuscript estimates were positive,
but none had its 95% interval wholly above zero. Commit before new measurements.

## Controls and sample

Import T667 and its T663 readers. Regenerate the T667 controls and tables and
require an exact match, including all First means, intervals and counts. Use
the same First sample and require the same ordered line records. Use T663's
page, paragraph and split rules. After any incoming fragment removal, require
the first word to be readable, without advancing to another readable word.
Preserve T667's four-word minimum, continuing-line eligibility and normalization.

For each line, D is the first length minus the mean of the other lengths divided
by the population word SD of that text's original eligible continuing lines.
Keep that SD fixed, including for filters. Report the equal-line mean and T667's
95% percentile interval over 2,000 whole-page draws with replacement, seed 663.
Verify toy paragraph and opener filters, compound glyphs, singleton handling,
decision boundaries and the uniform deletion identity. Keep faults runnable
and stop before any new estimate on a failed control.

## Variants

| Label | Rule |
|---|---|
| i | Original First sample |
| ii | Exclude first lines of paragraphs according to T663's boundary |
| iii | Remove one EVA glyph from every retained word |
| iv | Exclude lines whose opener's first EVA glyph is y or t |
| v | Apply ii and iii together |

[T632](../t632/README.md) favors y and t. It disfavors ch and did not test q.
Use exactly y and t for iv. For comparison manuscripts run i and iii, removing
one normalized letter from every word. Preserve each word slot, including
zero-length remainders from one-unit words. The subtraction must cancel in D
and in every page draw, so iii equals i and v equals ii. Compute both explicitly.
Report lines removed, direct units deleted per retained word, mean original
opening length on discarded lines, and mean retained opener and other-word
lengths in raw units with their contrast and change from i.

## Decision

Only ZL decides. A variant clears both sections when both intervals contain
zero including endpoints. Call line-start forms if iii or iv clears both
and ii does not. Call display lines if ii clears both and neither iii nor iv
does. Call in itself if no variant gives either section an interval including
zero. Otherwise mixed. IT2a, GC2a and all manuscript results are descriptive.
Uniform deletion cannot isolate a prefix specific to the opener. A category
under this rule does not establish a cause.

## Correction before any observed measure

The [owner's corrected rule](https://github.com/nmoinvaz/voynich-log/issues/307#issuecomment-7947810290)
supersedes the variants above. The first process stopped inside T667's shuffled controls
before any observed D or variant. Keep the uniform-deletion identity above as an
arithmetic check only. For each line with lengths x, one less at every position
gives (x₁−1) − mean(x₂−1, …) = x₁ − mean(x₂, …). The fixed scale and page
draws preserve equality. This cannot identify an opening effect.

| Label | Corrected comparison |
|---|---|
| i | Original T667 First |
| ii | Omit paragraph or block first lines |
| iii | Delete one initial y or t on every word beginning with either glyph |
| iv | Omit lines opening with a y or t word |
| v | Apply ii and corrected iii together |

For iii and v, use original atomic EVA initials in every position. Keep zero-length
slots and original compound glyph boundaries. Keep T667's original fixed SD for
all variants. Report average direct glyph loss per word, per opener and per other
word (equal-line mean), along with discarded-line counts and raw length changes.
Check internal deletion as well as opener deletion in a toy example. The 21
manuscripts receive i and ii only, using T663's boundary rules. Keep the decision
rule, prior calibration and reproduction checks above. Graph the five ZL variants.
