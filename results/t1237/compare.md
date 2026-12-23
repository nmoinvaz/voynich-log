# T1237 · Compared numbers

## Files

| Arm | File | Bytes T804 | Bytes replay | Identical |
|---|---|---:|---:|---|
| scope | items.csv | 35360 | 35360 | yes |
| scope | README.md | 27959 | 27959 | yes |
| commit | items.csv | 35360 | 35360 | yes |
| commit | README.md | 27959 | 27959 | yes |

## F906 row and T804 summary, recomputed from the scope arm

| Number | Logged | Replay | Match |
|---|---|---|---|
| undecided findings | 53 | 53 | yes |
| item ids inside F705-F894 | 53 of 53 | 53 of 53 | yes |
| findings in F705-F894 (README, typed into the script) | 190 | 190 | yes |
| gate failed | 23 | 23 | yes |
| between bars | 15 | 15 | yes |
| tests or readings split | 7 | 7 | yes |
| control failed | 2 | 2 | yes |
| other | 6 | 6 | yes |
| decidable by another reading: yes | 0 | 0 | yes |
| decidable by another reading: partly | 6 | 6 | yes |
| decidable by more units: yes | 4 | 4 | yes |
| decidable by more units: partly | 2 | 2 | yes |
| own-generated-text items that could gain units | F722, F728, F731, F742 | F722, F728, F731, F742 | yes |
| cheap reruns (class D) | F728, F731, F742 | F728, F731, F742 | yes |
| verdicts that differ from the literal rule | F709, F793, F860 | F709, F793, F860 | yes |
| effect far above a failed gate's plant: cause | GATE, GATE, GATE | GATE, GATE, GATE | yes |
| needs more units than the book holds: class | C, C, C, C | C, C, C, C | yes |

The verdicts row is a presence check only: that F709, F793 and F860 differ is the auditor's reading. Their `rule_output` cells are in the last table.

## README numbers, line by line

| Line | Numbers in T804 | Numbers in replay | Match |
|---:|---:|---:|---|
| all 139 | 1673 | 1673 | yes |

## Count tables in the README

| T804 row | Replay row | Match |
|---|---|---|
| Gate failed (untestable) ; 23 ; 27 | Gate failed (untestable) ; 23 ; 27 | yes |
| Score between the bars, or a hair short of one ; 15 ; 20 | Score between the bars, or a hair short of one ; 15 ; 20 | yes |
| Tests, readings or sections split ; 7 ; 13 | Tests, readings or sections split ; 7 ; 13 | yes |
| Control failed ; 2 ; 2 | Control failed ; 2 ; 2 | yes |
| Other ; 6 ; 10 | Other ; 6 ; 10 | yes |
| Total ; 53 | Total ; 53 | yes |
| Another available reading ; 0 ; 6 ; 47 | Another available reading ; 0 ; 6 ; 47 | yes |
| More units in the existing files ; 4 ; 2 ; 47 | More units in the existing files ; 4 ; 2 ; 47 | yes |
| A  answered in substance; the bar or the rule is the obstacle, no rerun ; 10 | A  answered in substance; the bar or the rule is the obstacle, no rerun ; 10 | yes |
| K  knife-edge (<= 1.5x units), no spare units in the book; needs a re-gate or a new null ; 6 | K  knife-edge (<= 1.5x units), no spare units in the book; needs a re-gate or a new null ; 6 | yes |
| R  redesign on the existing files (different plant, stratum, null or rule) ; 7 | R  redesign on the existing files (different plant, stratum, null or rule) ; 7 | yes |
| C  needs more units than the book holds (>= 1.5x) ; 24 | C  needs more units than the book holds (>= 1.5x) ; 24 | yes |
| D  generated text: more seeds or a finer grid is cheap ; 3 | D  generated text: more seeds or a finer grid is cheap ; 3 | yes |
| E  needs outside data or a new measurement ; 3 | E  needs outside data or a new measurement ; 3 | yes |
| <= 1.5x ; 4 | <= 1.5x ; 4 | yes |
| 1.5x to 3x ; 6 | 1.5x to 3x ; 6 | yes |
| 3x to 10x ; 7 | 3x to 10x ; 7 | yes |
| > 10x ; 4 | > 10x ; 4 | yes |
| no unit estimate (structural) ; 2 | no unit estimate (structural) ; 2 | yes |

## Numbers per item (items.csv)

Cells that hold a digit. The finding and task ids are row keys and are not listed.

| Finding | Column | T804 | Replay | Match |
|---|---|---|---|---|
| F706 | deciding_numbers | .517 .285 18 13.26 16.19 .2537 | .517 .285 18 13.26 16.19 .2537 | yes |
| F706 | bars | copied: rare >= .5 and p < .01; shared mix: 50+ band >= .5 | copied: rare >= .5 and p < .01; shared mix: 50+ band >= .5 | yes |
| F706 | gate | none; control passed (-12.12 reproduced, 4 of 5 T303 called copied) | none; control passed (-12.12 reproduced, 4 of 5 T303 called copied) | yes |
| F706 | units | 30 sheets; 18 exclusive types | 30 sheets; 18 exclusive types | yes |
| F706 | readings_used | ZL3b | ZL3b | yes |
| F706 | other_reading_note | IT2a covers the same sheets | IT2a covers the same sheets | yes |
| F706 | more_units_note | all 30 sheets already in | all 30 sheets already in | yes |
| F706 | units_needed_factor | Poisson z of 18 vs 13.26 to p<.01 3.2x | Poisson z of 18 vs 13.26 to p<.01 3.2x | yes |
| F706 | factor_min | 3.2 | 3.2 | yes |
| F706 | factor_max | 3.2 | 3.2 | yes |
| F706 | estimate_basis | 18 13.26 13.26 1.30 2.33 .01 | 18 13.26 13.26 1.30 2.33 .01 | yes |
| F706 | refs | 707 630 629 629 13 629 629 3 | 707 630 629 629 13 629 629 3 | yes |
| F709 | deciding_numbers | 0 0 45 44 3 1 2 2 .0505 | 0 0 45 44 3 1 2 2 .0505 | yes |
| F709 | bars | favored p < .01 both readings; refuted p > .2 both | favored p < .01 both readings; refuted p > .2 both | yes |
| F709 | gate | ten planted pairs 20/20; one or few pairs not covered | ten planted pairs 20/20; one or few pairs not covered | yes |
| F709 | units | 45 / 44 same-page pairs; 1 cross-page pair (IT2a) | 45 / 44 same-page pairs; 1 cross-page pair (IT2a) | yes |
| F709 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F709 | other_reading_note | GC2a would give a third spelling set; not in the plan and untested | GC2a would give a third spelling set; not in the plan and untested | yes |
| F709 | more_units_note | top 5% and 2-4-use words already beside | top 5% and 2-4-use words already beside | yes |
| F709 | estimate_basis | 1 2 .0505 | 1 2 .0505 | yes |
| F709 | refs | 710 634 633 10 633 3 | 710 634 633 10 633 3 | yes |
| F710 | deciding_numbers | 8.2 11.8 .446 1.070 2 .495 1.063 10 10 1.3 | 8.2 11.8 .446 1.070 2 .495 1.063 10 10 1.3 | yes |
| F710 | bars | replicated: MI z >= 4 both, gallows O/E < .7 both, >= 3 of 10 pairs; not replicated: MI z < 2 both | replicated: MI z >= 4 both, gallows O/E < .7 both, >= 3 of 10 pairs; not replicated: MI z < 2 both | yes |
| F710 | readings_used | IT2a (ZL beside) | IT2a (ZL beside) | yes |
| F710 | other_reading_note | B reads 1.07 in ZL and 1.06 in IT2a: stable | B reads 1.07 in ZL and 1.06 in IT2a: stable | yes |
| F710 | more_units_note | not a power problem; B is at 1 | not a power problem; B is at 1 | yes |
| F710 | refs | 711 636 635 5 635 14 | 711 636 635 5 635 14 | yes |
| F717 | deciding_numbers | .075 95 .007 .140 .079 2 .083 25 .041 .26 | .075 95 .007 .140 .079 2 .083 25 .041 .26 | yes |
| F717 | bars | leaning: D >= .10 at p < .01 both; not leaning: 95% interval below .10 both | leaning: D >= .10 at p < .01 both; not leaning: 95% interval below .10 both | yes |
| F717 | gate | simulated editors 0/20 and 20/20 (passed) | simulated editors 0/20 and 20/20 (passed) | yes |
| F717 | units | ZL 103 marks under full lines, 372 under short; IT2a 136 / 373 | ZL 103 marks under full lines, 372 under short; IT2a 136 / 373 | yes |
| F717 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F717 | units_needed_factor | SE .0339 to .0128 so upper < .10 at D .075 7.0x | SE .0339 to .0128 so upper < .10 at D .075 7.0x | yes |
| F717 | factor_min | 7.0 | 7.0 | yes |
| F717 | factor_max | 7.0 | 7.0 | yes |
| F717 | estimate_basis | 95 .133 3.92 .10 | 95 .133 3.92 .10 | yes |
| F717 | refs | 718 639 638 9 638 53 | 718 639 638 9 638 53 | yes |
| F722 | rule_output | model at fault by count (36 of 38 >= 2/3), but registered control failed | model at fault by count (36 of 38 >= 2/3), but registered control failed | yes |
| F722 | deciding_numbers | 2 36 38 580 23.7 37.6 535 5.3 18.2 | 2 36 38 580 23.7 37.6 535 5.3 18.2 | yes |
| F722 | bars | search at fault >= 2/3 of cells; model at fault >= 2/3; else mixed | search at fault >= 2/3 of cells; model at fault >= 2/3; else mixed | yes |
| F722 | gate | 1% limit on reading cells failed (1.08, 1.45, 1.32%) and stays failed; 8/8 reruns match to 1e-9 | 1% limit on reading cells failed (1.08, 1.45, 1.32%) and stays failed; 8/8 reruns match to 1e-9 | yes |
| F722 | units | 38 cells (own cipher text) | 38 cells (own cipher text) | yes |
| F722 | more_units_note | superseded by F731 (T650) | superseded by F731 (T650) | yes |
| F722 | refs | 723 643 642 642 29 642 642 12 | 723 643 642 642 29 642 642 12 | yes |
| F728 | deciding_numbers | .885 580 .862 535 535 2 .87 | .885 580 .862 535 535 2 .87 | yes |
| F728 | bars | worth building if <= .85; not worth if > .95 | worth building if <= .85; not worth if > .95 | yes |
| F728 | gate | controls passed (0% = .913 ceiling, 100% = mdl) | controls passed (0% = .913 ceiling, 100% = mdl) | yes |
| F728 | units | 36 cells: 5 shares x 2 draws x 3 seeds, 2 texts | 36 cells: 5 shares x 2 draws x 3 seeds, 2 texts | yes |
| F728 | more_units_note | finer share grid (10 points) and more draws are cheap; no interval was logged | finer share grid (10 points) and more draws are cheap; no interval was logged | yes |
| F728 | refs | 729 646 645 645 40 645 645 51 | 729 646 645 645 40 645 645 51 | yes |
| F731 | rule_output | mixed (T580 B and T535 B point opposite ways) | mixed (T580 B and T535 B point opposite ways) | yes |
| F731 | deciding_numbers | 2 10 36 580 10 18 17 18 535 | 2 10 36 580 10 18 17 18 535 | yes |
| F731 | bars | >= 24 of 36 either way | >= 24 of 36 either way | yes |
| F731 | gate | controls passed (true splits 0% gap, nothing pinned 1e-9) | controls passed (true splits 0% gap, nothing pinned 1e-9) | yes |
| F731 | units | 36 cells | 36 cells | yes |
| F731 | refs | 732 651 650 650 5 650 650 11 | 732 651 650 650 5 650 650 11 | yes |
| F734 | rule_output | undecided (gap +20.84 lies outside both bands, on the side the rule did not name) | undecided (gap +20.84 lies outside both bands, on the side the rule did not name) | yes |
| F734 | deciding_numbers | 20.84 95 18.72 23.03 98.32 77.48 | 20.84 95 18.72 23.03 98.32 77.48 | yes |
| F734 | bars | less reliable: gap <= -5, interval off 0; as reliable: interval inside -3..+3 | less reliable: gap <= -5, interval off 0; as reliable: interval inside -3..+3 | yes |
| F734 | gate | self-agreement 100%, planted drops found 20/20 | self-agreement 100%, planted drops found 20/20 | yes |
| F734 | units | 1,905 lines | 1,905 lines | yes |
| F734 | readings_used | ZL3b, IT2a, GC2a | ZL3b, IT2a, GC2a | yes |
| F734 | more_units_note | interval is tight (+-2.2) | interval is tight (+-2.2) | yes |
| F734 | refs | 735 655 654 13 654 13 | 735 655 654 13 654 13 | yes |
| F738 | rule_output | undecided (gap +9.19 outside both bands, other way from the worry) | undecided (gap +9.19 outside both bands, other way from the worry) | yes |
| F738 | deciding_numbers | 98.02 88.83 9.19 95 7.86 10.56 | 98.02 88.83 9.19 95 7.86 10.56 | yes |
| F738 | bars | less reliable: gap <= -5; as reliable: inside -3..+3 | less reliable: gap <= -5; as reliable: inside -3..+3 | yes |
| F738 | gate | self-agreement 100%; planted found, all-position not | self-agreement 100%; planted found, all-position not | yes |
| F738 | units | 3,687 lines in the gap table; 3,793 readable line ends, 3,719 unanimous | 3,687 lines in the gap table; 3,793 readable line ends, 3,719 unanimous | yes |
| F738 | readings_used | ZL3b, IT2a, GC2a | ZL3b, IT2a, GC2a | yes |
| F738 | estimate_basis | .142 .144 .142 .152 | .142 .144 .142 .152 | yes |
| F738 | refs | 739 660 659 12 659 12 | 739 660 659 12 659 12 | yes |
| F742 | deciding_numbers | .0887 .0890 .0609 .0634 20 | .0887 .0890 .0609 .0634 20 | yes |
| F742 | bars | can: all six shares within 20% and 12 traits kept; cannot: y below half in both | can: all six shares within 20% and 12 traits kept; cannot: y below half in both | yes |
| F742 | gate | no-freedom texts equal T595 byte for byte; chooser reaches made-up targets | no-freedom texts equal T595 byte for byte; chooser reaches made-up targets | yes |
| F742 | units | 5 seeds per section; 5 extra A seeds exploratory (p .11) | 5 seeds per section; 5 extra A seeds exploratory (p .11) | yes |
| F742 | units_needed_factor | p .11 to .05 on seeds 1.8x | p .11 to .05 on seeds 1.8x | yes |
| F742 | factor_min | 1.8 | 1.8 | yes |
| F742 | factor_max | 1.8 | 1.8 | yes |
| F742 | estimate_basis | .11 1.23 | .11 1.23 | yes |
| F742 | refs | 743 650 649 649 139 649 649 155 | 743 650 649 649 139 649 649 155 | yes |
| F758 | deciding_numbers | .245 .302 .188 4 .135 .216 .053 .011 2 .352 .413 .289 2 .268 .318 .218 | .245 .302 .188 4 .135 .216 .053 .011 2 .352 .413 .289 2 .268 .318 .218 | yes |
| F758 | gate | exact null checked; plants 20/20 | exact null checked; plants 20/20 | yes |
| F758 | units | ZL B 1,432 lines; D4 655 lines | ZL B 1,432 lines; D4 655 lines | yes |
| F758 | readings_used | ZL3b (IT2a, GC2a beside) | ZL3b (IT2a, GC2a beside) | yes |
| F758 | other_reading_note | IT2a-B and GC2a-B intervals clear D4's; A stays above D4's mean in every reading so 'unusual' can never be met | IT2a-B and GC2a-B intervals clear D4's; A stays above D4's mean in every reading so 'unusual' can never be met | yes |
| F758 | more_units_note | whole book in; D4 is fixed | whole book in; D4 is fixed | yes |
| F758 | units_needed_factor | ZL B SE .029 to .0145 to clear D4's upper bound 4.0x | ZL B SE .029 to .0145 to clear D4's upper bound 4.0x | yes |
| F758 | factor_min | 4.0 | 4.0 | yes |
| F758 | factor_max | 4.0 | 4.0 | yes |
| F758 | estimate_basis | 4 | 4 | yes |
| F758 | refs | 759 668 667 37 667 52 | 759 668 667 37 667 52 | yes |
| F761 | deciding_numbers | .0023 .0149 .002 2 .007 .0642 .0636 .15 2 .25 | .0023 .0149 .002 2 .007 .0642 .0636 .15 2 .25 | yes |
| F761 | bars | topic: S>H and S>X both p < .01; none: both p > .05 | topic: S>H and S>X both p < .01; none: both p > .05 | yes |
| F761 | gate | shuffle control 11 and 6 of 200 at p<.05 (bar 16); planted section words 20/20; hand plant found 9/20 (T656) | shuffle control 11 and 6 of 200 at p<.05 (bar 16); planted section words 20/20; hand plant found 9/20 (T656) | yes |
| F761 | units | pairs 3,839 / 2,611 / 2,936 / 12,807; 64 pages movable in hand null | pairs 3,839 / 2,611 / 2,936 / 12,807; 64 pages movable in hand null | yes |
| F761 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F761 | units_needed_factor | hand plant 9 of 20 2.7x | hand plant 9 of 20 2.7x | yes |
| F761 | factor_min | 2.7 | 2.7 | yes |
| F761 | factor_max | 2.7 | 2.7 | yes |
| F761 | estimate_basis | 9 20 656 | 9 20 656 | yes |
| F761 | refs | 762 670 669 669 80 669 669 80 | 762 670 669 669 80 669 669 80 | yes |
| F765 | rule_output | undecided (OR between 1.2 and 1.5, p tiny) | undecided (OR between 1.2 and 1.5, p tiny) | yes |
| F765 | deciding_numbers | 1.33 .0001 .80 .82 | 1.33 .0001 .80 .82 | yes |
| F765 | bars | replicates: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05 | replicates: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05 | yes |
| F765 | gate | planted OR 2.0 found 20/20; unplanted 0/20; F452's 2.24 reproduced | planted OR 2.0 found 20/20; unplanted 0/20; F452's 2.24 reproduced | yes |
| F765 | units | 2,242 gaps in GC2a | 2,242 gaps in GC2a | yes |
| F765 | readings_used | GC2a (ZL beside) | GC2a (ZL beside) | yes |
| F765 | other_reading_note | no unused independent reading with many marks (RF1b derived, FG2a has 4) | no unused independent reading with many marks (RF1b derived, FG2a has 4) | yes |
| F765 | more_units_note | p is .0001: the gap to the bar is effect size, not power | p is .0001: the gap to the bar is effect size, not power | yes |
| F765 | estimate_basis | 682 | 682 | yes |
| F765 | refs | 766 681 680 5 680 15 | 766 681 680 5 680 15 | yes |
| F766 | rule_output | undecided (OR 1.48 just under 1.5, p .050 vs .01) | undecided (OR 1.48 just under 1.5, p .050 vs .01) | yes |
| F766 | deciding_numbers | 1.48 .050 .048 1.41 1.70 .50 | 1.48 .050 .048 1.41 1.70 .50 | yes |
| F766 | bars | crowding: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05 | crowding: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05 | yes |
| F766 | gate | planted OR 2.0 found; unplanted below false-call bar | planted OR 2.0 found; unplanted below false-call bar | yes |
| F766 | units | 54 variable lines | 54 variable lines | yes |
| F766 | readings_used | ZL3b vs GC2a (IT2a beside) | ZL3b vs GC2a (IT2a beside) | yes |
| F766 | other_reading_note | IT2a marks no uncertain spaces | IT2a marks no uncertain spaces | yes |
| F766 | units_needed_factor | p .048 to .01 at OR 1.48 2.0x | p .048 to .01 at OR 1.48 2.0x | yes |
| F766 | factor_min | 2.0 | 2.0 | yes |
| F766 | factor_max | 2.0 | 2.0 | yes |
| F766 | estimate_basis | .048 1.66 2.33 | .048 1.66 2.33 | yes |
| F766 | refs | 767 682 681 10 681 11 | 767 682 681 10 681 11 | yes |
| F783 | rule_output | mixed (ZL rho interval above 0 but under .3; IT2a unlike) | mixed (ZL rho interval above 0 but under .3; IT2a unlike) | yes |
| F783 | deciding_numbers | .200 .021 .287 2 1 7 1.21 4 7 | .200 .021 .287 2 1 7 1.21 4 7 | yes |
| F783 | bars | line-like: interval > .3 and >= 5 of 7; unlike: interval includes 0 and <= 2 of 7 | line-like: interval > .3 and >= 5 of 7; unlike: interval includes 0 and <= 2 of 7 | yes |
| F783 | gate | synthetic 17/20 (bar 16); shuffle 20/20 | synthetic 17/20 (bar 16); shuffle 20/20 | yes |
| F783 | units | 89 eligible pairs, page bootstrap | 89 eligible pairs, page bootstrap | yes |
| F783 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F783 | other_reading_note | IT2a already unlike | IT2a already unlike | yes |
| F783 | estimate_basis | 4 7 | 4 7 | yes |
| F783 | refs | 784 703 702 702 3 702 702 287 | 784 703 702 702 3 702 702 287 | yes |
| F784 | rule_output | untestable for item 9 and G; item 11's F testable only | untestable for item 9 and G; item 11's F testable only | yes |
| F784 | deciding_numbers | 20 3 3 5 1 3 0 1 2 19 18 19 12 17 15 2 | 20 3 3 5 1 3 0 1 2 19 18 19 12 17 15 2 | yes |
| F784 | bars | 16 of 20 per hand; shared needs >= 2 testable hands | 16 of 20 per hand; shared needs >= 2 testable hands | yes |
| F784 | gate | pooled ZL reproduced (plume z 7.36, G -.115, F .218) | pooled ZL reproduced (plume z 7.36, G -.115, F .218) | yes |
| F784 | units | three hands (hand 1 = 112 of A's 114 pages) | three hands (hand 1 = 112 of A's 114 pages) | yes |
| F784 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F784 | units_needed_factor | plume d=3 13.5x; plume d=5 6.1x | plume d=3 13.5x; plume d=5 6.1x | yes |
| F784 | factor_min | 6.1 | 6.1 | yes |
| F784 | factor_max | 13.5 | 13.5 | yes |
| F784 | decisive_factor | 13.5 | 13.5 | yes |
| F784 | decisive_note | second-best hand at d=3 (critical value 1.645 assumed) | second-best hand at d=3 (critical value 1.645 assumed) | yes |
| F784 | estimate_basis | 20 | 20 | yes |
| F784 | refs | 785 701 700 29 700 25 | 785 701 700 29 700 25 | yes |
| F785 | rule_output | mixed (2 of 19 manuscripts positive: not none, not a quarter) | mixed (2 of 19 manuscripts positive: not none, not a quarter) | yes |
| F785 | deciding_numbers | 1 1.333 .176 2 1.143 .117 1.098 .053 0 21 1 15 20 | 1 1.333 .176 2 1.143 .117 1.098 .053 0 21 1 15 20 | yes |
| F785 | gate | ZL reference reproduced; gate frozen at 436cef2 | ZL reference reproduced; gate frozen at 436cef2 | yes |
| F785 | units | 19 gated manuscripts of 21 | 19 gated manuscripts of 21 | yes |
| F785 | readings_used | 21 manuscripts (T652) + ZL | 21 manuscripts (T652) + ZL | yes |
| F785 | more_units_note | manuscript set fixed by T652 | manuscript set fixed by T652 | yes |
| F785 | units_needed_factor | best manuscript H1 d=15 1.2x | best manuscript H1 d=15 1.2x | yes |
| F785 | factor_min | 1.2 | 1.2 | yes |
| F785 | factor_max | 1.2 | 1.2 | yes |
| F785 | estimate_basis | 16 | 16 | yes |
| F785 | refs | 786 695 694 12 694 61 | 786 695 694 12 694 61 | yes |
| F788 | rule_output | undecided (ZL p .16 between .05 and .2; IT2a p .034 crosses) | undecided (ZL p .16 between .05 and .2; IT2a p .034 crosses) | yes |
| F788 | deciding_numbers | 23 19.1 1.20 .16 2 27 19.9 1.36 .034 2.23 2.60 | 23 19.1 1.20 .16 2 27 19.9 1.36 .034 2.23 2.60 | yes |
| F788 | bars | crosses: p < .05; stops: gate passed and p > .2 | crosses: p < .05; stops: gate passed and p > .2 | yes |
| F788 | gate | gate 20/20 both readings, zero margin (cut +36% vs plant +37%); T743 power 53.5% (ZL) | gate 20/20 both readings, zero margin (cut +36% vs plant +37%); T743 power 53.5% (ZL) | yes |
| F788 | units | 516 same-page breaks | 516 same-page breaks | yes |
| F788 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F788 | other_reading_note | GC2a (T658 used three readings) could be the tie-breaker | GC2a (T658 used three readings) could be the tie-breaker | yes |
| F788 | units_needed_factor | T743 power .535 to .80 2.1x; O/E 1.20 at p .16 to p .05 2.7x | T743 power .535 to .80 2.1x; O/E 1.20 at p .16 to p .05 2.7x | yes |
| F788 | factor_min | 2.1 | 2.1 | yes |
| F788 | factor_max | 2.7 | 2.7 | yes |
| F788 | estimate_basis | 743 53.5 743 743 .16 .99 | 743 53.5 743 743 .16 .99 | yes |
| F788 | refs | 789 706 705 705 3 705 705 58 | 789 706 705 705 3 705 705 58 | yes |
| F789 | rule_output | partial (D fits, but 10 of 12 traits kept; needs all 12) | partial (D fits, but 10 of 12 traits kept; needs all 12) | yes |
| F789 | deciding_numbers | 1 .049 .069 .359 .187 .311 .238 .2368 1 1 .254 | 1 .049 .069 .359 .187 .311 .238 .2368 1 1 .254 | yes |
| F789 | bars | fits: median D in -.089..+.111 and all 12 traits; refuted: no arm below +.15 | fits: median D in -.089..+.111 and all 12 traits; refuted: no arm below +.15 | yes |
| F789 | gate | q 0 equals T595 byte for byte; texts read back | q 0 equals T595 byte for byte; texts read back | yes |
| F789 | units | 5 seeds per arm | 5 seeds per arm | yes |
| F789 | more_units_note | near-repeat misses on every seed and q 0 already spreads .274-.488; more seeds will not fix it | near-repeat misses on every seed and q 0 already spreads .274-.488; more seeds will not fix it | yes |
| F789 | refs | 790 707 706 5 706 33 | 790 707 706 5 706 33 | yes |
| F793 | deciding_numbers | 20 5 2 20 10 2 5.6 8.1 5.7 15 66 | 20 5 2 20 10 2 5.6 8.1 5.7 15 66 | yes |
| F793 | gate | k=0 reproduces T472: 192 of 192 identical | k=0 reproduces T472: 192 of 192 identical | yes |
| F793 | units | 20 draws per k | 20 draws per k | yes |
| F793 | refs | 794 495 494 494 172 494 494 165 | 794 495 494 494 172 494 494 165 | yes |
| F795 | rule_output | mixed (1>2 gate fails by 2; 'even' fails at testable positions) | mixed (1>2 gate fails by 2; 'even' fails at testable positions) | yes |
| F795 | deciding_numbers | 1 2 23 711 2.23 1.38 3.09 2 3 1.35 1.80 1.61 | 1 2 23 711 2.23 1.38 3.09 2 3 1.35 1.80 1.61 | yes |
| F795 | bars | front-loaded: 1>2 testable and its interval above the middle's; even: all testable intervals overlap | front-loaded: 1>2 testable and its interval above the middle's; even: all testable intervals overlap | yes |
| F795 | gate | gate target 14 vs cut 16 (ZL), 12 vs 14 (IT2a), 16 vs 18 (GC2a): margin -2 in all three | gate target 14 vs cut 16 (ZL), 12 vs 14 (IT2a), 16 vs 18 (GC2a): margin -2 in all three | yes |
| F795 | units | 711 / 717 / 746 first-to-second transitions | 711 / 717 / 746 first-to-second transitions | yes |
| F795 | readings_used | ZL3b, IT2a, GC2a | ZL3b, IT2a, GC2a | yes |
| F795 | other_reading_note | all three fail by 2 | all three fail by 2 | yes |
| F795 | units_needed_factor | ZL 3.2x; IT2a 3.2x; GC2a 2.8x | ZL 3.2x; IT2a 3.2x; GC2a 2.8x | yes |
| F795 | factor_min | 2.8 | 2.8 | yes |
| F795 | factor_max | 3.2 | 3.2 | yes |
| F795 | decisive_factor | 3.2 | 3.2 | yes |
| F795 | estimate_basis | 1.40 711 2.49 80 | 1.40 711 2.49 80 | yes |
| F795 | refs | 796 708 707 7 707 11 | 796 708 707 7 707 11 | yes |
| F796 | deciding_numbers | .079 .088 .242 2 .171 .060 .281 2,492 2,413 .016 2 .002 | .079 .088 .242 2 .171 .060 .281 2,492 2,413 .016 2 .002 | yes |
| F796 | bars | general glance: rho > .3 and p < .05; opener habit: rho includes 0 and total p > .2 | general glance: rho > .3 and p < .05; opener habit: rho includes 0 and total p > .2 | yes |
| F796 | gate | synthetic 20/20, shuffle 19/20, plant 1.37 20/20 | synthetic 20/20, shuffle 19/20, plant 1.37 20/20 | yes |
| F796 | units | 2,492 mid-line pairs | 2,492 mid-line pairs | yes |
| F796 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F796 | more_units_note | excess 3-5% vs 37% planted | excess 3-5% vs 37% planted | yes |
| F796 | refs | 797 709 708 708 3 708 708 3 | 797 709 708 708 3 708 708 3 | yes |
| F798 | rule_output | descriptive only (items 1 and 3 have no plant, so no gate) | descriptive only (items 1 and 3 have no plant, so no gate) | yes |
| F798 | deciding_numbers | 3 6.67 7.61 8.64 1 3 1 .55 .18 .74 2 219 | 3 6.67 7.61 8.64 1 3 1 .55 .18 .74 2 219 | yes |
| F798 | bars | shared if every testable hand positive; untestable if < 2 hands pass | shared if every testable hand positive; untestable if < 2 hands pass | yes |
| F798 | gate | pooled ZL reproduces T389 | pooled ZL reproduces T389 | yes |
| F798 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F798 | estimate_basis | 718 873 | 718 873 | yes |
| F798 | refs | 799 690 689 689 8 689 689 21 | 799 690 689 689 8 689 689 21 | yes |
| F799 | rule_output | untestable for item 2; item 7 has no plant | untestable for item 2; item 7 has no plant | yes |
| F799 | deciding_numbers | 2 1 0 3 20 1 3 3 4 20 20 | 2 1 0 3 20 1 3 3 4 20 20 | yes |
| F799 | bars | 16 of 20 per hand | 16 of 20 per hand | yes |
| F799 | gate | false positives 0 of 20; T389 reproduced to 1e-9 | false positives 0 of 20; T389 reproduced to 1e-9 | yes |
| F799 | units | hand 2 has 9,546 pairs, hand 1 8,970, hand 3 9,793 | hand 2 has 9,546 pairs, hand 1 8,970, hand 3 9,793 | yes |
| F799 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F799 | units_needed_factor | hand 3 d=3 at bar z 4 2.5x; hand 1 d=1 at bar z 4 3.6x; hand 2 d=0 at bar z 4 5.7x | hand 3 d=3 at bar z 4 2.5x; hand 1 d=1 at bar z 4 3.6x; hand 2 d=0 at bar z 4 5.7x | yes |
| F799 | factor_min | 2.5 | 2.5 | yes |
| F799 | factor_max | 5.7 | 5.7 | yes |
| F799 | decisive_factor | 3.7 | 3.7 | yes |
| F799 | decisive_note | two hands must pass; best two are hands 3 and 1 | two hands must pass; best two are hands 3 and 1 | yes |
| F799 | estimate_basis | 4 4.84 3 3.03 | 4 4.84 3 3.03 | yes |
| F799 | refs | 800 691 690 690 13 690 690 29 | 800 691 690 690 13 690 690 29 | yes |
| F801 | rule_output | mixed (ZL not significant; GC2a significant but point above 1.5 with interval on 1) | mixed (ZL not significant; GC2a significant but point above 1.5 with interval on 1) | yes |
| F801 | deciding_numbers | 1.32 .23 .66 2.56 2 1.94 .037 .89 4.40 | 1.32 .23 .66 2.56 2 1.94 .037 .89 4.40 | yes |
| F801 | bars | gap: both readings OR > 1 and p < .05; none: every interval includes 1 and point < 1.5 | gap: both readings OR > 1 and p < .05; none: every interval includes 1 and point < 1.5 | yes |
| F801 | gate | both gates passed (plant OR 2); fixture mutations caught | both gates passed (plant OR 2); fixture mutations caught | yes |
| F801 | units | ZL 20/248 vs 28/536; GC2a 21/227 vs 20/528; 34 and 32 informative pages | ZL 20/248 vs 28/536; GC2a 21/227 vs 20/528; 34 and 32 informative pages | yes |
| F801 | readings_used | ZL3b, GC2a | ZL3b, GC2a | yes |
| F801 | other_reading_note | IT2a marks no uncertain spaces | IT2a marks no uncertain spaces | yes |
| F801 | units_needed_factor | ZL p .23 to .05 5.0x; GC2a interval to clear 1 1.5x | ZL p .23 to .05 5.0x; GC2a interval to clear 1 1.5x | yes |
| F801 | factor_min | 1.5 | 1.5 | yes |
| F801 | factor_max | 5.0 | 5.0 | yes |
| F801 | estimate_basis | .23 .74 2 | .23 .74 2 | yes |
| F801 | refs | 802 712 711 11 711 10 | 802 712 711 11 711 10 | yes |
| F802 | deciding_numbers | .093 .189 .23 .119 .038 .13 .133 .039 | .093 .189 .23 .119 .038 .13 .133 .039 | yes |
| F802 | bars | favored: A >= +.23 and B >= +.13 with all traits; refuted: both <= 0 | favored: A >= +.23 and B >= +.13 with all traits; refuted: both <= 0 | yes |
| F802 | gate | arm a equals T595 byte for byte | arm a equals T595 byte for byte | yes |
| F802 | units | 5 seeds per section | 5 seeds per section | yes |
| F802 | more_units_note | A tops out at +.189 and shuffled closes do as well; more seeds will not reach +.23 | A tops out at +.189 and shuffled closes do as well; more seeds will not reach +.23 | yes |
| F802 | refs | 803 711 710 4 710 21 | 803 711 710 4 710 21 | yes |
| F804 | rule_output | untestable (item 6 gate fails in every hand; item 10 has no plant) | untestable (item 6 gate fails in every hand; item 10 has no plant) | yes |
| F804 | deciding_numbers | 6 0 1 20 2 4 20 0 2.3 2.8 4 0 1 2.6 2 4.9 3 4.1 | 6 0 1 20 2 4 20 0 2.3 2.8 4 0 1 2.6 2 4.9 3 4.1 | yes |
| F804 | bars | 16 of 20; item bar z0 4 | 16 of 20; item bar z0 4 | yes |
| F804 | gate | pooled ZL item 6 (+.0529) and item 10 (.7768) reproduce T389 | pooled ZL item 6 (+.0529) and item 10 (.7768) reproduce T389 | yes |
| F804 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F804 | units_needed_factor | full plant, d=3 at bar z0 4 2.5x; half plant (z0 halves, about 1.4) 12.0x | full plant, d=3 at bar z0 4 2.5x; half plant (z0 halves, about 1.4) 12.0x | yes |
| F804 | factor_min | 2.5 | 2.5 | yes |
| F804 | factor_max | 12.0 | 12.0 | yes |
| F804 | decisive_factor | 10.4 | 10.4 | yes |
| F804 | estimate_basis | 0 4 0 4.84 2.8 2 4 20 | 0 4 0 4.84 2.8 2 4 20 | yes |
| F804 | refs | 805 693 692 4 692 9 | 805 693 692 4 692 9 | yes |
| F805 | rule_output | untestable (< 2 hands pass; only hand 1) | untestable (< 2 hands pass; only hand 1) | yes |
| F805 | deciding_numbers | 1 16 20 .23 2 8 20 3 12 20 .13 .474 .207 .310 0 | 1 16 20 .23 2 8 20 3 12 20 .13 .474 .207 .310 0 | yes |
| F805 | bars | 16 of 20 per hand; shared if >= 2 testable hands | 16 of 20 per hand; shared if >= 2 testable hands | yes |
| F805 | gate | calibration passed (3,000 draws) | calibration passed (3,000 draws) | yes |
| F805 | units | final lines 132 / 139 / 257 | final lines 132 / 139 / 257 | yes |
| F805 | readings_used | ZL3b (IT2a hand 1 only, GC2a none) | ZL3b (IT2a hand 1 only, GC2a none) | yes |
| F805 | other_reading_note | IT2a and GC2a pass fewer hands | IT2a and GC2a pass fewer hands | yes |
| F805 | units_needed_factor | hand 2 d=8 3.1x; hand 3 d=12 1.7x | hand 2 d=8 3.1x; hand 3 d=12 1.7x | yes |
| F805 | factor_min | 1.7 | 1.7 | yes |
| F805 | factor_max | 3.1 | 3.1 | yes |
| F805 | decisive_factor | 1.7 | 1.7 | yes |
| F805 | decisive_note | hand 3 is the second hand needed | hand 3 is the second hand needed | yes |
| F805 | estimate_basis | 20 | 20 | yes |
| F805 | refs | 806 718 717 3 717 6 | 806 718 717 3 717 6 | yes |
| F806 | rule_output | untestable (A 1 of 20, B 5 of 20) | untestable (A 1 of 20, B 5 of 20) | yes |
| F806 | deciding_numbers | 1 20 5 20 .026 .165 0 | 1 20 5 20 .026 .165 0 | yes |
| F806 | bars | 16 of 20 | 16 of 20 | yes |
| F806 | units | used paragraphs A 135, B 361 | used paragraphs A 135, B 361 | yes |
| F806 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F806 | units_needed_factor | report's own estimate: ~8x 8.0x; B d=5 6.1x | report's own estimate: ~8x 8.0x; B d=5 6.1x | yes |
| F806 | factor_min | 6.1 | 6.1 | yes |
| F806 | factor_max | 8.0 | 8.0 | yes |
| F806 | decisive_factor | 8.0 | 8.0 | yes |
| F806 | decisive_note | T716's own estimate | T716's own estimate | yes |
| F806 | estimate_basis | 8 | 8 | yes |
| F806 | refs | 807 717 716 18 716 4 | 807 717 716 18 716 4 | yes |
| F809 | rule_output | item 4 'one hand's' by rule only because gap half fails control in hands 2 and 3 | item 4 'one hand's' by rule only because gap half fails control in hands 2 and 3 | yes |
| F809 | deciding_numbers | 2.65 2 1.59 3 161 17 1.8 0.1 | 2.65 2 1.59 3 161 17 1.8 0.1 | yes |
| F809 | gate | gate ZL 20/20 hands 1-3; gap control failed | gate ZL 20/20 hands 1-3; gap control failed | yes |
| F809 | units | 161 and 17 stem splits (hands 2, 3) | 161 and 17 stem splits (hands 2, 3) | yes |
| F809 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F809 | more_units_note | control miss is not power (a null shows z 2.65) | control miss is not power (a null shows z 2.65) | yes |
| F809 | refs | 810 692 691 691 12 691 691 12 | 810 692 691 691 12 691 691 12 | yes |
| F812 | rule_output | untestable (14-22% of lines are clean; every cell gate < 16) | untestable (14-22% of lines are clean; every cell gate < 16) | yes |
| F812 | deciding_numbers | 20 1 7 6 10 2 5 168 27 205 93 | 20 1 7 6 10 2 5 168 27 205 93 | yes |
| F812 | bars | 16 of 20 per cell | 16 of 20 per cell | yes |
| F812 | gate | gate committed at 8d159758; calibration passed | gate committed at 8d159758; calibration passed | yes |
| F812 | units | clean fraction 14.3-23.4% (results/t723/gate.md) | clean fraction 14.3-23.4% (results/t723/gate.md) | yes |
| F812 | readings_used | ZL3b, IT2a, GC2a | ZL3b, IT2a, GC2a | yes |
| F812 | units_needed_factor | B main d=10 2.3x; A first d=7 3.8x; B first d=2 28.6x | B main d=10 2.3x; A first d=7 3.8x; B first d=2 28.6x | yes |
| F812 | factor_min | 2.3 | 2.3 | yes |
| F812 | factor_max | 28.6 | 28.6 | yes |
| F812 | decisive_factor | 2.3 | 2.3 | yes |
| F812 | decisive_note | B continuing-line last word only; other cells 3.8 to over 150 | B continuing-line last word only; other cells 3.8 to over 150 | yes |
| F812 | estimate_basis | 20 | 20 | yes |
| F812 | refs | 813 724 723 25 723 26 | 813 724 723 25 723 26 | yes |
| F823 | rule_output | mixed (intervals touch 1 and the bar by a hair) | mixed (intervals touch 1 and the bar by a hair) | yes |
| F823 | deciding_numbers | 1.169 .998 1.326 2 1.172 .986 1.351 2 1.209 1.001 1.406 | 1.169 .998 1.326 2 1.172 .986 1.351 2 1.209 1.001 1.406 | yes |
| F823 | bars | unit habit: interval above 1 in all three; first-glyph habit: every interval includes 1 and point < 1.2 | unit habit: interval above 1 in all three; first-glyph habit: every interval includes 1 and point < 1.2 | yes |
| F823 | gate | gate 18, 19, 19 of 20 (passed) | gate 18, 19, 19 of 20 (passed) | yes |
| F823 | units | 610 of 1,414 ZL lines kept (those with a same-glyph line-mate) | 610 of 1,414 ZL lines kept (those with a same-glyph line-mate) | yes |
| F823 | readings_used | ZL3b, IT2a, GC2a | ZL3b, IT2a, GC2a | yes |
| F823 | units_needed_factor | ZL to clear 1 (z 2.02 to 1.96 already) 0.9x; IT2a 1.1x | ZL to clear 1 (z 2.02 to 1.96 already) 0.9x; IT2a 1.1x | yes |
| F823 | factor_min | 0.9 | 0.9 | yes |
| F823 | factor_max | 1.1 | 1.1 | yes |
| F823 | estimate_basis | 1 | 1 | yes |
| F823 | refs | 824 734 733 16 733 29 | 824 734 733 16 733 29 | yes |
| F824 | rule_output | untestable (only hand 2 and the herbal section pass) | untestable (only hand 2 and the herbal section pass) | yes |
| F824 | deciding_numbers | 1 17 18 2 1.47 .011 1.57 .0001 1.52 1 8 | 1 17 18 2 1.47 .011 1.57 .0001 1.52 1 8 | yes |
| F824 | bars | 16 of 20 per group; shared if every testable group exceeds expectation | 16 of 20 per group; shared if every testable group exceeds expectation | yes |
| F824 | gate | plan and gates committed at 3ea834d6 | plan and gates committed at 3ea834d6 | yes |
| F824 | units | 452 pairs; herbal 394 on 78 pages; hand 2 103 on 14 pages; hand 1 314 | 452 pairs; herbal 394 on 78 pages; hand 2 103 on 14 pages; hand 1 314 | yes |
| F824 | readings_used | ZL3b (IT2a beside) | ZL3b (IT2a beside) | yes |
| F824 | other_reading_note | IT2a gap marks move 149 of the 452 units (F888) | IT2a gap marks move 149 of the 452 units (F888) | yes |
| F824 | more_units_note | all 452 in | all 452 in | yes |
| F824 | units_needed_factor | hand 1: 17 vs 18 1.1x | hand 1: 17 vs 18 1.1x | yes |
| F824 | factor_min | 1.1 | 1.1 | yes |
| F824 | factor_max | 1.1 | 1.1 | yes |
| F824 | decisive_factor | 1.1 | 1.1 | yes |
| F824 | decisive_note | hand 1 is the second group needed | hand 1 is the second group needed | yes |
| F824 | estimate_basis | 17 18 6 | 17 18 6 | yes |
| F824 | refs | 825 737 736 4 736 3 | 825 737 736 4 736 3 | yes |
| F828 | rule_output | untestable (every gate cell 0-13 of 20) | untestable (every gate cell 0-13 of 20) | yes |
| F828 | deciding_numbers | 5 2 0 7 2 2 5 2 12 | 5 2 0 7 2 2 5 2 12 | yes |
| F828 | bars | 16 of 20 per cell | 16 of 20 per cell | yes |
| F828 | gate | gate committed at b02d5ed9 | gate committed at b02d5ed9 | yes |
| F828 | units | segments: words before a gap A 407, B 176; after A 197, B 160 | segments: words before a gap A 407, B 176; after A 197, B 160 | yes |
| F828 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F828 | units_needed_factor | IT2a B last d=12 1.7x; ZL B last d=7 3.8x; ZL A last d=0 >150 (gate at floor) | IT2a B last d=12 1.7x; ZL B last d=7 3.8x; ZL A last d=0 >150 (gate at floor) | yes |
| F828 | factor_min | 1.7 | 1.7 | yes |
| F828 | decisive_factor | 1.7 | 1.7 | yes |
| F828 | decisive_note | best cell (IT2a B last word); other cells 3.8 to over 150 | best cell (IT2a B last word); other cells 3.8 to over 150 | yes |
| F828 | estimate_basis | 20 | 20 | yes |
| F828 | refs | 829 739 738 48 738 5 | 829 739 738 48 738 5 | yes |
| F838 | rule_output | untestable (13 of 20 at 1.3), observed ratio 4.37 | untestable (13 of 20 at 1.3), observed ratio 4.37 | yes |
| F838 | deciding_numbers | 278 261 93.9 21.5 4.37 4.10 4.70 | 278 261 93.9 21.5 4.37 4.10 4.70 | yes |
| F838 | bars | 16 of 20 at a plant of 1.3 times the exchange expectation | 16 of 20 at a plant of 1.3 times the exchange expectation | yes |
| F838 | units | 227 lines | 227 lines | yes |
| F838 | readings_used | ZL3b, GC2a (IT2a beside) | ZL3b, GC2a (IT2a beside) | yes |
| F838 | units_needed_factor | d=13 1.5x | d=13 1.5x | yes |
| F838 | factor_min | 1.5 | 1.5 | yes |
| F838 | factor_max | 1.5 | 1.5 | yes |
| F838 | decisive_factor | 1.5 | 1.5 | yes |
| F838 | decisive_note | at a plant of 1.3; observed ratio is 4.37 | at a plant of 1.3; observed ratio is 4.37 | yes |
| F838 | estimate_basis | 20 3.4 | 20 3.4 | yes |
| F838 | refs | 839 745 744 4 744 20 | 839 745 744 4 744 20 | yes |
| F839 | rule_output | untestable (4 and 5 of 20 at odds 1.5) | untestable (4 and 5 of 20 at odds 1.5) | yes |
| F839 | deciding_numbers | 51 64 2 2 20 0 2 20 | 51 64 2 2 20 0 2 20 | yes |
| F839 | bars | 16 of 20 | 16 of 20 | yes |
| F839 | units | 51 / 64 lines | 51 / 64 lines | yes |
| F839 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F839 | units_needed_factor | ZL d=4 8.5x; IT2a d=5 6.1x | ZL d=4 8.5x; IT2a d=5 6.1x | yes |
| F839 | factor_min | 6.1 | 6.1 | yes |
| F839 | factor_max | 8.5 | 8.5 | yes |
| F839 | decisive_factor | 8.5 | 8.5 | yes |
| F839 | estimate_basis | 20 | 20 | yes |
| F839 | refs | 840 748 747 7 747 5 | 840 748 747 7 747 5 | yes |
| F840 | rule_output | untestable (plant completes 0 of 20) | untestable (plant completes 0 of 20) | yes |
| F840 | deciding_numbers | 47 46 44 42 2 3 3.0 9 9.0 | 47 46 44 42 2 3 3.0 9 9.0 | yes |
| F840 | bars | 16 of 20 per partner | 16 of 20 per partner | yes |
| F840 | units | 47 / 44 restarts, one per page | 47 / 44 restarts, one per page | yes |
| F840 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F840 | refs | 841 731 730 730 9 730 730 98 | 841 731 730 730 9 730 730 98 | yes |
| F841 | rule_output | untestable (15 of 20, needs 16) | untestable (15 of 20, needs 16) | yes |
| F841 | deciding_numbers | 2 467 14,574 .889 .520 .0001 2 .878 | 2 467 14,574 .889 .520 .0001 2 .878 | yes |
| F841 | bars | 16 of 20 for a 2:1 plant | 16 of 20 for a 2:1 plant | yes |
| F841 | units | 46 glyph-class pairs; 2,069 matched lines | 46 glyph-class pairs; 2,069 matched lines | yes |
| F841 | readings_used | ZL3b, IT2a (GC2a beside) | ZL3b, IT2a (GC2a beside) | yes |
| F841 | units_needed_factor | d=15 1.2x | d=15 1.2x | yes |
| F841 | factor_min | 1.2 | 1.2 | yes |
| F841 | factor_max | 1.2 | 1.2 | yes |
| F841 | decisive_factor | 1.2 | 1.2 | yes |
| F841 | decisive_note | knife-edge: 15 of 20 | knife-edge: 15 of 20 | yes |
| F841 | estimate_basis | 20 | 20 | yes |
| F841 | refs | 842 752 751 5 751 7 | 842 752 751 5 751 7 | yes |
| F843 | rule_output | untestable (14 of 20 in both readings) | untestable (14 of 20 in both readings) | yes |
| F843 | deciding_numbers | 1.3 14 20 2 200 80 1.45 | 1.3 14 20 2 200 80 1.45 | yes |
| F843 | bars | 16 of 20 | 16 of 20 | yes |
| F843 | readings_used | ZL3b, GC2a | ZL3b, GC2a | yes |
| F843 | units_needed_factor | raise .45 vs .30 2.2x | raise .45 vs .30 2.2x | yes |
| F843 | factor_min | 2.2 | 2.2 | yes |
| F843 | factor_max | 2.2 | 2.2 | yes |
| F843 | decisive_factor | 2.2 | 2.2 | yes |
| F843 | decisive_note | T750's own 80% point | T750's own 80% point | yes |
| F843 | estimate_basis | 80 .45 .30 | 80 .45 .30 | yes |
| F843 | refs | 844 751 750 3 750 26 | 844 751 750 3 750 26 | yes |
| F844 | deciding_numbers | 9 261 1998 1 2017 258 258 | 9 261 1998 1 2017 258 258 | yes |
| F844 | bars | copied: >= 90% appear first in Claston's file and in no earlier ZL-line file; separate: >= 50% in an earlier edition | copied: >= 90% appear first in Claston's file and in no earlier ZL-line file; separate: >= 50% in an earlier edition | yes |
| F844 | units | 261 marks; 379 ZL commas | 261 marks; 379 ZL commas | yes |
| F844 | readings_used | ZL editions, Claston, 1998 interlinear | ZL editions, Claston, 1998 interlinear | yes |
| F844 | refs | 845 749 748 25 748 7 | 845 749 748 25 748 7 | yes |
| F845 | rule_output | untestable (length-strata gates 9 and 11 of 20) | untestable (length-strata gates 9 and 11 of 20) | yes |
| F845 | deciding_numbers | 2 19 20 4.65 3.69 6.01 2 6.43 5.19 8.16 8 11 | 2 19 20 4.65 3.69 6.01 2 6.43 5.19 8.16 8 11 | yes |
| F845 | bars | 16 of 20 on each variant; survives if both variants hold | 16 of 20 on each variant; survives if both variants hold | yes |
| F845 | units | 85 and 126 informative strata | 85 and 126 informative strata | yes |
| F845 | readings_used | ZL3b, GC2a (IT2a lexicon) | ZL3b, GC2a (IT2a lexicon) | yes |
| F845 | other_reading_note | IT2a already used as lexicon | IT2a already used as lexicon | yes |
| F845 | units_needed_factor | d=9 2.7x; d=11 2.0x | d=9 2.7x; d=11 2.0x | yes |
| F845 | factor_min | 2.0 | 2.0 | yes |
| F845 | factor_max | 2.7 | 2.7 | yes |
| F845 | decisive_factor | 2.7 | 2.7 | yes |
| F845 | decisive_note | both length variants must pass; worse one is d=9 | both length variants must pass; worse one is d=9 | yes |
| F845 | estimate_basis | 20 | 20 | yes |
| F845 | refs | 846 754 753 48 753 21 | 846 754 753 48 753 21 | yes |
| F846 | rule_output | untestable (8 and 6 of 20) | untestable (8 and 6 of 20) | yes |
| F846 | deciding_numbers | 2 67 118 57 2 46 71 65 1 | 2 67 118 57 2 46 71 65 1 | yes |
| F846 | bars | 16 of 20 for odds 2 | 16 of 20 for odds 2 | yes |
| F846 | units | 32 and 22 informative strata | 32 and 22 informative strata | yes |
| F846 | readings_used | FG2a, CD2a, ZL3b, GC2a | FG2a, CD2a, ZL3b, GC2a | yes |
| F846 | other_reading_note | FG2a (202 pages) and CD2a (131 pages) are the only older readings | FG2a (202 pages) and CD2a (131 pages) are the only older readings | yes |
| F846 | units_needed_factor | FG2a d=8 3.1x; CD2a d=6 4.7x | FG2a d=8 3.1x; CD2a d=6 4.7x | yes |
| F846 | factor_min | 3.1 | 3.1 | yes |
| F846 | factor_max | 4.7 | 4.7 | yes |
| F846 | decisive_factor | 4.7 | 4.7 | yes |
| F846 | decisive_note | both older readings must pass; worse is d=6 | both older readings must pass; worse is d=6 | yes |
| F846 | estimate_basis | 20 2 | 20 2 | yes |
| F846 | refs | 847 756 755 14 755 27 | 847 756 755 14 755 27 | yes |
| F850 | rule_output | mixed (same-glyph half moves 1.7-1.8 paired SE, between 1 and 2) | mixed (same-glyph half moves 1.7-1.8 paired SE, between 1 and 2) | yes |
| F850 | deciding_numbers | 67.8 53.6 0.77 6.77 4.23 1.78 2 1.26 1.74 | 67.8 53.6 0.77 6.77 4.23 1.78 2 1.26 1.74 | yes |
| F850 | bars | writing: both halves <= 1 SE both readings; readers' choice: either half > 2 SE both readings | writing: both halves <= 1 SE both readings; readers' choice: either half > 2 SE both readings | yes |
| F850 | gate | gate 20, 20, 19, 20 of 20 passed | gate 20, 20, 19, 20 of 20 passed | yes |
| F850 | readings_used | ZL3b, GC2a | ZL3b, GC2a | yes |
| F850 | other_reading_note | IT2a marks no doubtful spaces | IT2a marks no doubtful spaces | yes |
| F850 | units_needed_factor | same-glyph half 1.78 SE to 2 SE 1.3x | same-glyph half 1.78 SE to 2 SE 1.3x | yes |
| F850 | factor_min | 1.3 | 1.3 | yes |
| F850 | factor_max | 1.3 | 1.3 | yes |
| F850 | estimate_basis | 2 | 2 | yes |
| F850 | refs | 851 755 754 5 754 5 | 851 755 754 5 754 5 | yes |
| F854 | rule_output | untestable (6 and 2 of 20) | untestable (6 and 2 of 20) | yes |
| F854 | deciding_numbers | 1.37 6 2 2 20 8 7 3 5 1.18 .036 .50 | 1.37 6 2 2 20 8 7 3 5 1.18 .036 .50 | yes |
| F854 | bars | 16 of 20 | 16 of 20 | yes |
| F854 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F854 | units_needed_factor | d=6 4.7x; d=2 28.6x | d=6 4.7x; d=2 28.6x | yes |
| F854 | factor_min | 4.7 | 4.7 | yes |
| F854 | factor_max | 28.6 | 28.6 | yes |
| F854 | decisive_factor | 28.6 | 28.6 | yes |
| F854 | decisive_note | both readings must pass; IT2a is d=2 | both readings must pass; IT2a is d=2 | yes |
| F854 | estimate_basis | 20 | 20 | yes |
| F854 | refs | 855 762 761 5 761 5 | 855 762 761 5 761 5 | yes |
| F858 | deciding_numbers | 1.26 4 5 20 2.01 .19 | 1.26 4 5 20 2.01 .19 | yes |
| F858 | bars | 16 of 20 | 16 of 20 | yes |
| F858 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F858 | units_needed_factor | d=4 8.5x; d=5 6.1x | d=4 8.5x; d=5 6.1x | yes |
| F858 | factor_min | 6.1 | 6.1 | yes |
| F858 | factor_max | 8.5 | 8.5 | yes |
| F858 | decisive_factor | 8.5 | 8.5 | yes |
| F858 | refs | 859 767 766 5 766 23 | 859 767 766 5 766 23 | yes |
| F859 | rule_output | untestable in ZL; IT2a passes its gate and the second word carries | untestable in ZL; IT2a passes its gate and the second word carries | yes |
| F859 | deciding_numbers | 28 620 15 10 20 1.31 .0097 2 1.29 .022 16 | 28 620 15 10 20 1.31 .0097 2 1.29 .022 16 | yes |
| F859 | bars | 16 of 20 per candidate; carries if p < .05 and O/E > 1 | 16 of 20 per candidate; carries if p < .05 and O/E > 1 | yes |
| F859 | units | about 620 paragraphs; 53 of 194 pages hold one | about 620 paragraphs; 53 of 194 pages hold one | yes |
| F859 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F859 | other_reading_note | IT2a already passes for the second-word candidate | IT2a already passes for the second-word candidate | yes |
| F859 | units_needed_factor | ZL second word d=15 1.2x; after gallows d=10 2.3x | ZL second word d=15 1.2x; after gallows d=10 2.3x | yes |
| F859 | factor_min | 1.2 | 1.2 | yes |
| F859 | factor_max | 2.3 | 2.3 | yes |
| F859 | decisive_factor | 2.3 | 2.3 | yes |
| F859 | decisive_note | both candidates must pass in ZL; second word alone 1.2 | both candidates must pass in ZL; second word alone 1.2 | yes |
| F859 | estimate_basis | 20 | 20 | yes |
| F859 | refs | 860 768 767 4 767 19 | 860 768 767 4 767 19 | yes |
| F860 | rule_output | neither by the literal rule, logged undecided (interval holds 0 and the plant) | neither by the literal rule, logged undecided (interval holds 0 and the plant) | yes |
| F860 | deciding_numbers | .053 .009 .113 1.106 1.053 2 .049 | .053 .009 .113 1.106 1.053 2 .049 | yes |
| F860 | bars | glance: interval above 0; index: below 0; neither: includes 0 with the gate passed | glance: interval above 0; index: below 0; neither: includes 0 with the gate passed | yes |
| F860 | gate | gate 19 of 20 (IT2a 17) | gate 19 of 20 (IT2a 17) | yes |
| F860 | units | 7,989 ZL B words whose partners differ | 7,989 ZL B words whose partners differ | yes |
| F860 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F860 | other_reading_note | IT2a agrees | IT2a agrees | yes |
| F860 | units_needed_factor | to exclude 0 at +.053 1.3x; to exclude plant +.10 5.6x; A cell d=10 2.3x; A cell d=6 4.7x | to exclude 0 at +.053 1.3x; to exclude plant +.10 5.6x; A cell d=10 2.3x; A cell d=6 4.7x | yes |
| F860 | factor_min | 1.3 | 1.3 | yes |
| F860 | factor_max | 5.6 | 5.6 | yes |
| F860 | estimate_basis | 3.92 .0306 1.96 .053 .10 | 3.92 .0306 1.96 .053 .10 | yes |
| F860 | refs | 861 769 768 36 768 3 | 861 769 768 36 768 3 | yes |
| F867 | rule_output | untestable (3 and 0 of 20) | untestable (3 and 0 of 20) | yes |
| F867 | deciding_numbers | 2 6.1 17.6 .37 .046 34 | 2 6.1 17.6 .37 .046 34 | yes |
| F867 | bars | 16 of 20 for a halved q share | 16 of 20 for a halved q share | yes |
| F867 | units | 62 of 664 line-2 units can move | 62 of 664 line-2 units can move | yes |
| F867 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F867 | more_units_note | structural: only 62 units can move | structural: only 62 units can move | yes |
| F867 | units_needed_factor | d=3 13.5x | d=3 13.5x | yes |
| F867 | factor_min | 13.5 | 13.5 | yes |
| F867 | factor_max | 13.5 | 13.5 | yes |
| F867 | estimate_basis | 20 62 | 20 62 | yes |
| F867 | refs | 868 776 775 4 775 3 | 868 776 775 4 775 3 | yes |
| F869 | rule_output | untestable (at most 1 of 20) | untestable (at most 1 of 20) | yes |
| F869 | deciding_numbers | .21 1.6 2.6 .58 .29 | .21 1.6 2.6 .58 .29 | yes |
| F869 | bars | 16 of 20 to tell the models apart | 16 of 20 to tell the models apart | yes |
| F869 | units | 3,000-4,000 usable pairs | 3,000-4,000 usable pairs | yes |
| F869 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F869 | units_needed_factor | SE 1.6 to .29 30.4x; SE 2.6 to .29 80.4x | SE 1.6 to .29 30.4x; SE 2.6 to .29 80.4x | yes |
| F869 | factor_min | 30.4 | 30.4 | yes |
| F869 | factor_max | 80.4 | 80.4 | yes |
| F869 | decisive_factor | 30.4 | 30.4 | yes |
| F869 | decisive_note | best case SE 1.6 to .29 | best case SE 1.6 to .29 | yes |
| F869 | refs | 870 778 777 4 777 24 | 870 778 777 4 777 24 | yes |
| F873 | rule_output | untestable (item 1 cannot calibrate; IT2a gates fail) | untestable (item 1 cannot calibrate; IT2a gates fail) | yes |
| F873 | deciding_numbers | 3 1 3 1 10 2 1 2 3 3 1 20 2 3 19 2 15 1 14 3 | 3 1 3 1 10 2 1 2 3 3 1 20 2 3 19 2 15 1 14 3 | yes |
| F873 | bars | 16 of 20 per hand; calibration within 10% | 16 of 20 per hand; calibration within 10% | yes |
| F873 | gate | addendum 2 committed before any IT2a gate | addendum 2 committed before any IT2a gate | yes |
| F873 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F873 | units_needed_factor | hand 1 d=15 1.2x; hand 3 d=14 1.3x | hand 1 d=15 1.2x; hand 3 d=14 1.3x | yes |
| F873 | factor_min | 1.2 | 1.2 | yes |
| F873 | factor_max | 1.3 | 1.3 | yes |
| F873 | decisive_factor | 1.2 | 1.2 | yes |
| F873 | decisive_note | item 3 in IT2a needs hand 1 as the second hand; item 1 is a calibration failure | item 3 in IT2a needs hand 1 as the second hand; item 1 is a calibration failure | yes |
| F873 | estimate_basis | 3 2 1 | 3 2 1 | yes |
| F873 | refs | 874 719 718 9 718 10 | 874 719 718 9 718 10 | yes |
| F874 | rule_output | undecided (ZL p .043 vs bar .0125; IT2a gate fails) | undecided (ZL p .043 vs bar .0125; IT2a gate fails) | yes |
| F874 | deciding_numbers | .028 .043 2 .033 .025 4 20 2 .023 .088 .015 .20 | .028 .043 2 .033 .025 4 20 2 .023 .088 .015 .20 | yes |
| F874 | bars | supported: ZL p <= .0125 and IT2a p <= .05; refuted: gate passed and neither | supported: ZL p <= .0125 and IT2a p <= .05; refuted: gate passed and neither | yes |
| F874 | gate | ZL gate passed (3% of a page's words); IT2a false calls 4 of 20 | ZL gate passed (3% of a page's words); IT2a false calls 4 of 20 | yes |
| F874 | units | 14 scored pairs in 9 genus groups (of 18 pairs in 10 groups) | 14 scored pairs in 9 genus groups (of 18 pairs in 10 groups) | yes |
| F874 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F874 | units_needed_factor | p .043 to .0125 1.7x; corrected p .088 to .0125 2.7x | p .043 to .0125 1.7x; corrected p .088 to .0125 2.7x | yes |
| F874 | factor_min | 1.7 | 1.7 | yes |
| F874 | factor_max | 2.7 | 2.7 | yes |
| F874 | refs | 875 783 782 3 782 3 | 875 783 782 3 782 3 | yes |
| F893 | deciding_numbers | 15 20 2 5 20 5 8 20 26.0 3.8 | 15 20 2 5 20 5 8 20 26.0 3.8 | yes |
| F893 | bars | 16 of 20 per gate in both readings | 16 of 20 per gate in both readings | yes |
| F893 | units | T790's B cell: 59 pages, 9,425 slots (ZL) | T790's B cell: 59 pages, 9,425 slots (ZL) | yes |
| F893 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F893 | other_reading_note | IT2a fails worse | IT2a fails worse | yes |
| F893 | more_units_note | 75% of null recurrences already fall in the same-quire class: structural | 75% of null recurrences already fall in the same-quire class: structural | yes |
| F893 | units_needed_factor | ZL local d=15 1.2x; IT2a local d=5 6.1x; book-wide d=5 6.1x; book-wide d=8 3.1x | ZL local d=15 1.2x; IT2a local d=5 6.1x; book-wide d=5 6.1x; book-wide d=8 3.1x | yes |
| F893 | factor_min | 1.2 | 1.2 | yes |
| F893 | factor_max | 6.1 | 6.1 | yes |
| F893 | decisive_factor | 6.1 | 6.1 | yes |
| F893 | decisive_note | all four gates must pass; local plant ZL is 1.2 but the class structure caps it | all four gates must pass; local plant ZL is 1.2 but the class structure caps it | yes |
| F893 | estimate_basis | 20 | 20 | yes |
| F893 | refs | 894 800 799 59 799 60 | 894 800 799 59 799 60 | yes |
| F894 | deciding_numbers | 7.5 7.4 2 .0002 0.3 .37 2 1.5 .061 3.2 2.8 3.7 2.7 | 7.5 7.4 2 .0002 0.3 .37 2 1.5 .061 3.2 2.8 3.7 2.7 | yes |
| F894 | bars | supported: A and B p <= .05 in both; refuted: B p > .05 in both | supported: A and B p <= .05 in both; refuted: B p > .05 in both | yes |
| F894 | gate | gate from chance rates passed; false rate 6.5-7.5% at nominal 5% | gate from chance rates passed; false rate 6.5-7.5% at nominal 5% | yes |
| F894 | units | 414 B paragraphs; 331 last lines long enough for B | 414 B paragraphs; 331 last lines long enough for B | yes |
| F894 | readings_used | ZL3b, IT2a | ZL3b, IT2a | yes |
| F894 | other_reading_note | GC2a would add a third reading of the same paragraphs | GC2a would add a third reading of the same paragraphs | yes |
| F894 | units_needed_factor | matched +3.2 from SE 2.8 to 1.63 3.0x | matched +3.2 from SE 2.8 to 1.63 3.0x | yes |
| F894 | factor_min | 3.0 | 3.0 | yes |
| F894 | factor_max | 3.0 | 3.0 | yes |
| F894 | estimate_basis | 3.2 0 | 3.2 0 | yes |
| F894 | refs | 895 801 800 13 800 30 | 895 801 800 13 800 30 | yes |

1911 numbers in items.csv cells.

## rule_output of the three verdicts

| Finding | rule_output |
|---|---|
| F709 | refuted by the literal rule (no same-page one-edit pair); logged undecided |
| F793 | rerun allowed at line and paragraph restarts by the written rule; logged undecided |
| F860 | neither by the literal rule, logged undecided (interval holds 0 and the plant) |

Mismatches: 0
