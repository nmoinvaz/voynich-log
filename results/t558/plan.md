# T558 plan: does B's preferred split boundary (slot 3 to 5) show on IT2a?

Written before any scoring (issue #174).

## Hypothesis

T540 (F621) found that the slot-regular one-off words of ZL3b section B that split into two common words cut most often at slot
boundary 3|5 (15.5%; null max median 9.3%, 99th pct 12.0%; p .0001), while A's top boundary, also 3|5 (12.3%), is not above
chance (p .73). If this belongs to the text and not to the ZL transcription, IT2a (Currier language and layout from the same
`$L` header, other reading choices) shows it too.

## What is and is not tested

IT2a and ZL3b transcribe the same leaves. This tests whether the B result survives a change of transcriber, not whether it holds
in new text. A replication here is not independent evidence about the scribe.

## Input mapping, ZL3b to IT2a

Same parser as T540 (`t130_133.zl_lines`, in its path-parameter form `nulls_hapax_confirm.lines_from`), same line format and same
`$L=A|B` page header. `scorecard.structure` is pointed at IT2a. T540's functions (`analyze`, `element_slots`, `null_test`, `random_joins`, `top`) are
imported and not edited. T540's `main()` cannot run as is on IT2a, because its controls 1 and 2 compare against ZL's numbers and would
stop the run. So `scripts/t558_it2a_split.py` has its own driver that calls the same functions with the same seeds, draws and
planted-control code path. The ZL reproduction (control 1) runs T540's `main()` itself.

Expected input difference: ZL splits at 2,697 uncertain spaces and merges none. IT2a has about 2,000 more tokens (37,045 vs
35,031 split points) and about 110 fewer `?` words.

## Premise check (reported first)

The slot classifier (T463 v4j rules, T518 `score`) was validated on ZL. Regular token and type shares on IT2a are reported beside
ZL's (A 80.8 / 50.4, B 85.0 / 49.6). Bar: each of the four IT2a shares within 3 points of ZL's. Outside it, the classifier is
read as shifted and the verdict is capped at undecided.

## Controls, run first, output kept even if failed

1. ZL reproduction: T540 run on ZL3b through the same wrapper. Its `t540.json` (distribution, p_max, split counts) must equal
   `results/t540/t540.json`, and T540's controls 1 to 3 pass.
2. T540 controls 3 on IT2a: the slot map equals `eva_to_slot` and the walk consumes every regular hapax (unmapped 0).
3. Planted fixed boundary on IT2a (T540 control 4, with its revised bar: planted pair is top, p < .01, share >= 85% of the cap).
4. Planted random joins on IT2a (T540 control 5): no boundary reaches 50%.

T540's controls 1 and 2 compare against ZL numbers, so on IT2a they are printed as premise rows, not pass/fail. The IT2a gates
are controls 2 to 4 above and the ZL reproduction. If any gate fails: control-failed, IT2a not scored.

## Decision rule (fixed before running)

Statistic: the top boundary of IT2a B, its share, and two p values from T540's null (10,000 draws, each split hapax gets one
uniform cut among its glyph boundaries): p_max (share of draws whose maximum share >= observed) and p_t (draws whose share at that
boundary >= observed). F621 reported p_max.

- **Replicated:** 3|5 is the top boundary in IT2a B and p_max < .01 and p_t(3|5) < .01.
- **Not replicated:** p_max > .1, or the top boundary is not 3|5.
- **Undecided:** 3|5 is top and .01 <= p_max <= .1 (or only one of the two p values passes).
- IT2a A is reported only; it enters no verdict.
- Control failure: control-failed. Classifier shift (premise check): at most undecided.

## What would favor it over the strongest alternative

Strongest alternative: 3|5 in B is a product of ZL's reading choices (uncertain spaces cut into words, first reading of
`[a:b]`), so a transcriber with other choices loses it. Favor: IT2a B shows 3|5 on top at a similar share (about 15%) with
p < .01. Also T540's exploratory random-join model is printed for IT2a, so that a 3|5 that only mirrors which slots common words
occupy is visible.

## What would refute it

IT2a B puts another boundary on top, or 3|5 is not above chance (p_max > .1).

## Power note

IT2a B has fewer or more split hapax than ZL's 475. With about 15% at the top and a null 99th percentile near 12%, a 15% true
share is detectable only if the split count is near ZL's. The split count is printed beside the verdict. A true share of 12%
(ZL's 99th percentile) would give an expected p_max near .01, so a miss is not strong evidence against a smaller effect.

## Exploratory (labeled; decides nothing)

- ZL3b with its uncertain spaces joined (every `,` in text deleted before parsing), run through the same wrapper: does ZL's B
  preference depend on how uncertain spaces are read?
- ZL3b/IT2a agreement: share of IT2a B split hapax that are also split hapax in ZL B.
- Boundary ranking of the top 12 in IT2a B against ZL B.
