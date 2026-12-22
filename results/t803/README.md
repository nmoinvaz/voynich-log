# T803 · Which refuted findings since F705 lack a power gate at the size they rule out?

[Plan](plan.md) · [Per-item CSV](audit.csv) · [Counts](counts.csv) · script `scripts/t803_audit.py`

Records audit. Nothing was rerun and findings.csv is unchanged. 26 findings from F705 on carry
the verdict `refuted`. Fourteen are backed by a gate sized to the claim. Six are not (F711 F741 F759 F772 F791 F825). Six do not call for a plant gate.

| Class | Count | Findings |
|---|---:|---|
| backed | 14 | F713 F719 F732 F749 F750 F757 F763 F771 F851 F852 F857 F872 F881 F889 |
| backed only at a larger size or narrower scope than claimed | 2 | F772 F825 |
| gate failed | 3 | F711 F741 F791 |
| no gate | 1 | F759 |
| gate after the score | 0 | none |
| not a power question: direct reading of a generated text | 5 | F764 F776 F777 F792 F794 |
| not a statistic: premise read from code | 1 | F890 |

## What needs a caveat or a second look

1. **F791 (T634), gate failed.** Poured Latin, the best text arm (a) can make, reaches -3.39. The
   refutation bar is -5.12 (`results/t634/plan.md:73`; `results/t634/t634.md:25`). The plan stated
   this limit before any text (`results/t634/plan.md:18`), and the result file says arm (a) cannot
   show the effect (`results/t634/t634.md:174`). The refutation holds by construction.
2. **F741 (T458), gate failed.** The result file labels the signature half untestable and the
   classifier half undecided (`results/t458/t458.md:12`; C4 `:46`, C6 `:48`, floors .75). The plan
   refutes only when both halves ran with controls passed (`results/t458/plan.md:120`).
3. **F711 (T610), gate failed.** The oracle arm, which fits on rightly split words, reaches its
   ceiling on 3 of 6 seeds (`results/t610/notes.md:4`). The plan set no bar for it
   (`results/t610/plan.md:38`). The arms' .11 to .15 reads the search as much as the arms.
4. **F759 (T618), no gate.** The controls are byte identity, true splits, and a reproduced .126
   (`results/t618/plan.md:58-66`). None shows the lattice search can move to right splits.
5. **F772 (T538), narrower scope.** The task's bars are met (Naibbe .907, 10 of 16 controls solved,
   `results/t538/t423.md:12`, `:60`). Latin is unsolved at .46 (`results/t538/t423.md:18`), so
   "no language" is wider than the gate.
6. **F825 (T737), larger size.** The fixed plant sets the total to 23 against a cut of 22, so
   20/20 was certain. A binomial plant detects 64% (ZL3b) and 62% (IT2a)
   (`results/t743/t743.md:27`). The finding already carries this caveat.

F847 covered seven-pair units only, so only F825 of these 26 was in its scope (`results/t743/t743.md:83`).

## Gate before the score

The archive's git history is not here: `~/w406` holds one base commit and `~/v/vr` has no `.git`.
Order is read from quoted hashes and run stamps.

| Order evidence | Findings |
|---|---|
| Hash quoted for plan and gate before the score | F771 F852 F857 F872 F881 F851 (4e102a7a) |
| Hash quoted for the first gate; amendment before scoring | F889 (44d2c835) |
| Run stamps show gate before score | F825 (11:48:49, 11:50:22), F851 (04:52:33, 04:53:44), F711 (23:56:42, 00:20:41) |
| Plan states controls run first or fixed before scoring; no hash | F713 F719 F732 F757 F763 F764 F777 F776 F792 F794 F759 F741 F791 |
| Order not shown (backfilled and logged late) | F749 F750 |
| Order not shown (no plan.md in folder; stated in the finding) | F772 |

No item shows a gate fixed after the score. Two gates were changed before scoring after a first
gate failed or proved infeasible: F889 (added a within-line test) and F763 (60% plant replaced
the issue's 20% plant). F713 raised T612's failed 10% plant to 20%. Rule amendments
without a gate change are listed in `audit.csv` (column `rule_amended`).

## Exploratory leads (not in the rule)

* F857's +.05 plant is fixed above its start, and detection needs +.029. A random effect of .05
  would be seen about 88% of the time by a normal approximation on the stored null SD (.0176). The
  same fixed-plant form is used by F732, F757 and F763. T743's binomial regate covered only
  seven-pair units, so these are not measured.
* F749's second and third tests measure distance to the two controls and cannot fail
  (`results/t803/audit.csv`, F749).
* F764 and F777 never scored MI z on a text where the tie is available before their verdicts. T666
  did so afterward (6.2 A, 9.7 B, one seed; `results/t666/notes.md:8`).

## Per-item table

Plant, detection and the first cited line. Every cited claim with all its file:line references is
in `audit.csv`, column `refs`.

| Finding | Task | Class | Plant | Detection | First reference |
|---|---|---|---|---|---|
| F711 | T610 | gate failed | oracle: key fitted on words split right (true sure splits); no planted | oracle reaches the ceiling on 3 of 6 seeds (.585, .604, .583), 1 partial (.279), | results/t610/plan.md:38 |
| F713 | T630 | backed | alternation on 20% of pages | A 20/20, B 18/20 | results/t630/plan.md:14 |
| F719 | T607 | backed | none planted; Naibbe reads .903 to .974 in the loop | Naibbe loop .974 | results/t607/plan.md:72 |
| F732 | T653 | backed | -5.001 points of opening agreement, every trial | 20/20 | results/t653/plan.md:27 |
| F741 | T458 | gate failed | none; controls are accuracy floors and a Bible check | C4 .740, C6 .732; Bibles score 3 of 4 signatures | results/t458/plan.md:74 |
| F749 | T671 | backed | gazetteer with period 5 (lag ratio 4.72) | gazetteer T1 passes, Macer fails; one run each | scripts/coords.py:10 |
| F750 | T672 | backed | 15% mirrored positions | found in the three folds scored (word, line words, line glyphs); one run each | scripts/fold_result.md:5 |
| F757 | T661 | backed | +26 runs (7.4 to 7.6 null SDs) | 20/20 in all three readings; pairs-only 0/20 | results/t661/plan.md:47 |
| F759 | T618 | no gate | none | none | results/t618/plan.md:9 |
| F763 | T679 | backed | 60% of edges; top-ten share about .61 | 20/20 in ZL3b, IT2a, GC2a; unplanted 0/20 | results/t679/plan.md:45 |
| F764 | T666 | direct reading | w 2 on made-up tables: seven pairs 154 to 294 (A), 253 to 427 (B) | MI z on those texts was not scored before the verdict | results/t666/plan.md:91 |
| F771 | T688 | backed | -.2 SD standardized slope | ZL3b-A 20/20, ZL3b-B 20/20; V06 18/20 | results/t688/plan.md:19 |
| F772 | T538 | larger size / narrower scope | Naibbe cipher (3 seeds); 16 plaintext controls | Naibbe .907; controls solved 10 of 16 (Latin .46, English .28, Croatian .19, Ara | results/t538/t423.md:12 |
| F776 | T695 | direct reading | none; Timm's trimming generator at D -.391 (B band -.294 to -.196) | pair B seeds -.103 to -.044, four of five above -.1 | results/t695/plan.md:3 |
| F777 | T683 | direct reading | v 2 lowers same openings 188 to 97 (A); w 2 raises seven pairs 163 to  | best cell median MI z 3.5 (A), 4.0 (B); MI z not scored on made-up tables | results/t683/plan.md:3 |
| F791 | T634 | gate failed | poured Latin, the m = 1 limit with no cost | poured Latin -3.39 on arm (a) | results/t634/plan.md:18 |
| F792 | T640 | direct reading | none; Timm's built-in echo reads +.0885 against a band edge .088 | Timm 0 / 0, T289 1 / 0 | results/t640/plan.md:3 |
| F794 | T478 | direct reading | none for the deciding rule; L planted at z 5 required (failed) | best arm p .5 meets +1; pair 2, p .25 2, p 1 2 | results/t478/plan.md:3 |
| F825 | T737 | larger size / narrower scope | fixed total 23 against E 17.08 (ratio 1.37) | 20/20 in ZL3b and IT2a, 0/20 false; binomial plant (T743): 64% ZL3b, 62% IT2a | results/t737/plan.md:39 |
| F851 | T759 | backed | 1.37 x E (E 220.3 ZL3b, 208.1 IT2a), binomial goal | 20/20 in both readings; false 1 and 0 of 20 | results/t759/plan.md:19 |
| F852 | T760 | backed | 1.3 E | ZL B 20/20 (all intervals above 1); ZL A untestable (ceiling 1.29 E); IT2a 20/20 | results/t760/plan.md:42 |
| F857 | T765 | backed | +.05 length correlation | ZL3b A 20/20, B 19/20; false 1/20 each | results/t765/plan.md:42 |
| F872 | T781 | backed | 5% of words; 9% of glyph pairs | points: vocab 19/20, glyph 17/20; dot: vocab 20/20, glyph 20/20; unplanted 0-1/2 | results/t781/plan.md:47 |
| F881 | T788 | backed | word preference SD .5 logit | 200/200 | results/t788/plan.md:33 |
| F889 | T791 | backed | +8 points (class 2 against the others together) | A and B together 171/200 (B alone 184); none 3-5; tied plants 2-7 | results/t791/plan.md:14 |
| F890 | T797 | premise | none | n/a | results/t797/README.md:3 |
