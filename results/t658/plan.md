# T658 · Directed opening pairs (#267)

## Frozen procedure

This first commit precedes any count. A second commit will append the
eligible ZL pairs and expectations before any observed count. The screen
uses only fixed slots and the unordered inventory of middle lines. After
T643 loading through T644, sort the middle slots immediately for screening
and calibration. Keep the first, second and last lines of each paragraph.
Pool Currier A and B. Use ZL3b-n, IT2a-n and GC2a-n through T637.

Use q, ch, sh, o, d, y, s, t, k, p, f, other. Assign ckh, cth, cph and
cfh to k, t, p and f respectively. Test every ordered pair of different
classes with exact expected count at least 5 on ZL. Use the same list in
each reading. Calculate expectations by multiplying opening probabilities
for fixed and exchangeable slots. Two middle slots draw without replacement.
Check every eligible mean against the exact count distribution.

For each pair encode the two classes and everything else as T643 does.
Use its exact forward marginal from conditional_tables, omitting paragraphs
that cannot contain either ordering. Report inclusive upper and lower tails.
Double the smaller tail, cap at one and apply T414's Benjamini-Hochberg
procedure at .05 within each reading. Give T644's upper orientation p
conditional on each paragraph's number of neighbors beside the tests.
Only the two-sided forward test decides. A replication passes in ZL and
GC with the same sign relative to each mean. Show IT2a separately.

## Controls

Use ZL for calibration with Random(658). Keep paragraph inventories and
fixed slots unchanged. Run short exact enumeration and known BH fixtures.
Require q above ch and its reverse to reproduce T643 and T651 (63/23 in
ZL and 62/25 in GC) before scoring the full set. Keep mutations runnable.

On 20 sets of unplanted shuffled paragraphs, at least 18 must give zero BH
discoveries. For the paired positive control choose three distinct random
pairs per trial among those individually able to reach their own rounded
mean plus 26. Use within-paragraph swaps of middle lines to raise a target
by one without changing the other two counts. Randomize target order and
eligible swaps. A triple is jointly feasible if this procedure reaches all
three targets. Retry infeasible triples up to 100 attempts per trial, with
no selection on test outcomes. Record attempts. Require all three enriched
pairs to be detected in at least 18/20 trials and at most one additional
discovery on average. Withhold manuscript scores and exit nonzero on failure.

For the separate issue power check restart Random(658). For every eligible
pair plant just that pair at 1.70 times its ZL expectation, 20 draws, and
apply BH over the whole list. Use T643's uniform conditional sampler, then
fill remaining middle slots with the other classes in random order within
each paragraph. Round targets to nearest integer, halves up. Mark unreachable
targets as zero recovery. A detection must pass BH in the planted direction.
Report all rates, including failures. A fixed target fixes that pair's raw
p, but the other pairs and the step-up cutoff can vary across draws.

## Decision

Call spread at 16 or more replications. Call few at eight or fewer if
o above q, q above ch, q above sh and d above q are among them and at
least 16 eligible pairs recover at least 16 of 20 single plants. If only
this last power gate fails call undecided, underpowered. Otherwise call
between. The readings share pages and the GC conversion used ZL and IT2a.
This checks transcription robustness. Selection of the four named pairs
preceded this survey.

## ZL eligibility list

Eligibility uses unrounded exact expectations.

| Above | Below | Expected |
|---|---|---:|
| q | ch | 37.105852 |
| q | sh | 31.810093 |
| q | o | 73.107263 |
| q | d | 76.313960 |
| q | y | 63.903512 |
| q | s | 60.717755 |
| q | t | 18.095553 |
| q | p | 7.317992 |
| q | other | 13.375498 |
| ch | q | 24.673219 |
| ch | sh | 7.893874 |
| ch | o | 15.900895 |
| ch | d | 14.862162 |
| ch | y | 11.971259 |
| ch | s | 11.790726 |
| ch | t | 6.731911 |
| sh | q | 31.612380 |
| sh | ch | 7.536190 |
| sh | o | 24.331590 |
| sh | d | 24.862913 |
| sh | y | 22.395457 |
| sh | s | 18.591900 |
| sh | t | 10.275304 |
| o | q | 93.410137 |
| o | ch | 20.096689 |
| o | sh | 26.103310 |
| o | d | 58.313654 |
| o | y | 89.326429 |
| o | s | 50.435718 |
| o | t | 27.019498 |
| o | other | 11.470466 |
| d | q | 87.425266 |
| d | ch | 16.516940 |
| d | sh | 27.088092 |
| d | o | 64.800248 |
| d | y | 88.360366 |
| d | s | 65.194811 |
| d | t | 37.844827 |
| d | p | 8.035791 |
| d | other | 17.522616 |
| y | q | 52.556588 |
| y | ch | 19.098935 |
| y | sh | 26.832835 |
| y | o | 73.884380 |
| y | d | 89.069491 |
| y | s | 39.273779 |
| y | t | 38.297814 |
| y | other | 12.375441 |
| s | q | 59.508787 |
| s | ch | 9.044193 |
| s | sh | 18.386454 |
| s | o | 29.938614 |
| s | d | 55.062181 |
| s | y | 38.169963 |
| s | t | 24.939466 |
| s | p | 8.003066 |
| s | other | 9.962663 |
| t | q | 29.876979 |
| t | sh | 13.461173 |
| t | o | 63.449503 |
| t | d | 75.783180 |
| t | y | 76.536021 |
| t | s | 34.767758 |
| t | p | 5.486580 |
| t | other | 12.536601 |
| k | sh | 5.237931 |
| k | o | 24.207863 |
| k | d | 32.048004 |
| k | y | 20.430523 |
| p | q | 25.511465 |
| p | ch | 10.718998 |
| p | sh | 10.099509 |
| p | o | 78.521612 |
| p | d | 84.014246 |
| p | y | 72.375683 |
| p | s | 45.401551 |
| p | t | 25.219156 |
| p | other | 5.287446 |
| f | o | 7.739094 |
| f | d | 10.325359 |
| f | y | 5.665916 |
| f | s | 6.229102 |
| other | q | 13.364812 |
| other | sh | 5.340331 |
| other | o | 6.764971 |
| other | d | 12.782895 |
| other | y | 13.768782 |
| other | s | 6.615898 |
| other | t | 6.291183 |
