# T1786 plan: score the merged text by held-out gain over rank matching, gated on detection (#1392)

Fixed before any value. The rule is the issue's. Choices it leaves open are marked **(choice)**.

This is a decode attempt: the issue's rule and the assigning message both say so. The runner paragraph's "Attempt no decoding of the manuscript" contradicts that and is taken as boilerplate **(choice)**. No passage is translated.

## As T1784 at 08770d0c

Imported from `scripts/t1784_lib.py`, unchanged: units, families, languages, the 300-word alphabet, q, the rank start, H, the odd/even folio split, the planted design, the no-plaintext texts, the solver build and its unchanged source.

Solver setting: T1784's winner, lambda 1, 20,000,000 moves, t0 30, t1 1. No retuning. 8 restarts.

## What is new

| item | value |
|---|---|
| planted seeds | 4, 5, 6: `1784-<language>-<seed>` **(choice: T1784's seed strings, new numbers)** |
| gate shuffles | `1784-shuffle-<language>-<seed>-<i>`, so fresh with the seeds |
| section shuffles | `1784-shuffle-<section>-<i>`, T1784's, which were never run |
| gate | detection only |
| vocabulary check | beside every H, not deciding |

## Gate and power forecast

Per language: the planted text's H above the H of Timm, Naibbe and each of its 5 line shuffles **by more than the spread over restarts**, in all 3 seeds. The spread is the larger of the two texts' spreads, as in T1784's decision rule **(choice)**. Recovery is reported and does not gate.

A language failing its gate is not scored. If all three fail, the verdict is **control-failed** and the manuscript is not solved.

Forecast: on seeds 1 to 3, T1784's smallest margin was about 4 times its spread, so the gate is expected to pass. It shows that a perfectly planted word cipher would be detected. It does not show that a partial or noisy one would.

## Scored texts and decision

Per passing language and Currier section A and B: the section (V), V cut to Timm's length against Timm, Naibbe laid on V's folios, and 5 line shuffles.

* **Supported** (a candidate only, needing an independent reader): in some scored language and section, V's H exceeds the H of Timm, Naibbe and each of the 5 shuffles by more than the spread.
* **Refuted:** in every scored language and section, V's H is at or below the best of its 5 shuffles.
* **Undecided:** otherwise.

## Vocabulary check

Beside every H, for every text:

* the share of held-out tokens keyed;
* H with the text cut to its 200 commonest families of the fitted folios. The issue can be read two ways, so both are reported **(choice)**:
  * **refit:** the other families are unknown, and the key is solved again for 200 families;
  * **same key:** the 300-family key is kept, and H is taken over the pairs among the 200.

Neither changes the verdict. A Voynich result that holds at 300 and not at 200 will be reported as resting on vocabulary.

## Assignments

The 30 commonest families of the best scored language and section, from its odd-folio fit. Best is the largest smallest (margin - spread), as in T1784.

They are **unverified**, and **the objective prefers wrong keys**: the solver's score rewarded a key other than the planted one, and T1784 recovered .31 to .48 of a planted text. T1784's reset comparison favored the solved key, so it does not by itself show where the objective peaks.

## Runs

Gate and score each run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs must be byte-identical. At most 2 solver processes, nice 10. Before any solve, the self-test checks that the start is the rank key and that the new solver input equals T1784's at 300 families.
