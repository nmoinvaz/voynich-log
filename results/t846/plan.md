# T846 · Does the line fill pattern persist away from marked drawings?

[Issue 449](https://github.com/nmoinvaz/voynich-log/issues/449) at 5d1364c0.
Exploratory follow-up to T841. Only its pooled and language results are known.

Freeze T786 pages.csv ref_L A/B and ref_I for both readings. Reconstruct
T841's explicit paragraphs independently per reading, requiring identical
membership and sorted interior lengths to its frozen inventory. Classify by
the literal presence of <code>&lt;-&gt;</code> or <code>&lt;~&gt;</code>
anywhere on the paragraph's P lines including first and last.

| Page type | No mark | Mark |
|---|---|---|
| T text or S recipes | clear | excluded |
| H, B, P or C | excluded | drawing |

Commit the panel and paragraph lists before scoring. T and S within clear
are separate descriptive rows. These labels are proxies for available
space. No images are used.

Use T841's pooled mean absolute difference S over adjacent interior pairs,
its exact within-paragraph permutation expectation E, and R = 1 − S/E.
Use independent PCG64 streams seeded by [846, reading index, group index,
arm, trial, purpose] in ZL then IT, clear, drawing, T, S order. Arms are
negative, plant and measurement from zero. Trials start at one for controls,
zero for measurement. Purposes from zero are scores, exchanges and page draws.

| Setting | Value |
|---|---:|
| Control trials per primary group per reading per arm | 100 |
| Shuffles per trial | 999 |
| Lag correlation of negative / planted normal ranks | 0 / .35 |
| Minimum planted calls | 80 |
| Maximum negative calls | 10 |
| Measurement permutations per group | 9,999 |
| Page draws | 2,000 |

Before observing any group score, use only sorted lengths. Use T841 rank
plants restarting at each paragraph. Both gate arms call if lower-tail p
including ties with plus-one correction is at most .05 and R at least .10.
Stop as untestable if any primary cell misses a gate. Check breaks, group
selection, exhaustive tied permutations, reversal, bootstrap ratios and
a deliberate error. Commit the gate before measurement.

Draw whole pages with replacement independently inside each primary group,
retaining all their paragraphs. Recompute S and E per draw. Take linear
percentiles 2.5 and 97.5 for clear R and drawing minus clear R. A zero E
makes a primary inference unavailable. A descriptive row without information
is reported as such.

Persistence requires the same clear call as the gate. Drawing-confined
requires drawing p at most .05, clear upper bound below .10 and contrast
lower bound above zero. Both readings persistent supports, both confined
refutes, otherwise undecided. A positive contrast may coexist with persistence.
No causal inference. Require byte-identical replay.
