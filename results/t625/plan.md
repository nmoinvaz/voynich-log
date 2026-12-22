# T625 · Seven-paragraph recurrence in the star section

For #35 part 5 use T385's paragraph reader, section S in transcription order, separately
for ZL and IT2a. Test a seven-step recurrence in the first readable word of each paragraph
and in its T386 core (remove both outer glyphs, no core for short words). Keep short words
as gaps, preserving paragraph indices. No assignment of a word to a planet is tested.

For each representation count exact matches seven paragraphs apart. Include page crossings
and report crossings separately. Null draws shuffle the paragraph openings within each
page, preserving page-specific vocabularies, counts and lengths in paragraphs. Shuffle both
representations together. Report the mean, SD, upper-tail plus-one p and observed count.
Use 4,999 draws per transcription. The test uses one prespecified period. A signal needs
p ≤ .005 for the same representation in both transcriptions. If all p > .05 report no
detected recurrence, otherwise undecided. This does not rule out changing forms, other
periods or page resets. A positive result establishes recurrence only.

Controls before scoring. For each transcription first scramble within page and overwrite
112 consecutive openings at a random offset with 16 repeats of seven distinct invented
words. Test both fixed words and the same cores with randomized outer glyphs. Require
at least 9/10 successes at p ≤ .005 in each corresponding representation with 399 null
draws. Scrambled layouts alone must have ≤ 2/20 false hits in either representation
combined per transcription. Require enough paragraphs and a toy example with a known
cross-page match count. A mutation that removes the planted repetitions must fail.
Stop on control failure. Keep all seeds deterministic and publish their values in code.
