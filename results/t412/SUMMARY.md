# T412: new structure inside the word

Archive revision 816e49d8. Every Voynich cell on ZL and IT2a, Currier A and B. Scripts in `scripts/t412*.py`, results in `results/t412*/`.

| Sub-test | Question | Verdict | Key numbers | Controls | Caveats | For the log |
|---|---|---|---|---|---|---|
| T412a | Is line-initial `y` the line-start form of `o` or `qo`? | control-failed | Voynich not scored | Latin A plant (d -> s) ran out of line-initial d (rate capped 1.00): source won 57% of reps, bar 95%; negative controls clean | Plant strength was not checked before the run | The line-start `y` test could not be scored: the Latin plant could not reach its strength in A lines. |
| T412a2 | Same, plant fixed (Latin e -> m, German d -> m) | refuted (post hoc control fix) | `o` wins 0-2% of reps, `qo` 0-2% (ZL/IT2a, A/B); identity vs best other +.01 / -.01 / +.02 / -.03, all intervals across 0; best other `k` (A, 34-38%) or `l` (B, 55-64%) | Plants found 100% at the Voynich's tripling strength (Latin, German, A and B); no false alarm among 24 unplanted letters | Plant redesigned after T412a failed and its Voynich numbers were seen; Voynich rule unchanged | Line-initial `y` is not a line-start shape of `o` or `qo`: the rest of a line-initial `y` word looks like neither, while a planted letter swap at the same strength is found every time. |
| T412b | Is an e-run's or i-run's length spelled with the word or counted apart from it? | e: partly free (A, B); i: partly free (A), counted (B) | Frame share R: e .13-.17, i .14 A / .09 B; natural double letters .58-.77; half-redrawn Latin .12; Timm .09-.10; Naibbe .24-.27 | Free plant -.004, half plant .124, natural >= .5: pass | Bar "counted" (R <= half plant) sits close to e's R; transcribers disagree on 0.3% (e) / 1.8% (i) of run lengths, too few to explain it | The rest of the word fixes only 9-17% of an e-run's or i-run's length, against 58-77% for double letters in Latin, Italian and German: the scribe counts out e and i strokes nearly apart from the word, as Timm's copy-and-change generator does. |

## Exploratory notes

- T412a2: line-initial `d` matches mid-line `d` in A (identity wins 100%), mixed in B (79-90%).
- T412b: given the frame, the run length does not follow the line end, the next word or the previous word (|z| < 3), but in B it drifts by page (e z 6.8-7.0, i z 13-16). In A the drift is small (z 0.9-2.0).
