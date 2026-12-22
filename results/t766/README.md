# T766 · Do ring and circle starts carry the line-start glyph shares?

Issue #369. Plan: `plan.md`, committed with the script and fixture. Gate: `gate_*.json`, committed before any ring-start share. Tables: `t766.md`. Graph: `t766.svg`.

**Call: untestable.** The gate planted the line-start odds (y, t or ch against mid-line words, MH 1.26) in the ring starts and the bootstrap interval cleared 1 in only 4 of 20 copies (ZL3b) and 5 of 20 (IT2a), 16 needed. The measured union odds are 0.60 (0.35 to 0.90) in ZL3b and 0.60 (0.34 to 0.89) in IT2a, below mid-line words, but without a passed gate that is descriptive.

The union is the weak point. In this text y and t open lines far more often than they occur mid-line, and ch opens lines far less often (T685 registered ch in the lower direction). Pooling them cancels the effect: line-start odds on all pages are 1.26 (1.13 to 1.40) for the union and 5.67, 3.59 and 0.17 for y, t and ch.

## Union, ring starts (209 words on 28 pages in ZL3b, 212 in IT2a)

| Comparison | ZL3b odds (interval) | IT2a odds (interval) |
|---|---|---|
| Ring starts against mid-line words (28 pages) | 0.60 (0.35 to 0.90) | 0.60 (0.34 to 0.89) |
| Ring starts against line starts (10 pages) | 0.38 (0.09 to 0.99) | 0.30 (0.04 to 0.83) |
| Line starts against mid-line words, ring pages (10) | 1.50 (1.01 to 2.59) | 1.64 (1.01 to 2.95) |

## Beside the call (post hoc, not part of the rule)

Each glyph alone, ZL3b (IT2a within 0.1 of every odds). The gate was rerun per glyph with that glyph's line-start odds as the plant.

| Glyph | Ring share | Mid-line share | Line-start share (ring pages) | Ring against mid-line | Ring against line starts | Per-glyph gate (ZL3b, IT2a) |
|---|---|---|---|---|---|---|
| y | 12.4% | 4.9% | 19.0% | 2.01 (1.07 to 3.33) | 0.41 (0.07 to 1.06) | 20, 20 of 20 |
| t | 1.9% | 1.9% | 6.3% | 1.41 (n/a to 3.77) | 0.33 (n/a to 0.87) | 14, 16 of 20 |
| ch | 4.3% | 17.6% | 4.8% | 0.19 (0.05 to 0.38) | 0.52 (n/a to 4.22) | 20, 20 of 20 |

* Where the per-glyph gate passes, ring starts sit between mid-line words and line starts on y (above mid-line, below line starts, interval just touching 1) and at the line-start share on ch (far below mid-line). On t, ZL3b fails its gate and the counts are 4 of 209.
* Read together, ring starts have ch avoided like line starts and y raised about 40% of the way to the line-start odds on a log scale. That is a lead from three post hoc rows on 28 pages. The line-start side of the comparison rests on 10 pages and 63 to 82 words, so intervals are wide.
* Labels: starts of labels (860 words) have odds 0.56 for the union against mid-line words, y 2.48, ch 0.26. The label side is also descriptive.
* Variants of the union (ZL3b): mid-line words from paragraph lines only 0.80 (0.34 to 1.45); ring starts without the 9 `+` loci 0.63 (0.37 to 0.95).

## Files

`plan.md`, `gate_<reading>.json` (the gate of the rule), `gate_<glyph>_<reading>.json` (post hoc, run after the rule gate was committed), `count.json`, `score_*.json`, `t766.md`, `t766.svg`, `*.log`, `done.*.txt`, fixture and four mutation logs (`fixture_--mutate=*.log`, each fails as intended). Scripts: `scripts/t766_starts.py`, `t766_run.sh`, `t766_graph.py`.
