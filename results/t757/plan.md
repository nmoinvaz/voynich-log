# T757 · Which panel rows depend on doubtful ZL divisions?

[Issue 360](https://github.com/nmoinvaz/voynich-log/issues/360).
Exploratory. Freeze this plan first. Commit the input inventories and
as-read reproduction before any joined measurement.

## Inputs

Use T646's original ZL3b-n file. Apply T734's comma removal to the text
of every locus including labels. Preserve markup, periods, drawing
breaks, paragraph positions, page order and all other readings.

- Full removes every doubtful space.
- Shared removes only the 261 commas at the identical glyph offsets
  marked in both readings in T744. Use the full line match and common
  cut rule there. Leave every other separator in place, even within a
  chain. Verify the selected positions against T748's native offsets.

Commit file digests, gap and token inventories, numbers of pieces and
groups merged and an A/B audit of T369's readable groups against
T734's glyph-preserving parser. Report retokenization and losses to
unreadability. Inputs remain local to the run. No transcription file
goes into the repository.

## Checks before scoring

Regenerate T646's entire as-read table byte for byte with T734's scorer
on the archived original outputs. Require every scored ZL row to
replicate. Independently rerun T734's original T369 ZL and GC script
checks byte for byte and paired estimates at published precision.
Require T744's mark inventory, the exact selected offsets and all input
hashes to match on replay. Check grouping, selection, decisions, block
pairing and failure paths on toys with runnable faults. Stop if any
check fails.

## Panel

Run T734's historical jobs on each input as a substituted reading.
Keep T734's as-read ZL baseline checks fixed in T611 and T630 and
run their applicable controls on the new reading. T358 uses the
native ZL drawing breaks. Require each job to open the substituted
file. Apply the unchanged T646 row controls, thresholds and verdicts
to all 44 scored rows. Leave L2–L4 out as T646 did.

Flag a row as dependent by the issue rule if it goes from replicates
to contradicts or not testable under full joining. Distinguish failures
of required controls from opposite outcomes. Show weaker calls and the
entire shared comparison separately. Record job completion only after
successful execution. Resume by skipping completed jobs on unchanged
inputs. Save the files needed to rescore each job.

## Ending comparison beside the panel

Retain T369's historical single-seed call for panel row 7b. Separately
apply T734's distance criterion to the joined ZL readings, using
as-read ZL as the reference. Fit each word division anew, parsing
each piece into glyphs before joining. Drop groups with any unreadable
component. Take mean R over seeds 368 through 377. Pair the twenty
T734 page deletions in original order across the original ZL, IT and
GC page blocks. Use seed 368 for each deletion. Compute the jackknife
standard error of the joined minus original difference on these
paired deletions. The full join in A meets the distance rule if its
mean is below 0.062 and the absolute change is at most one paired SE.
Section B and the shared comparison are descriptive. Report any
difference between serialized and glyph-preserving inputs.
