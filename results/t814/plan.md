# T814 plan: can the Voynich be read under the table-cipher model?

Issue #417, branch `runs/i417-t814`, worktree `~/Source/voynich-log-wt/t814`. Runner macmini. This plan is fixed before any solve. No Voynich page is decoded until the coordinator approves.

## Question

Does a table-cipher key fitted on part of the Voynich text read a held-out part as a natural language, and does it read that held-out part better than (a) the same text with words exchanged within page and (b) Timm's generated text?

## 1. The system tried

The current model (STRUCTURE.md, T509–T617): a scribe enciphers **Latin** with Naibbe-style tables. Each plaintext letter or letter pair becomes a whole cipher word, or a prefix half plus a suffix half, drawn from tables keyed by the word's first glyph. Key and plaintext are recovered from the text itself. Two tiers, run in order:

- **Claim A — the literal form** (the issue's parenthetical): each word is one clean table unit (one letter) or two halves (one letter pair); the pen may lift between the halves, but a written word is always one or two units. This is Greshko's Naibbe family. Prior blind read of Naibbe: .907 (F772). This is the primary, registered test.
- **Claim B — the full current model** (T580/T535): adds run-on words (a word can reach a third half-unit with probability x), dropped spaces (run-together words), per-quire edge-keeping table revisions and the nearest-card habit. Written words are therefore not always one or two table units. Prior blind read of this cipher by the same machinery: .132, against .990 with true splits (F666). This tier is registered separately; if its positive control does not reach the stated accuracy, that tier is control-failed and no Voynich decode is scored under it (the issue's rule).

Latin is the language model throughout (the current model's plaintext). Pliny's plant books and the Italian Bible are control plaintexts only, not Voynich models.

## 2. Method

Reuse the repo's machinery unmodified where it exists; new code only as `scripts/t814_*.py`.

- **Segmenter.** Claim A reuses T423's MDL word-halves segmenter (`seg_mdl`), the one that read Naibbe at .907. Claim B adds one new, structure-informed segmenter (`seg_lift`, in `scripts/t814_seg.py`) that puts a split before a closing unit *only where the model's pen-lift says a half-unit boundary can fall* — a prefix half ending in a word-final glyph and a suffix half beginning at the next word-internal position — seeded from MDL. It never sees the true splits.
- **Solver.** `solver/target/release/anneal` through T423/T587's job plumbing (`t423_halves_solve.naibbe_job`, `t587_solve`): order-5 backoff letter model on the Latin Bible "tail", 128 restarts × 1,000,000 moves, units seen 5+ times, init noise 0.001 (T538/T587 budget).
- **Key recovery.** On training pages the solver assigns a letter to every unit type (the key) and freezes the segmentation. **Holdout is never fitted**: the frozen key and segmentation are applied to held-out pages and only scored there.

## 3. What counts as a reading

- **Positive control (fixed before any Voynich decode).** The method must read a cipher of the claimed system built from a known text at the Voynich section's size, at letter accuracy ≥ .60 (T423's bar; expected ~.90 for Claim A). Claim A controls: Latin Bible (registered, both A and B sizes), Pliny's plant books (B size), Italian Bible (B size). Claim B control: the actual T580/T535 B-seed text, accuracy ≥ .60; anything below means claim B is control-failed.
- **Voynich held-out.** With the key and segmentation frozen from training pages, the held-out pages must decode as running Latin and beat both negative controls. Measured as the repo's gain share: `G = (held-out real LM score − held-out exchanged LM score) / (held-out control score − held-out exchanged control score)`, bar **.5**, with an additional **.2 lead** over the next language (T351/T423's rule). A reading counts only if held-out G ≥ .5 and exceeds G on Timm's text at matched size and on the word-exchanged Voynich, and the decoded stream reads as an unbroken letter text, not a word list.

## 4. What refutes it

- **Control-failed**: any positive control below its stated accuracy, reported before the Voynich is scored.
- **Held-out fail**: with the frozen key, held-out G < .5, or held-out G does not beat both negative controls by the fixed margin.

## 5. Controls and holdout

| Control | Content | Purpose |
|---|---|---|
| Positive | Latin Bible, Pliny book 20–27, Italian Bible, enciphered by the claimed tables, at A (11,194 words) and B (22,996 words) sizes | the method reads the claimed system |
| Negative 1 | Timm's generated texts (`results/t795/texts`, 20 seeds), poured into the Voynich layout at matched size | no reading of a no-message generator |
| Negative 2 | Voynich with words exchanged within page | no reading once word order is destroyed |

**Holdout.** Every fourth page in folio order within each Currier section, in ZL3b (primary) and IT2a (check): ~28 of 114 A pages and ~20 of 82 B pages held out, the rest fit. The rule is fixed here, before any page is looked at. The key, segmentation and every hyperparameter are frozen and committed before any held-out page is decoded.

## 6. Freeze-and-commit sequence

1. Commit `plan.md` and `plan.sha256` before any solve.
2. Run and commit the positive controls; stop on control-failed.
3. Fit on training pages; commit the frozen key, segmentation and hyperparameters.
4. Only then decode the held-out pages.
5. Report every attempt, failed ones included, with a closing comment and `hc send`.

## 7. Budget and environment

At most 4 processes at `nice -n 10`; `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=VECLIB_MAXIMUM_THREADS=1`. No new downloads: all plaintexts and controls are already in `dl/` and `results/t795/texts`, so `sources.md` records that fact, or lists any URL and sha256 the moment one is needed. Never print or copy a token.

## 8. Stops

A regenerated cipher text differs from its stored copy; a positive control reads below its stated accuracy; a solve exits non-zero; the adapter check fails.

## What prior work already says (context for the coordinator)

T538 (F772) ran the word-halves pipeline on the Voynich and found no language (best share of a control's gain .10 vs bar .5). It did **not** do the issue's frozen-key, held-out cross-validation. T587 (F666) showed the full current-model cipher reads at .99 with true splits but .13 blind, and the barrier is segmentation (F728: a cliff at ~88% of words split right; MDL gets 69–72%). The joint re-splitter (F675) and the lattice annealer (F759) do not close it. T814's new content is therefore: (a) the frozen-key holdout with both negative controls, which no prior task ran on the Voynich, and (b) the registered Claim B control with a structure-informed splitter, which is expected to be control-failed and reported as such.