# T503 plan: sheet revisions that favor parts already common

Fixed before any scoring. Nothing has been run for this task.

## Hypothesis (the scribe's process)

The scribe composes as in T467 and, for a new quire, copies his old sheet and alters some rows by one glyph, as in T498.
When he alters a part he reaches for what he already writes often: the altered form he picks is one already standing on
many rows of the sheet on his desk. The sheet drifts without its word stock swelling.

## Design

As T498 (`results/t498/plan.md`): a new sheet at each new quire, each made from the one before; round(200 r) rows per
column overwritten; the source is the picked row or a neighbor; the candidates are the source part's legal one-glyph
edits (every adjacent glyph pair seen in that column of the first sheet). j = 0.5, s = 0.4, jump; T467's chart; seeds
455-459; r in {0.05, 0.1, 0.2, 0.4, 0.7, 1.0}.

One change, the draw among the candidates:

- **Weight** = the number of rows of the same column, on the previous sheet, that already hold the candidate part.
  The empty part counts like any other part.
- **Fallback** when every candidate is new (no row holds any of them): a uniform draw among them, as T498.
  So a new part appears only when the scribe has no familiar form one glyph away.
- No legal candidate: the row is left as it is, as T498.

## Controls (run and reported first)

1. Harness: Timm misses 7 traits in layout A and 4 in B.
2. r = 0 reproduces T467: its misses, and its 6 saved texts byte for byte.
3. Weighting off at r = 0.1 reproduces T498's 10 saved texts (A and B, seeds 455-459) byte for byte.
4. Legality: every word splits into a prefix, core and suffix of the sheet in use (all runs).
5. T498's progressive control, rerun: drift rho > 0.15 at some r in at least 4 of 5 seeds, A layout.

Any failure: control-failed, and nothing further is scored.

## Choice and scoring

Drift "matches" in a layout when the trait matches (rho >= 0.1 and p < 0.01) in at least 3 of the 5 seeds. Misses are
T448's 12 traits, median over 5 seeds. r is chosen on A: among the r whose drift matches, lowest median misses, then
lowest mean, then lowest mean distance in bands. B is scored once, with the chosen r.

If no r matches drift on A, B is not scored. For description only, the r with the highest median rho on A is shown.

## Decision rule (from the issue)

- **favored** if drift matches in A and B, the chosen r's median drift rho on A is within 25% of Voynich A's (+0.267,
  so 0.200 to 0.334), and median misses are at most 4 on A and on B;
- **refuted** if every r that matches A's drift has median misses of 6 or more on A. If no r matches A's drift, this
  holds with nothing to check, and the verdict is also refuted;
- otherwise **undecided**.

## Determinism

The drift trait depends on set order, so every run uses `PYTHONHASHSEED=0` with `python3 -P -s -B` (not `-I`, which
ignores the hash seed).

## Descriptive only

Types per 10k tokens beside Voynich and T498; `gates.py` edge excess, singleton share and h2 at equal token counts (seed
455); distinct parts per column on the last sheet, weighted against uniform.
