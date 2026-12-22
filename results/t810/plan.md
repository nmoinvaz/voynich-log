# T810 plan: do the 30 ZL panels without an A/B tag read like A pages, B pages, or neither? (exploratory)

Issue #413, branch runs/i413-t810 from origin/main. Runner macmini t7g. Frozen before the formal gate. Scripts: `scripts/t810_register.py` (selftest, gate, score) and `scripts/t810_score.py`.

## Rule (issue body)

The issue body is the rule. Calls are named "outside both"; register, hand and topic stay unseparated (hand 4 occurs only in these panels, and the zodiac pages carry their own vocabulary). The outside control is Apicius.

## Fills made while writing the script (the rule left them open)

1. Reference pages: ZL3b and IT2a pages with `$L` A or B and any P-line words: A 114, B 82 (the issue says 81). Panels: pages without `$L` A/B with at least 40 words in C, R and P lines, per reading's own tags (ZL3b 27, IT2a 26).
2. Words are the `[a-z]+` tokens after brackets, braces and tags are resolved, so words with @ or ? are excluded. `,` is a break (merge variant: deleted). Trim variant: first and last word of every line dropped, in reference, panels and labels.
3. Unseen words: smoothed unigram, p(w) = (c(w) + a q(w)) / (N + a), a = the side's count of once-seen words, q(w) = p(first two glyphs) p(last two glyphs) from the side's counts with add-half smoothing.
4. Leave-one-page-out: a reference page is scored with its own counts removed from its side.
5. Draws: n consecutive words within one page, page chosen by number of windows. Null bars use 2,000 draws per side; the power gate uses 2,000 other draws. Delta: A-like needs Delta above the 95th percentile of the B draws, B-like needs Delta below the 5th percentile of the A draws. H for an A call is the cross-entropy under model A against A draws (B calls: model B against B draws). Outside both: H under A above the 95th percentile of H under A of A draws, and the same for B.
6. Mix plant: the replaced positions are drawn at random; replacement words are random tokens of the other side's pages. Detected: Delta past the pure side's bar (B draw above the 95th percentile of B draws, A draw below the 5th percentile of A draws).
7. Latin control: Vulgate words poured into the A layouts, Pliny books 20-27 into the B layouts, from random starts, same pipeline; Vulgate and Pliny are placed using held-out poured pages; Apicius (all five books, a-z, j to i, v to u) draws of each panel size are called against the Latin bars.
8. Label pools (L lines of the untagged panels, by `$Q`) are scored when they have 40 words, listed, and not counted in the overall rule.
9. Overall rule: testable = size passes power and mix plant; the denominator is the base ZL3b panels. Assignable needs the same A-like or B-like call in all six runs (two readings, three variants). Outside both needs the call in both base readings. The control's pooled fractions over the panel sizes must each reach 80%, else control-failed.
10. Plan decision (coordinator, after the seed-811 pilot, which showed the mix plant failing at every size and Apicius outside both only 48-70%): the gate is committed on Random(810) as written. If a control fails, the verdict is control-failed and no panel is scored, not even descriptively. The report gives held-out accuracy, mix detection by fraction (.1, .2, .3, .5, .7, .9; 200 draws each, beside the gated 30% with 20 draws) and size, and Apicius's placement. Apicius was the coordinator's substitution for the Psalter; the pilot shows it is a poor outside control (it shares food vocabulary with Pliny), and the report says so.
11. Seeds: numpy SeedSequence([810, reading, variant, purpose]); the pilot used 811 and is not part of the result. Pilot numbers seen before freezing: held-out draws 88-92% correct, mix plant 6-12 and 1-15 of 20 at 30%, Apicius 48-70% (ZL3b base).
