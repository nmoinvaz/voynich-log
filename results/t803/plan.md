# T803 plan: which refuted findings since F705 lack a power gate at the size they rule out?

Records audit. Nothing is rerun, no score, gate or solver is run, and findings.csv is not edited.

## Hypothesis

Some findings logged as refuted from F705 on have a gate that was missing, failed, sized apart
from the claim, or committed after the score. A refutation needs a test shown able to see the
effect it rules out (archive AGENTS.md, "Before testing a claim", line 39).

## Units

Every row of findings.csv from F705 on whose verdict column is exactly `refuted` (26 rows, found
by script). Other verdicts are not audited.

## Fields recorded per item

Plant gate present; plant size; claimed size; detection rate and bar; gate committed before the
score; rule amended before scoring; which files and lines say each.

## Fixed definitions (written after reading the findings.csv rows and before assigning any class)

* Claimed size: the effect size in the item's own decision rule that the refutation excludes.
  If the rule names none, the size the finding text says it rules out. If neither, the size of
  the observed interval or margin the finding states.
* Gate: a positive control that plants or generates the effect and counts how often the test
  finds it. A control that only reproduces earlier numbers, checks code, or runs with the true
  key is not a gate for the claim. A solver run given the true answer counts as a gate only if
  it shows the search can find a key of the kind ruled out.
* Plant size matches when within 10% of the claimed size, or at the claimed size by the
  decision rule's own scale.
* Bar: the rule's detection threshold (for example 16 of 20).

## Classes (one per item, first match down this list)

1. no gate: no positive control of the effect exists in the folder.
2. gate failed: a gate exists but missed its bar, or the finding says the control failed.
3. gate after the score: the record shows the gate or its rule fixed after the score was read.
4. backed only at a larger size than claimed: the gate passes, but the plant is larger than the
   claim by more than 10%, or a later fair gate (T739 binomial plant, T743) puts detection of
   the claimed size under 80%.
5. backed: gate present, passes, sized to the claim, committed before the score.

Evidence on order. The archive's git history is absent here (~/w406 holds one base commit,
~/v/vr has no .git). Order comes from commit hashes quoted in plan.md, README and findings.csv,
from done.* run stamps, and from the stated file order. Where none shows it, the row says
"order not shown".

## What would favor the hypothesis

At least one item in classes 1 to 4. What would refute it: all 26 in class 5. No abstention
rule is needed since no statistic is scored.

## Exploratory

Anything not named above (secondary flags such as the T779 or T743 reads, notes on the control
type) is exploratory.

## Addendum: written during the audit, after reading the folders and before the classes were tabulated

Five of the 26 refutations are direct readings of a generated text against a band (a generator
family "cannot make" a trait; F764, F776, F777, F792, F794). The score is measured, not
inferred from a p value, so a plant gate does not apply. They get class 6, with the scorer's
reproduction on the manuscript and any positive control noted. One refutation (F890) refutes
a premise by reading code and scores no statistic: class 7.

Matching refinement. A plant counts as matched to the claim when it is within 10% of the claimed
size, or the claim is excluded by an interval (the gate then only checks the null's
calibration), or the plant is the smallest one able to cross a threshold rule. Class 4 also
covers a gate whose scope is narrower than the claim (the "scope" kind).

Evidence cited per item is found by the script from quoted text, so each file:line was checked
to exist. Line numbers are 1-indexed lines of the cited file.
