# T514 plan: once-only slips at the pen, never written on the sheet

Written before any scoring.

## Scribe's process

As T503 at r 0.2: at each new quire the scribe copies his sheet, altering rows by one glyph toward parts he writes often.
While writing, now and then (a share v of the words) his pen slips and one glyph of the word comes out wrong. The sheet
on the desk is not changed, so no later quire copies the slip, and he goes on from the same rows of the sheet.

## Hypothesis

The once-only words are such slips. They then raise the share of types seen once without growing the sheet's stock.

## Design

- T503's text, r 0.2, unchanged. Slips are applied to the finished, laid-out text, so line and page breaks and every
  later draw of the walk stay as in T503.
- Each word slips with probability v, on its own random stream (`t514-<seed>`).
- A slip picks one of the word's three parts (prefix, core, suffix; split as `t455.parts`) uniformly among those that
  have an edit, then one of that part's legal one-glyph edits uniformly: T498's `edits`, an insertion, deletion or
  substitution whose every adjacent glyph pair stands in that column of the first sheet. A doubled, dropped or wrong
  glyph are all of this kind. A swap of two neighbors is two edits and is not made. An edit that would empty the word
  is not offered.
- v grid: 0.03, 0.06, 0.1, 0.15, 0.2.
- A uses seeds 455-459. B is held out: scored once, with the chosen v, on fresh seeds 460-464. T503 (v 0) on those
  seeds is shown beside it.

## Controls, run first

1. Harness: Timm misses 7 in A and 4 in B.
2. v 0 reproduces T503's 10 saved texts byte for byte (A and B, seeds 455-459).
3. Every slipped word differs from the intended word and splits into three parts legal under the column grammar.
   Checked on every run; A's grid before the manuscript is compared, B's with the held-out run.

Any failure: control-failed, and nothing further is scored.

## Measures

Singleton share is `gates.singleton_share` on the whole text (the Voynich layout's token count). Types per 10k is T448's
trait. Both are medians of 5 seeds. "Within x%" is |text - Voynich| <= x% of Voynich.

## Choice on A

Among v with singletons within 10% and types per 10k within 25%: lowest median misses, then mean misses, then singleton
gap. If none, among v with singletons within 10%, the same order. If none, the smallest singleton gap.

## Rule (from the issue)

- **favored** if the chosen v has A singletons within 10% and types per 10k within 25%, median misses at most 3 on A and
  at most 2 on B;
- **refuted** if no v brings A singletons within 10% with types per 10k within 25%;
- otherwise **undecided**.

Abstention: T506's quire fall is not read on B (three quires).

## Also reported

T506's quire word stock for the chosen v, and the `gates.py` measures (seed 455 for A, 460 for B, equal token counts).

## Saved texts

Chosen v only: `common_r020_vNNN_<A|B>_seedN.lines.jsonl`, each with `.layout.json`: per page, per paragraph, the word
count of each line.

## Determinism

`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Amendment after the first run

The first run failed control 3 (`failed_run.md`, `diag.txt`): a slip cut the word with `t455.parts`, which puts a word
with no core glyph wholly in the suffix column, where it need not be legal. An edit of another, empty part then left that
illegal piece in place (103 of 2,229 slips at v 0.2, A seed 455; every intended word was legal).

Fix: keep the `parts` cut when all three pieces are legal in their columns, else take the first cut that is. The v grid,
seeds, controls, choice and rule are unchanged. The grid's singleton shares and type counts of the failed run were seen
on the progress log before this fix.
