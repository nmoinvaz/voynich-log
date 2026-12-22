# T814 stage 1: positive control — verdict control-failed

Issue #417, stage 1 (the positive control only). No Voynich page was decoded; there is no stage 2.

**Verdict: control-failed.** seg_lift plus the T423/T587 solver does not reach the fixed bar of
letter accuracy ≥ .60 in any Pliny or Italian cell. The barrier is segmentation, not letter
reading: the solver reads the same ciphers at .97–.99 when given the true word splits, but
seg_lift matches only ~.77–.84 of splits, below F728's ~88% cliff.

## Method

- Ciphers: the full-model scribes T580 and T535 (P/S/U table units, prefix+suffix halves), each
  enciphering the Latin Bible, Pliny 20–27 and the Italian Bible at the Voynich A (11,194 words)
  and B (22,996 words) sizes. Units recorded in `results/t814/units/`.
- Solver: T347 Rust anneal, 128 restarts × 1,000,000 moves, units seen 5+ times, order-5 letter
  model on the Latin Bible tail (the current model's plaintext), init noise 0.001.
- seg_lift: MDL segmentation with a per-section new-unit penalty (A=2, B=5), tuned on the Latin
  Bible only. Pliny and Italian are untouched test controls. seg_lift never sees the true splits.
- Scoring: a letter counts only where the blind word split equals the cipher's true split and the
  solved letter is right; accuracy = hits / letters scored.
- Arms: `true` = oracle splits (sanity check that the solver reads the cipher when splits are
  known); `lift` = seg_lift splits (the method under test).

## Accuracy by cell, arm and seed

| Style | Plaintext | Section | Arm | Seed 0 | Seed 1 | Seed 2 | Median | Split-match |
|---|---|---|---|---:|---:|---:|---:|---:|
| t580 | Latin Bible | A | true | 0.972 | 0.972 | 0.972 | 0.972 | 1.000 |
| t580 | Latin Bible | A | lift | 0.146 | 0.180 | 0.140 | 0.146 | 0.803 |
| t580 | Latin Bible | B | true | 0.990 | 0.990 | 0.990 | 0.990 | 1.000 |
| t580 | Latin Bible | B | lift | 0.091 | 0.115 | 0.211 | 0.115 | 0.834 |
| t580 | Pliny 20-27 | A | true | 0.138 | 0.966 | 0.966 | 0.966 | 1.000 |
| t580 | Pliny 20-27 | A | lift | 0.146 | 0.085 | 0.072 | 0.085 | 0.791 |
| t580 | Pliny 20-27 | B | true | 0.982 | 0.982 | 0.982 | 0.982 | 1.000 |
| t580 | Pliny 20-27 | B | lift | 0.101 | 0.122 | 0.118 | 0.118 | 0.826 |
| t580 | Italian Bible | A | true | 0.151 | 0.176 | 0.212 | 0.176 | 1.000 |
| t580 | Italian Bible | A | lift | 0.107 | 0.093 | 0.096 | 0.096 | 0.774 |
| t580 | Italian Bible | B | true | 0.118 | 0.154 | 0.172 | 0.154 | 1.000 |
| t580 | Italian Bible | B | lift | 0.120 | 0.140 | 0.116 | 0.120 | 0.841 |
| t535 | Latin Bible | A | true | 0.970 | 0.970 | — | 0.970 | 1.000 |
| t535 | Latin Bible | A | lift | 0.131 | — | — | 0.131 | 0.788 |

The t535 Pliny and Italian cells were not finished: the run was stopped at 39 of 72 jobs when the
decision to end T814 arrived. The t580 cells (the primary style) are complete for all three
plaintexts and both sections, and are decisive on their own.

## Why it failed

1. **seg_lift does not cross the segmentation cliff.** On every lift cell the blind split match is
   .77–.84, below F728's ~88% cliff where the solver starts to read. Accuracy sits at .07–.21
   everywhere, against the .60 bar. The `true` arm shows the solver itself is sound: .97–.99 on
   Latin and Pliny when the splits are given.
2. **The Italian cells fail even with true splits (.15–.21).** The solver's letter model is Latin
   (the current model's plaintext), so a Latin model cannot read Italian plaintext. This is a
   design flaw of the control — the Italian cell tests cross-language transfer, not the method —
   and it is recorded here rather than fixed by dropping rows. It does not change the verdict:
   the lift arm fails on Latin and Pliny too, where the language model matches.
3. **The confounded run's 0.79 B-size result was a seed artifact.** In the first run the
   segmentation seed varied with the solver seed, so the two variances were measured together.
   The fixed-segmentation run above (segmentation seed independent of solver seed) shows the true
   picture: lift accuracy .07–.21. The confounded log is kept as `solve_confounded.jsonl`.

## Conclusion

Stage 1 is control-failed by the approved rule. Claim A is covered by F772 (T538 already fit the
literal word-halves form in-sample and reached .10 of a control's gain against a bar of .5). There
is no stage 2 and no Voynich decode. The segmentation wall (F728) remains the barrier to reading
the Voynich under the table-cipher model.