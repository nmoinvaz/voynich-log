# T1131 · Are ten-label groups unusual among multiples of five?

Exploratory after T482 and T1125. T495 published the page sizes.
No new outcomes before the gate. Use ZL3b and IT2a on the twelve
ZL zodiac pages. No solver (revision 73d38a1c).

Keep each page's label total N, number of groups k and number m of
groups divisible by five. Every ordered composition of positive integers
satisfying these constraints is equally likely. No order or positions
are fixed. Use integer dynamic programming over the remaining labels,
parts and required multiples. Convolve the distributions across pages.
D counts groups of size ten. Report the minimum possible D, every page
forcing a ten, the exact mean and the upper tail including ties at eight.
Keep forced groups in both the observation and null. Removing their
constant contribution is equivalent. Page draws are independent.

Require agreement with T495 sizes on all twelve pages, T482b counts
of fifteen multiples of five and eight tens in each reading. Require
the exhaustive small composition comparisons, forced and unforced
examples, a planted excess of nonforced tens and a failed mutation
before scoring. Commit the gate first.

Conditional excess supported at p <= .05 in both readings. Otherwise
undecided because the test has no fixed power guarantee. No change to
F561 or inference about the reason for grouping.
