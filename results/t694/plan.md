# T694 · Vertical echo on ordinary manuscripts in their own lines

Register before scoring [#297](https://github.com/nmoinvaz/voynich-log/issues/297).
Keep T652's full admitted list. Reproduce the ZL control and commit
the gate results before any observed comparison manuscript echo.

## Reference and measurement

Use T389's unmodified item6 and its T358/T357 core. At each noninitial
word in the lower of two consecutive lines in the same paragraph or
block, locate the covering upper word by cumulative letter or glyph
lengths plus one unit per space. Use T348's cover convention, including
its treatment of starts beyond the upper line's final word. Omit line
pairs with drawing breaks. Compare initials at offsets −2 through +2
upper words. Use Random(358) and 1,000 permutations of lower initials
within page, lower line fifth and line parity at each offset. O/E is
the observed number of matches divided by the permutation mean. The
peak is O/E at zero minus the average O/E at −2 and +2. Positive
requires peak ≥ .05 and z at zero ≥ 4, exactly as in T389.

Require the pooled Voynich through T389's loader and item6 to reproduce
19,984 central pairs, a peak rounding to .053 and z rounding to 7.1.
[T358](../t358_ZL3b-n.md) and T389 had no injected plant.
Use [T371's ZL perseveration plant](../t371/t371_ZL3b-n.md), inject
with mix zero. Recompute T371's pooled calibration on the same lines
with Random(371) and T371's 1,000 permutations. Require 3,574 matches
and excess rounding to 319. Divide excess by pair count minus expected
matches and require .0191 to four decimals. Use that published .0191
per eligible word. The original F381 entry said .0177, inconsistent
with T371's ZL file. The coordinator confirmed .0191 before this plan.

## Ordinary manuscripts

Use T652's unchanged loaders and split policies. Recover the retained
word lengths and physical page IDs through T663's adapter. Check the
source hashes, blocks, first flags, initials and retained line inventories
against T652. At each split remove only the leading fragment as in T652.
Keep first lines as possible upper lines and split at pilcrows. Never
compare across distinct blocks, even when the blocks share an image.
Keep a page's blocks together for permutations and intervals. These
offsets measure textual alignment. They are proxies for ink coordinates.

## Power before observation

For each manuscript start with fixed word widths, block and page
assignments. For the noninitial lower words in the distance-zero
pairs, sort the initials inside each T357 stratum before uniformly
permuting them. Preserve words ineligible for that exchange. Generate
20 fresh bases with Random(694) reset per manuscript, using that same
generator for the T371 injection after each base. Count detections
on the plants and report unplanted calls beside them. Keep a manuscript
only if at least 16 of 20 plants are positive. No unplanted cutoff
is specified. Keep every trial, including failures.

The gate may batch trials sharing identical geometry and the exact
T389 permutation stream. Use T357's pair collection and stratum order.
Require agreement of all five O/E ratios, peak, z and call with original
item6 on a toy and the first F1 plant. Check deliberate failures before
trusting the gate. The observed scores always call item6 directly.
Commit the frozen gate list before observed manuscript values.

## Decision and uncertainty

Show all 21 manuscripts, marking unpowered ones descriptive. Of the
passing manuscripts, none positive gives Voynich-specific against
this panel, at least a quarter positive gives ordinary, otherwise
mixed. No passing manuscript leaves the comparison untestable.

For both central O/E and peak, report descriptive 95% whole-page
bootstrap percentile intervals. Resample the original pages with
replacement 2,000 times, Random(1694) reset per text. Sum page-level
observed and exact permutation-expected matches at each offset with
page multiplicity before forming ratios. The exact expectation in
each stratum is the initial count dot product divided by the number
of pairs. These intervals isolate page variation and do not replace
the seeded T389 point estimates or their decision threshold. Show the
Voynich beside this panel and retain F464's quire-level caution.

## Post-observation sensitivity check requested on #297

The original power list was frozen at `436cef2` before scoring. The mean
planted peaks at a common copying probability were much larger than ZL's
observed peak. When the coordinator asked for a matched-peak gate, observed
values had printed and I had seen the first eight rows, F1 through D2. This
addition is post-observation. Keep the registered verdict and give a second
verdict under the following fixed rule. Do not rescore or change the observations.

Use twenty separate calibration bases from Random(2694), under the same
shuffling rule as before. Give each eligible lower slot one uniform draw
per base, held fixed across rates. Ignore the mix draw since mix is zero.
For each rate, copy the current upper initial when the uniform is below the
rate, in T371 order. Use the same 1,000 seeded permutations for the peak.
For fitting only, total the matches over those permutations using the number
of times each upper and lower slot were paired. Check against the original
batch on a toy. Check copying against T371 with the same uniforms.

Start at rates 0 and .0191. Evaluate nine successive midpoints, updating
the lower bound if the calibration mean peak is below .053 and the upper
bound otherwise. Choose the evaluated rate with mean peak nearest .053,
breaking ties toward the lower rate. Keep all evaluated means. The means
are discrete, so exact equality is not required. Flag unbracketed targets.

At the chosen rate rerun the gate on exactly the original twenty seed-694
bases. Reproduce the original random stream through the .0191 injections,
saving the state before each injection for the matched-rate copy. Verify
every unplanted result against the original. Report attained mean peaks
and both pass lists. Apply the same detection and verdict rules. Never
choose rates using detection counts or observed comparison scores.

### Interpretation and descriptive breakdown after the registered result

The coordinator specified a minimum of three passing manuscripts for the
matched comparison. Below that minimum report untestable at the ZL peak.
This affects only the post-observation check. ZL itself barely clears the
item's peak threshold. Requiring frequent detections close to the cutoff
can leave few manuscripts even with a real effect.

For the two registered positives P1 and H2, report the T371 class counts
at offset zero alongside T389's observed +1 ratio. Use T371's seeded
permutations and mutually exclusive classes in their original order.
One edit can change the initial. Also show the subset of one-edit pairs
with the same initial, so exact, same-initial one-edit and initial-only
matches sum to all central initial matches. Check against T371 on an
artificial text before measuring. This breakdown is descriptive only.
