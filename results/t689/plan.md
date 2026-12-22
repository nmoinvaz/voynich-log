# T689 plan: are items 1 and 3 shared by every hand?

Written before any observed per-hand value of either item. Before this file: page, word and line counts per hand (`sizes_*.json`), and the pooled reproduction (`repro_*.json`, no per-hand cut run). The score phase refuses to run unless `plan.sha256` matches this file.

Items 1 and 3 are the numbered items of STRUCTURE.md: item 1, a word has three parts; item 3, the first glyph may be chosen first.

## Hypothesis and alternative

- Shared: the two items belong to the writing system, so every hand with enough text shows them.
- One scribe's habit: one hand shows them and the others do not.
- Mechanism in a scribe's terms: the pen leaves the last glyph of one word and starts the next. If the junction rules (the ends adapt, the first glyph is picked from the last glyph before it) live in the script's spelling table, every hand copies them. If one hand's pen habit made them, only that hand's pages carry them.
- Favors shared over a single-scribe habit: every hand with enough text is positive on the item's own rule.
- Favors one hand's: exactly one testable hand positive, the rest negative.
- Refutes shared: a testable hand with enough text that is negative.

## Data and hands

- Readings: ZL3b-n primary, IT2a-n beside. Both through the T414 loader swap (`t414_load.use`), which the T414 IT2a runs used; the pooled IT2a values must match T414's.
- Hand: the page's `$H` header in the reading read, as `scripts/t668_hands.py` does. Pages with no `$H` (f115r, 459 words in 45 lines, B) are left out of every hand. Hand 4 has no `$L`, so it is in neither layout both items read (Currier A or B) and has no cell.
- A hand's pages are cut from the layouts the items read: item 1 from `scorecard.structure(L)`, item 3 from `t325.build` paragraphs. A cell is one hand in one Currier language.

| Reading | Cell | Pages | Words | Lines | Adjacent in-line pairs |
|---|---|---:|---:|---:|---:|
| ZL3b | hand 1, A | 112 | 10,447 | 1,477 | 8,970 |
| ZL3b | hand 2, B | 46 | 10,773 | 1,227 | 9,546 |
| ZL3b | hand 3, B | 28 | 10,893 | 1,100 | 9,793 |
| ZL3b | hand 5, B | 7 | 871 | 94 | 777 |
| ZL3b | hand 3, A (A without hand 1) | 2 | 747 | 80 | 667 |
| IT2a | hand 1, A | 112 | 10,349 | 1,477 | 8,872 |
| IT2a | hand 2, B | 46 | 10,704 | 1,228 | 9,476 |
| IT2a | hand 3, B | 28 | 10,775 | 1,099 | 9,676 |
| IT2a | hand 5, B | 7 | 874 | 94 | 780 |
| IT2a | hand 3, A (A without hand 1) | 2 | 732 | 80 | 652 |

Limit that no score can remove: hands are nearly nested in the languages. Hand 1 is 112 of A's 114 pages; hands 2, 3 and 5 are B. So "every hand" here means hand 1 in A and hands 2 and 3 in B. A hand-only effect and an A-versus-B effect are separated only inside B, between hands 2 and 3. Hand 1 against A without hand 1 (2 pages) cannot be separated by text size.

## Statistics, nulls and thresholds (T389's, unchanged)

The functions are `t389_panel.item1` and `item3`, called on the cut. Both loop over A and B, so the cut is passed in both slots and the A slot is read; the core calls `ratios`, `grid` and `LR.sep` are memoized wrappers that return the original outputs (checked: the pooled ZL repro is identical with and without the memo).

| Item | Core | Statistic | Own null | Positive threshold |
|---|---|---|---|---|
| 1 | `t219_core.ratios`, `t225_grid.grid` | T219: both-off minus first-off pair-MI ratio (seed 2, 4,000 pairs, 10 draws). T225: best (a, b) core of a 3 x 3 strip grid, near copies removed | `mx.pair_excess`, whole-text partner shuffle | T219 gain >= .30 and T225 best cell has a >= 1 and b >= 1 |
| 3 | `t335_left_to_right.sep(paras, 3)` | z of end to first glyph given the rest, and z of end to rest given the first glyph | T335's permutation null inside `sep` (100 shuffles) | first z >= 3 and above the second z (panel-defined by the agent of T389, since the item had no rule) |

A hand cell is scored when it has at least 4,000 adjacent in-line pairs, the sample `ratios` itself draws. Hand 5 and hand 3's A pages are below it: their values are printed as descriptive and get no call.

A hand is positive for an item when the item's own rule is met in its cell. The pooled item needs A and B; a hand has one scoring language (1: A; 2 and 3: B).

## Reproduction first

Pooled values through this code, all pages cut in, must equal the logged ones; any difference stops the task.

| Reading | Item 1 gain A / B, best cell | Item 3 z first-given-rest A / B, rest-given-first A / B |
|---|---|---|
| ZL3b (T389) | .848 / .541, a2b1 / a1b1 | 6.04 / 11.79, 3.03 / 5.12 |
| IT2a (T414) | .65 / .43, a2b1 .125 / a1b1 .240 | 5.76 / 11.12, 2.78 / 4.42 |

Status at freezing: both readings reproduced (ZL3b to 1e-9; IT2a to the digits logged).

## Power gate: no plant in either item's history

The rule plants half the pooled effect "the way the item's original task planted it". I searched `tasks.csv`, `findings.csv` and `results/` for each item's history.

- Item 1, T219 and T225. The controls are generated texts: poured Latin, model 3, model 4 and Timm's generator, run through the same function. None plants an effect into the Voynich text. T414 reran these controls on IT2a and with a within-page null; it added no plant.
- Item 3, T333 to T335. These compare generator models (content-first, left-to-right) to the Voynich. T414 found "no rule of its own for the Voynich" and made it descriptive. T389 set the threshold for the panel.
- Plants exist for other items (T326 opening key, T296 and T302 line keys, T342 copier, T337 nulls). Using one of them would invent a plant for these items, which the rule does not allow.

By the rule, both items are therefore reported per hand as **descriptive only**: no gate, and no shared / one hand's / mixed call. For the verdict vocabulary this is untestable under the rule.

## Exploratory additions (declared before scoring; labeled exploratory in the report)

1. **Size-matched pooled draws** (`resample`). For each scored cell, 20 random page sets from the same language (pages with a hand, any hand) at the cell's word count, `Random(689)`. Each is scored with the same item function. This asks only whether a text of the hand's size that carries the pooled effect comes out positive, with the same 16-of-20 bar as the gate in T668. It is not a plant and does not test half effect. For hand 1 the draws cover nearly all of A (112 of 114 pages), so they are not independent of hand 1's observed value.
2. **Exploratory call.** Using the size-matched draws as the gate, the call rule on positive cells: shared if every gated cell is positive, one hand's if exactly one is positive and the others are not, untestable if fewer than two cells pass, else mixed. Reported beside the descriptive table, not as the rule's verdict.
3. **Leave-one-quire-out** (`loqo`). Each scored cell with one quire dropped at a time, to see whether the rule flips (F463: item 1's B result rests on a few quires, quire T in IT2a, E and G in ZL).
4. **Hand 1 against A without hand 1.** A without hand 1 is two pages (f58r, f58v, hand 3): below the floor, so the comparison is shown without a call. IT2a beside, same.

## Checks run before scoring

- Fixture: hand grouping, no-hand pages kept out, page cut, size counts. `--mutate=hands` (every page counted as hand 1) must fail it, and does.
- Cell page counts must equal the counts read from the headers (ZL3b: 112, 46, 28, 7, 2 pages).
- All-pages cut equals the layout object; pooled values equal the logged ones (above).

## Outcome words

- Per item, under the rule: descriptive only; verdict untestable (no plant, so no hand passes a gate).
- Per item, exploratory: shared, one hand's, mixed or untestable, from the call in exploratory addition 2.
- Task verdict: favored only if the rule gives a call of shared; refuted if it gives one hand's. Neither is possible here. If the exploratory call is shared for both items, the report says the descriptive values agree with shared, with the nesting limit above.

## Commit

The agent holds no credentials and commits nothing. The coordinator commits this file with `plan.sha256` and the `repro_*.json` files, which are all earlier than every `score_*.json`.
