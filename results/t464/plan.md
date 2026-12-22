# T464(a) plan: Timm self-citation on label slots

Written before any generator output was scored. Part (b), image identifications, is out of scope.

## Premise check (real data only, `premise.md`)

ZL3b usable loci: labels `L*` 860 of 892, ring loci `Ri`/`Ro` 137 of 142, running text `P*` 30,218 words.
Hapax type share (hapax types / types) of whole label strings is .891; of label words .850; of ring strings .977.
Running text is .716 over the whole book, but a random sample of 860 running words gives .783 and a block of
860 consecutive words .764. So the quoted gap (80-89% against 42-73%) is mostly sample size: the 42-73% figures
are whole-section or whole-book shares. At matched size the label excess over running text is about +11 points
(.891 vs .783), not +20 to +40. Timm's saved text gives .539 over its 10,832 words and .726 on 860 random words.

Consequence: "reaches 80%" is a low bar at label size, and the rule must be read with a size-matched running-text
control next to it.

## Hypothesis

Labels are names, so their hapax share cannot come from a copy-and-modify process. The alternative is the strongest
non-name mechanism the archive has: Timm and Schinner's self-citation, where each new word is a modified copy of a
word written a few words earlier on the same page. A scribe working that way fills each label slot by looking at the
labels already on the page and altering one.

## Measures (fixed now)

* Primary M1: hapax type share of whole label strings over all usable `L*` loci (words of a label joined by `.`;
  commas join). Real value .891. Secondary: token share (hapax types / tokens), word-level share, ring loci
  (`Ri`/`Ro`), per-section shares. Running text is every `P*` word.
* Slot: one locus, with its own word count and glyph lengths. Running-text slot: one line with its word lengths.
* Generator slots: one word per slot word, glyph length forced to the real length (default), each word a modified
  copy of an earlier word on the page, as below.

## Generator

Timm and Schinner's Java source is not in the archive; `vx.timm()` is only saved output. T464 reimplements the rules
from the property header of `voynich_phase6/data/timm_generated_text.txt` (`t464_lib.py`):

| Header key | Reimplemented as |
|---|---|
| `text.initial_line`, `lines_per_page=29`, line 15-55 characters | same; page starts with the last 30 words of the page before |
| `method.sourceChooser=page` | source word drawn from the words already written on the page (recency weight, scale lam words) |
| `method.morph=slim`, `replace` 50, `add_remove` 20, `combine_split` 30 | replace one glyph, add or remove one glyph, join two words or cut one |
| `method.morph.reuse_last` 10 | with 10% repeat the previous substitution |
| `method.morph.use_word_final_substitutions` | final glyph replaced only by a glyph seen in final position |
| `method.suggestions=top`, 40%, i/ol/dy minimums 20/25/25 | with 40% take a top-40 ZL word, steered to the under-represented type |
| `text.max_repeat_count=3` | the same word never occurs 4 times in a row |
| `method.canFollow=curveline`, error 0 | last glyph of the previous word must be followed by a first glyph seen after it in ZL (floor 1%); within a line or a multi-word label only |

Undocumented, so free and calibrated on running text only: recency scale `lam`, the glyph substitution, insertion
and top-word tables (read off the ZL running-text vocabulary), `max_glyphs` 12, line-end rule, ZL-derived
canFollow pairs. Labels are never used to calibrate.

## Controls, run first, output kept whether or not they pass

* C1 positive: the reimplementation, unconstrained, makes 1200 lines of running text. Four numbers must be within
  3 points of `vx.timm()`: type share of the whole text (.539), token share (.111), mean type share of 300-word
  pages (.683), mean type share of 860 random words (.726). Also reported, not gated: share of tokens in the ZL
  vocabulary (header says 70%), adjacent repeats.
* If C1 fails at documented values, `lam` (one undocumented knob, grid 5/10/20/40/uniform) is chosen on C1 alone and
  frozen. If C1 still fails, the verdict is control-failed and no label slot is filled.
* C2 specificity: the generator filling real running-text slots (all lines, real word lengths) must give an
  860-random-word type share within 3 points of the real .783. Reported with the whole-book share vs .716.
  If this fails, the label result cannot be read as "label slots" versus "running slots", and the verdict is
  control-failed.
* C3 shuffle floor: real labels reassigned among pages and real running samples at N=860, to show the type-share
  spread of a random 860-word draw (sd), used to read differences.

## Label runs

* Default: documented values as above, `lam` from C1, length forced, page-sourced. 100 seeds; M1 = mean.
* Grid of documented keys, one at a time from the default (30 seeds each): `p_suggest` 0/.2/.4/.6/.8;
  morph mix replace-only, add/remove-only, combine/split-only, equal thirds; `reuse_last` 0/.3; `max_repeat`
  1/none; `canFollow` off; `sourceChooser` uniform over the page, or over all text so far; length free.
* Product search: 300 random settings from the product of those keys, 4 seeds each; the 5 best are rerun at 30
  seeds. "Reaches 80%" means a mean over seeds of M1 of at least .80.
* Running-text slots: the same default (and the best label setting) filling all real lines; 860 random words
  drawn 200 times give the matched running-text share.

## Decision rule (from the issue, plus the size control)

* Names favored: no documented setting in the one-at-a-time grid or the product search reaches M1 .80.
* Names refuted: the default reaches M1 .80.
* Undecided: .80 is reached only at a non-default setting.
* Reading note, fixed now: if the default Timm running-text slots also give at least .80 at N=860 (so the 80% bar
  is reached by running text itself), the 80% rule cannot separate labels from running text. Such a result is
  reported as not specific, and the size-matched contrast replaces it: label minus matched running text,
  real +.108 against Timm's. This contrast is secondary and does not change the verdict set above, but is reported.

## Abstention

Control-failed if C1 or C2 fails after the single allowed calibration. Untestable if M1 of the real labels falls
below .80 under the final cleaning (it is .891, so no).

## Mechanism framing

A scribe lettering a label beside a drawing glances at the labels already on the sheet and writes a variant of
one; or he reaches for a common word from his habit list. The test asks whether that habit alone leaves as many
one-off labels as the real ones.

## Amendments (dated 2026-12-22, before any label slot was filled)

A1. C1 failed at the documented values, as the plan allowed one calibration. The calibration was widened to three
random-search rounds (720 settings, `t464_calib.py`, running text only) over the undocumented knobs and also over
two documented ones (`p_suggest` .3-.5, `p_reuse_last` 0-.5; the best setting has `p_suggest` .3 and `p_reuse_last` 0). Added undocumented
knobs: share of non-ZL-vocabulary words accepted (`p_novel`), unchanged copies (`p_copy`), long-range sources
(`p_global`), suggestion list size, glyph cap. The best setting missed the gate (max deviation .038). C1 on 20 fresh
seeds: whole-text type share +.040, token share -.030, page .024 and 860-word .001 off. By the plan C1 FAILED and
label slots are not scored. The runs below were done anyway, in `exploratory/`, and are not scored results.
A2. The 300-word-page target is .677 here (whole 300-word blocks only), against .683 in the premise table (a short last
page included).
