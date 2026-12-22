# T691 plan: are items 4 and 5 shared by every hand?

Written before any observed per-hand value. `gate` phase runs on the hand's own text with the item's structure removed and plants added. It computes no item value on any real hand. `score` runs after this file and the gate files exist. Nothing is committed here (no credentials on this machine); the coordinator commits `plan.md`, `gate_*.json` and `gate-*.log` ahead of `score_*.json`. File sha256s are listed in REPORT.md.

## Hypothesis

Item 4 (the junction stops at line breaks and plant stems) and item 5 (a line's opening glyph carries no key to its line) describe the line break and the line opening. If they belong to the writing system, every hand with enough lines shows them. If they are one scribe's habit, one hand shows them.

Favors "writing system": every testable hand is positive on the item's own rule. Favors "scribe's habit": exactly one testable hand positive, the others not. Refutes either: neither pattern (mixed), or fewer than two hands that the gate lets through (untestable).

## Items, statistics, rules (T389 panel, unchanged)

Both come from `scripts/t389_panel.py`, `item4` and `item5`, called on a per-hand layout. Nothing in them is edited. Seeds, null, permutations and thresholds are theirs.

| Item | Core | Statistic | Null | Positive |
|---|---|---|---|---|
| 4 Stops at pen jumps | `item4` = T380 `RF.compare` on break pairs (T328 `J.pairs`, `J.z`) plus T328 gap block | junction MI z of last glyph to next first glyph across line breaks, and across `<->` stem gaps | right glyph permuted within (page, right word last in line), 200 permutations, 100 matched in-line samples | break call "stops" (in-line median z of that size at least 4, break z < 2) and gap verdict "breaks" or no gap pairs |
| 5 Openings carry no message | `item5` = T326 `K.test` | MI of the opening glyph (top 7 kept) with glyphs of words 3-5, lines of 6+ words after each paragraph's first | openings permuted within (page, last-line flag), 1000 permutations | combined z < 3 (`K.THRESH`) |

Pooled ZL must reproduce T389's logged values before any hand is run: item 4 break z -1.3 and gap z 1.31, item 5 combined z 1.02. If either differs the run stops and reports.

## Data and hands

- Readings: ZL3b-n primary, IT2a-n beside (same format, same loaders, the file's own `$H`, `$L`).
- Hand per page: the page's `$H` header, read by `t668_hands.pos.study.roles.headers`. f115r (`$H=@`) and the page with no hand are left out, as in T668.
- Lines: the paragraph (`P`) lines `J.lines` reads. Ring and circle text is not in them, so hand 4 has 0 lines in both readings and is untestable for both items.
- Lines per hand and language, ZL3b (structure only, no item value): hand 1 1,477 (all A); hand 2 1,227 (all B); hand 3 80 A + 1,100 B; hand 5 94 B; hand 4 none. A without hand 1 is hand 3's 80 A lines. IT2a differs by at most 1 line.
- Item 4 layout for a hand: `J.lines` rows of the hand's pages, in file order, so break and gap pairs are the hand's own.
- Item 5 layout for a hand: the hand's paragraphs from `T325.build`, A and B pages together as one layout (the item function's one-layout branch, `P["X"]`, seed 11). Hands cross the A/B boundary, so the A/B split of the panel's pooled run does not carry over. The pooled one-layout z of ZL is reported beside the logged 1.02.
- A hand with fewer than 50 lines is not gated and is untestable. A hand where `item5` cannot take the text (fewer than 100 lines of 6+ words after first lines) is untestable for item 5.

## Plants (power gate)

The gate works on each hand's own text with the item's structure removed as the item's own null removes it, then plants the effect at half strength. 20 fresh structure-removed copies per hand and item, each planted once; 20 other fresh copies unplanted for false positives. Seeds are strings `691-READING-ITEM-GROUP-K` for plant index K, so a gate can run in index ranges (0:10 and 10:20) in parallel and give the same plants.

**Item 4. Original plant:** T332's planted junction (a junction carried under a glued glyph) and T380's plain-Latin control (a text that runs on across breaks, junction z >= 3). Neither can be poured into a hand, so the plant is their idea made on the hand's own text.
- Structure removed: each break pair's right glyph (next line's first glyph) is permuted within (page, next line is one word), the item's null.
- Plant: each break pair, with probability .5, gets its right glyph redrawn from the hand's own in-line distribution of first glyph given the previous word's last glyph (all in-line space pairs of the hand). Half the pairs carry the in-line junction.
- Found positive: `RF.compare` on the break pairs leaves the item's own "stops" call (z >= 2, the item's bound) with its power condition intact (matched in-line median z >= 4, else "no power", not found). The item's stricter "runs on" call (z at or above the matched in-line 5th percentile) is not required: a half-strength plant cannot reach full in-line strength, and a smoke test on structure-removed hand 2 text (not a real value) gave z 9.1 against an in-line 5th percentile of 22.4. The gap half takes no part in the gate (hands have too few `<->` pairs: hand 1 about 520, hand 2 about 160, hand 3 about 20).
- Why a half-strength plant: pooled ZL's effect for this item is the full in-line junction (z about 41 against break -1.3). Half of it is the mixture above.

**Item 5. Original plant:** T326's planted line key: after the 2nd-commonest opening glyph the later words swap k/t and ch/sh; after the 3rd-commonest, o/a and r/l (`K.plant_key`, unchanged). The pooled ZL effect is nil (z 1.02), so half is taken from the original plant: each eligible line (not a paragraph's first) takes the planted swap with probability .5.
- Structure removed: opening glyphs permuted within (page, last-line flag) among lines of 6+ words, the item's null.
- Found positive: combined z >= 3 (`item5` returns positive False, i.e. a key).

**Gate:** a hand is testable for an item when its plant is found in at least 16 of 20. Fewer: untestable for that item. False positives in the 20 unplanted copies (item 4: call other than "stops" or "no power"; item 5: z >= 3) are reported, not gated.

## Verdict per item

On the testable hands of ZL3b, with "positive" the item function's own `positive`:
- untestable if fewer than two testable hands;
- shared if every testable hand is positive;
- one hand's if exactly one testable hand is positive and the others are not;
- mixed otherwise.

IT2a is beside. Hand 1 against Currier A without hand 1 (pages with `$L=A` and a hand other than 1) goes through the same gate and rule where testable; otherwise it is reported untestable.

## Flagged before scoring

1. Item 4's own positive needs the gap half to say "breaks". A hand with few `<->` pairs can return "control-failed" or "undecided" there, which makes it not positive for a reason unrelated to the junction. The verdict follows the function. The break half alone is reported beside each hand (exploratory, labeled so), so the reader can see if the gap half decides the call.
2. Item 5's one-layout branch is not the branch the pooled 1.02 came from. Hands are scored on it.
3. "Half the pooled ZL effect" has no direct reading for two absence items. The plants above are my reading; they are fixed here.
4. Hand 4 is ring and circle text with no paragraph lines. It cannot be tested by either item.

## Checks

- Pooled ZL reproduces T389's values (item 4 and 5), and the loader's layouts equal the panel's (asserted).
- Break half replicated (`brk_call`) equals `item4`'s `brk` row on pooled ZL.
- Gate logs are kept whether or not a hand passes.
