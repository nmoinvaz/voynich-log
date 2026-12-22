# T507 plan: revisions that favor common parts and now and then coin a new one

Written before any scoring.

## Scribe's process

As T503 at r 0.2: at each new quire the scribe copies his sheet and alters rows by one glyph, reaching for forms he
already writes often. Now and then (a share u of his alterations) he instead writes a form that stands nowhere in that
column of the sheet on his desk.

## Design

`results/t503/plan.md` with r fixed at 0.2. For each altered row, with probability u the draw is uniform among the legal
one-glyph edits that no row of the column held on the previous sheet; if every edit is already held, the weighted draw
applies. At u 0 no extra random number is drawn.

u grid: 0.05, 0.1, 0.2, 0.4, 0.8. A uses seeds 455-459. B is scored once, with the chosen u, on fresh seeds 460-464.

## Controls, run first

1. Harness: Timm misses 7 in A and 4 in B.
2. u 0 reproduces T503's 10 saved texts byte for byte (A and B, seeds 455-459).
3. Every word splits into parts of the sheet in use (all runs).
4. Progressive control (T498): drift rho > 0.15 at some r in at least 4 of 5 seeds, A layout.

Any failure: control-failed, and nothing further is scored.

## Choice on A

Singleton share is `gates.singleton_share` on the whole text (same token count as the Voynich layout), median of 5 seeds;
"within 10%" is |text - Voynich| <= 0.1 x Voynich. Among u within 10%: lowest median misses, then mean misses, then
singleton gap. If no u is within 10%: smallest singleton gap, then median misses.

## Rule (from the issue)

- **favored** if drift matches (at least 3 of 5 seeds) in A and B, median misses are at most 3 on A and at most 2 on B,
  and A's singleton share is within 10% of the Voynich;
- **refuted** if no u in the grid has A singleton share within 10% with median A misses at most 4;
- otherwise **undecided**.

## Also reported

T506's quire traits for the chosen setting. Types per 10k tokens.

## Saved texts

Chosen setting only, as `common_r020_uNNN_<A|B>_seedN.lines.jsonl`, each with `.layout.json`: per page, per paragraph,
the number of lines.

## Determinism

`PYTHONHASHSEED=0`, `python3 -P -s -B`.
