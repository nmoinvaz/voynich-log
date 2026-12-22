# T633 · Do one-off spellings on the same page resemble one another?

Fixed before scoring #242. The claim concerns a concentration of one-glyph variants among
T622's selected words. This test cannot assign those words a meaning or a role.

## Selection and statistic

Use T622's B paragraphs, word counts, eligible later-line positions, E1 ranking and tie seed
unchanged for ZL3b-n and IT2a-n. Run its test and read the selected records and exposure at
return. Match the published eligible totals, selected totals and clustering p values in both
frequency classes before interpreting. Compare the highest 5% of one-offs, and separately
the highest 5% of tokens with full-B type count 2–4.

Count unordered token pairs in the same illustration section, split by same or different page.
Report all pair counts and exact one-edit counts in both groups. As in T448, work in vx glyphs.
An insertion, deletion or substitution counts. Identical copies do not. Use the count of same-page
one-edit pairs as the statistic. The number of one-edit pairs within sections stays fixed.

For each reading and class, use Random(633) and 2,000 independent draws of eligible positions
without replacement within each illustration section, assigning selected tokens in rank order.
Shuffle among all eligible mid-line positions after paragraph first lines as in T622.
Upper p is (1 + draws at least observed) / 2,001. Favor the hypothesis at p < .01 in both
one-off readings, refute it at p > .2 in both, otherwise call it undecided. The other class
is descriptive. Both readings cover the same manuscript.

## Controls before scoring

Run the full ranking and placement test on synthetic paragraphs, 20 seeds starting at 63300.
Forty pages in one section have 31 background one-offs per page in matching surroundings.
Use repeated glyphs to keep background words at least two edits apart. On ten randomly selected
pages add two unique variants of one base word, changing the same interior glyph to two distinct
letters on a page and a different position on each page. Put them between two matching neighbors
common as a pair in first lines, unlike the usual neighbors of those word edges. The plant tests
a strong, readily ranked signal. Require all ten planted pairs among the selected one-offs and
p < .01 on at least 18 of 20 runs. Also move one member to the next planted page in a cycle.
Require no detections in that arm. Stop before manuscript scoring if the controls fail.
