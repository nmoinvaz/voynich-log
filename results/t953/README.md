# T953: do Voynich lines fill a width as tightly as medieval scribes' lines do? (#556)

**Answer: refuted; B's lines fit a width, but inside the medieval range and more loosely than every prose witness.** R is .789 (ZL3b-B) and .814 (IT2a-B), both below the shuffle level (p_low .001) and inside the natural range .348 to 1.030, so both B calls are natural-like. Of the 17 medieval witnesses only the verse witness P1 (1.03) is looser; the next looser-than-prose end is H2 at .777. All B gates and the leave-one-witness-out control passed, the `python -I` rerun was byte-identical, and the plan hash matched at scoring.

Plan and rule: `plan.md` (hash in `plan.sha256`, committed before the gate run). Script: `scripts/t953_fill.py`. Graph: `t953.svg` from `scripts/t953_graph.py`.

## Result

R = CV of interior line glyph totals over the null mean CV (words shuffled within each paragraph, line word counts kept; 1,000 shuffles).

| Cell | Interior lines | Paragraphs | R | null rel. sd | p_low | Natural min / max | Call |
|---|---|---|---|---|---|---|---|
| ZL3b-B | 2,131 | 104 | .7893 | .0076 | .001 | .3478 / 1.0300 | natural-like |
| IT2a-B | 2,227 | 104 | .8142 | .0071 | .001 | .3478 / 1.0300 | natural-like |
| ZL3b-A (info) | 1,175 | 138 | .7643 | .0125 | .001 | .3478 / 1.0300 | natural-like |
| IT2a-A (info) | 1,237 | 138 | .7865 | .0120 | .001 | .3478 / 1.0300 | natural-like |

Verdict rule: both B calls natural-like, so REFUTED. The natural range reaches 1.03, so "natural-like" alone does not say a text fits a width; the p_low column does (all at the floor, .001).

Medieval witnesses (17, 600+ interior lines), sorted:

| R | witnesses |
|---|---|
| .35 to .46 | D3 .348, H7 .359, H5 .380, H9 .386, D4 .400, H12 .454, H4 .455, D2 .456, D1 .457 |
| .51 to .58 | H13 .515, H11 .537, V06 .563, VA .578, H1 .582 |
| .74 to 1.03 | H3 .740, H2 .777, P1 1.030 |

Voynich B at .79 and .81 sits above 15 of 17 witnesses. The medieval scribes who fill a margin cut line-total variation to half or less of what their word counts allow; the Voynich cuts it by about a fifth.

## Acceptance

| Check | Bar | Result |
|---|---|---|
| Shuffled copy called outside natural (B) | <= 10 of 1,000 | see `gates.csv`; 0 in both |
| Tighten plant (R .32) called below natural (B) | >= 900 | 1,000, 1,000 |
| Same plant called natural-like (B) | <= 100 | 0, 0 |
| Loosen plant (R 1.05) called above natural (B) | >= 900 | 999 (IT2a-B), 976 (ZL3b-B) |
| Same plant called natural-like (B) | <= 100 | 1, 24 |
| Medieval leave-one-witness-out outside natural | <= 2 of 17 | 2 (D3 below, P1 above) |
| `python -I` rerun (4 gate files, natural.csv) | identical | 5 of 5 |
| A cells (info only) | same bars | loosen plant 857 (IT2a-A) and 826 (ZL3b-A) of 1,000 called above natural, under 900; all else passes |

The leave-one-witness-out count sits exactly on its bar. D3 and P1 set the min and max, so they sit outside by construction; no other witness did.

## Beside (no verdict)

| Reading | IT2a-B | ZL3b-B | IT2a-A | ZL3b-A |
|---|---|---|---|---|
| Main (word length in letters) | .8142 | .7893 | .7865 | .7643 |
| EVA units (ch, sh, ckh, cth, cph, cfh as one glyph) | .8272 | .8032 | .8132 | .7947 |
| Lines with a drawing-gap mark excluded | .8159 | .7906 | .7474 | .7104 |

All twelve readings stay natural-like with p_low .001. Counting EVA units adds .01 to .03; dropping gap lines moves B by under .002 and A by .02 to .05 (about 840 lines remain).

## What ran

| Step | Exit |
|---|---|
| natural (medieval only), plants-only dry run on both B cells (200 copies) | 0 |
| gates x 4, merge (committed before any manuscript R) | 0 |
| `-I` rerun of gates (2 at a time) and natural, det | 0 |
| score, beside, graph | 0 |

## Deviations

* The tighten target is R .32, not the filed .25. The filed swap rule cannot reach .25: its floor at 1,000 proposals per word is .284 (ZL3b-B) and about .31 (IT2a-B). .32 sits .03 below the natural min and above both floors, set from the plants-only dry run before any manuscript R.
* Interior lines must be clean (no dropped word) and units need 2 or more of them; the filing did not say how to treat lines with a non-a-z token. The plan states the rule.
* The first dry run used the filed R .25 and a q ceiling of 40; the ceiling was raised to 400 and the target moved after the plateau showed. No manuscript R existed.
* Medieval interior lines also drop lines T942's reader flags (continuation or cut last word).
* Leave-one-witness-out has no slack (bar 2, count 2); no gate changed.
* The author had seen the pilot medieval R values (.35 to .98, then 1.03 after excluding block-last lines) before the plan; no Voynich line-total statistic was seen.
* The medieval sources were copied from another session's scratchpad in T942 and hash-verified (202 of 202).
* The `-I` rerun ran two at a time; gates ran four.

## Caveats

* Medieval abbreviation, justification fill and verse set the natural range. A scribe who composed lines without a margin would still sit inside it if R reached 1.03.
* Glyph widths differ (ch, sh are wide); the EVA-unit reading moves R by .01 to .03.
* Line word counts carry the narrowing beside drawings; the effect of drawing-gap lines is in the beside table.
