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
