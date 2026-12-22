# T654 · Initials at the two ends of a line (#263)

Use T653's ZL inventory of paragraph lines in A and B, T442 tokenization,
T637 conversion, complete-word readability and EVA initials. Keep the same
page and numeric line identifiers. Partition by membership in T653's
aligned test, including its requirement for a readable later word. Determine
membership without testing agreement. Never drop words and renumber.

On each side of the partition require all three original first words and
all three original last words readable. Compare only initials. The last
word is each reading's own last token even when counts differ. Keep a
single-word line if eligible and note how often this occurs. Also show
the unequal-count subset with at least two tokens per reading separately.
Compute the paired first-minus-last agreement gap in percentage points.
Pool A and B for the decision. Report each section and both partitions.

## Controls before comparing excluded lines

Check synthetic right alignment with mismatched counts and unreadable
tokens. In the ZL inventory with both ends readable, ZL against itself
must give perfect agreement at both ends. Use Random(654), twenty paired
trials, sampling without replacement 5% to the nearest integer. In a copy,
replace the selected first glyphs by different ones sampled from the same
section's line-opening frequencies, conditioning out each old glyph.
For line-first replacements require a drop of at least four points in
20/20 trials. For replacements among all readable words on the same lines
require an absolute gap below two points in at least 18/20. Preserve both
ends' new value if the word is the same. Also require the T653 included
line count and the same positive sign for the pooled included first versus
last gap as for the published first versus later gap. Stop on any failure
before comparing excluded endpoints. Keep deliberate mutations runnable.

## Decision

Use T653's page bootstrap unchanged, including Random(653), 2,000 draws
and the linearly interpolated percentile interval. Each eligible line
contributes one opening and one last word to the page's counts.
On the excluded group alone call less reliable if the gap is at most −5
points and the 95% interval excludes zero. Call as reliable if the entire
interval lies in [−3,+3] points. Otherwise undecided.

Also give the fraction of all ZL lines with a readable original opener
in every reading and T632's six later-line shares on all such unanimous
openings. Use T653's baseline, reproduce the all-unanimous counts and
compare with T632 at its relative 20% tolerance. These comparisons do
not change the main decision. Agreement alone cannot identify errors
shared by all three readers.
