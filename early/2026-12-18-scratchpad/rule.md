**T389 rule and panel, fixed before the panel run.** Branch `agent/t389-panel`, driver `scripts/t389_panel.py`. Each item runs through its own core function, unchanged, with its own seeds. Only the timing check below ran before this post (items on the Voynich and the Latin Bible; one result seen: item 2 Latin Bible negative).

### Panel

Stage 1, poured into the Voynich's lines through the pour that fits each item's format (`scorecard.wrap_into` for item 1, `t325.latin` for 2, 3, 5, `t367.pour` for 7, `t356.pour` for 4, 6, 8). A layout gets the stream from word 0, B from after A's word count when the stream is long enough, else from 0. A short stream fills the leading whole pages only.

| Group | Texts |
|---|---|
| Voynich | ZL3b-n, A and B |
| Shuffled Voynich | words shuffled within each page (seed 389), line lengths and stem-gap flags kept |
| No plaintext | Cantus chant (`mx.chant_text`, sung words as pitch strings), Timm re-cut |
| Plaintext, no cipher | Bible: Latin, Italian, German, Hebrew (final letters), Greek (final sigma); Pliny NH 20-27; Dioscorides; Apicius; Sworn Book (`dl/magic/juratus.htm`, Royal 17 A xlii: Middle English with Latin prayers) |
| Cipher | Naibbe; T229 Mantua 1401 (vowel homophones) and Tranchedino c. 1450, both on Pliny |

Stage 2, own lines (items 4, 5, 6, 8, 10): Dante (30-line pages), Regimen (30-line pages), Latin hymns (30-line pages), Timm own lines (29-line pages), Gaskell gibberish pooled (38 samples, their pages and paragraphs). The Voynich and the shuffled Voynich are the stage 1 rows, since the layout is the same.

### Positive rule per item (Voynich-side threshold only)

| Item | Core | Positive if |
|---|---|---|
| 1 Three parts | `t219_core.ratios`, `t225_grid.grid` | both-off ratio >= first-off + .3, and the T225 best cell has a >= 1 and b >= 1, in A and B |
| 2 Junction | `t325.screen` with T327's nulls (as F325), word i -> i+1 | L -> F MI z >= 4 and same-glyph z <= -4, in A and B |
| 3 First glyph first | `t335.sep` | **No threshold of its own** (T388 1.1). Panel rule, fixed now: z(end -> F given rest) >= 3 and above z(end -> rest given F), in A and B |
| 4 Stops at pen jumps | `t380.compare` (T328 method, all pairs) for line breaks; T328's main block for stem gaps | Line break stops: matched in-line median z >= 4 and break z < 2 (T380's cut-offs). Where stem gaps exist (stage 1), T328 must also say "breaks like a line". Stage 2 has no gaps: line break only |
| 5 Openings carry no message | `t326.test` words 3-5, 6+ word lines | combined z < 3 (the claim is an absence). Under 100 qualifying lines: cannot take |
| 6 Vertical echo | `t358.measure` | peak >= .05 and z at d = 0 >= 4 |
| 7 Word is one unit | `t367.profile` | word-like in A and B: each ratio inside T367's fixed natural range widened 1.5x |
| 8 Line-end form | `t375.side` on `t374.tokens(L, "end")` | some glyph has line-end excess >= .02 at z >= 5 (stem recurrence not required: the Voynich is undecided on it, F391) |
| 10 End lock | `t402.mf` via `windows` | end lock >= V, the lower of ZL A and B (~.777) |

### Verdict per item

- **Voynich-specific**: the Voynich is positive, at most 20% of panel texts are positive, and the shuffled Voynich is negative.
- **Generic**: at least 50% of the natural-language texts are positive.
- **Partly specific**: anything else.

The panel is every text except the Voynich and the shuffled Voynich, across both stages where an item has both. Texts that cannot take an item are left out of its denominators and listed.

**Declared exception:** item 10 is word-internal, so a within-page shuffle keeps it by construction. For item 10 the shuffled row is reported but not counted.

Rank: the Voynich's place among all texts of a stage on one score per item (1 = most Voynich-like). The scores are:

| Item | Score |
|---|---|
| 1 | min over A, B of (both off - first off) |
| 2 | min of -same-glyph z |
| 3 | min of z(F given rest) - z(rest given F) |
| 4 | in-line median z - break z |
| 5 | -combined z |
| 6 | peak |
| 7 | -distance outside the widened range |
| 8 | largest line-end excess at z >= 5 |
| 10 | end lock |

Groups are reported apart: no plaintext, plaintext no cipher, cipher.
