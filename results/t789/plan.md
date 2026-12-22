# T789 · Sensitivity of T782 to the arum assignments

[Issue 392](https://github.com/nmoinvaz/voynich-log/issues/392).
Exploratory. Both earlier results are known. No new verdict.

| Set | Scored pairs | Change |
|---|---:|---|
| a | 14 | Reproduce both archived T782 token scores and gates first |
| b | 13 | Restrict to literal support in the T783 scored matrix |
| c | 12 | Remove the remaining arum pair from b |

Import the unchanged T782 module. Obtain candidate groups from its
make_pairs function and filter its scored edges. Require exact agreement
with T783 for each set, including the single dropped f27r–f42r edge
in b. Retain only endpoints of surviving edges in each sampled group.
T782's full GROUPS remains unchanged for control exclusions so removed
pages cannot enter the control pool.

Use the original null_matrix, gate_one and score_one on tokens with
no top-word removal, using T782's seed, draws, alpha per reading and
plant and false-call bars. Recompute the matched null for each set.
Require the unfiltered gates and complete token blocks to equal the
archived results for both readings before either restricted score.
Report failing rows descriptively. Check that a restored unsupported
edge and an altered archive value stop the procedure.
