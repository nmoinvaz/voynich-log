# Review of the graphs in results/ (T548)

Descriptive. Nothing was scored or rerun. There are 59 SVG files: 58 data graphs and one diagram (`structure.svg`). Each was rendered in headless Chrome and read beside its `findings.csv` row.

Of the 58 data graphs, 40 support their finding as logged, 17 partly, and 1 does not. 44 of the 59 files have a defect, 69 defects in all.

## Read these first

1. **`STRUCTURE.md` and F616 say T544 is the first to fit split share and singletons. It is not.** T524 (`t524.svg`, registered, fresh seeds) has split share 26.7/38.6% (bands 24.9-41.5, 30.9-51.5) and singletons 72.7/72.3%, inside both bands on 5 of 5 seeds in both sections. It also keeps edge coupling, which T544 loses, and has fewer types in B (3,118 vs 3,585). T544 is closer on split share and misses fewer of the 12 traits (4/4 against T524's 6/5).
2. **The A results of T533, T543 and T545 use a different deck from B.** A runs on the unconcentrated deck (s 0, f .06), B on s 2. T535 uses s 2 and f .08 for both, and its A arm has types in band, no edge misses and one R miss in five (`t539.svg`). So "too many word types" and the edge and R misses in A (F614, F615) may come from the deck. T545's conclusion that the habit is not what keeps A from fitting was tested only on the s 0 deck. `STRUCTURE.md` says the scribe draws from a concentrated deck, which holds for B only in T533 and T543.

## Graphs

### Cipher scribe

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 1 | `results/t461/t461.svg` | T461 | Edge coupling against singletons as the cipher follows a last-glyph chart | yes | q labels overlap the markers |
| 2 | `results/t466/t466.svg` | T466 | Same plane for charts drawn up in advance, with a final-glyph change | yes | none |
| 3 | `results/t468/t468.svg` | T468 | Traits missed and near-repeats for spell books and other plaintexts | yes | each text shows only its better variant in A |
| 4 | `results/t484/t484.svg` | T484 | Edge, singletons, h2 against how strictly the chart is followed | yes | the .004-bit h2 miss that refutes it cannot be seen at this scale |
| 5 | `results/t485/t485.svg` | T485 | Stroke-count variants: letters read, singletons, h2 | yes | the stronger check (cutting runs in the Voynich itself) is not drawn |
| 6 | `results/t489/t489.svg` | T489 | Singletons and split share against the run-together rate | yes | one seed (461), so split share reads 12.5/22% where F558 gives medians 10.5/21.1% |
| 7 | `results/t490/t490.svg` | T490 | Deck concentration against h2, singletons and frequent-word share | yes | fixed-order and random-order-1 marks coincide, so the fitted deck looks like random order 1; one seed (44.7% vs F567 median 46.3%) |
| 8 | `results/t497/t497.svg` | T497 | Split share and singletons on the concentrated deck | partly | title states a result although the reading control failed (footnote only) |
| 9 | `results/t504/t504.svg` | T504 | Singletons, split share, h2 against the run-together rate, B | yes | "chosen on A" label touches the left edge; legend entry "cipher, or h2 of characters" is unclear |
| 10 | `results/t509/t509.svg` | T509 | Five fresh seeds against Voynich B on singletons, split, misses, h2 | yes | does not say which 3 traits miss |
| 11 | `results/t511/t511.svg` | T511 | One deck fitted on A applied to A and B | yes | none |
| 12 | `results/t512/t512.svg` | T512 | Drift and near-repeats as tables are revised per quire | partly | the registered verdict rests on readability, which is not plotted; coupling cost not shown |
| 13 | `results/t515/t515.svg` | T515 | Split share of A over deck exponent by run-together rate | yes | B (38.1%, claimed in F588) not shown; best cell on the grid edge; types and singletons not mapped |
| 14 | `results/t518/t518.svg` | T518 | Share of tokens that fit the slot grammar, by model | no | F590 is about word types (22-32 points high); only tokens are drawn |
| 15 | `results/t521/t521.svg` | T521 | Near-repeats and reader accuracy against the nearest-spelling habit | partly | the coupling cost, half of the finding, is not shown; legend dots sit next to the previous label |
| 16 | `results/t522/t522.svg` | T522 | Drift per seed with strict revised tables | yes | the coupling and split-share cost is not shown |
| 17 | `results/t524/t524.svg` | T524 | Every measure for one scribe on A and B against the Voynich band | yes | none |
| 18 | `results/t525/t525.svg` | T525 | Near-repeats and coupling under three readings of the habit | yes | legend is badly detached; dots cannot be matched to labels by position |
| 19 | `results/t526/t526.svg` | T526 | Slot-regular word types against the run-together rate | yes | legend dots sit next to the previous label |
| 20 | `results/t530/t530.svg` | T530 | Coupling and drift per seed for three revision rules | yes | none |
| 21 | `results/t531/t531.svg` | T531 | Seeds missing each of 12 traits, three models | yes | split share, singletons, h2 are not rows |
| 22 | `results/t532/t532.svg` | T532 | Near-repeats and coupling with several spellings per letter | yes | split-share cost not shown |
| 23 | `results/t533/t533.svg` | T533 | Seeds missing each trait, four models | yes | same three rows missing; A runs on the unconcentrated deck and the graph does not say so |
| 24 | `results/t535/t535.svg` | T535 | Seeds missing each trait, ending in the best model | yes | same three rows missing |
| 25 | `results/t536/t536.svg` | T536 | Reader accuracy by plaintext and letter model | yes | none |
| 26 | `results/t539/t539.svg` | T539 | Seeds missing each trait with and without run-together words | yes | the lost singletons and split share, which decide the verdict, are not rows |
| 27 | `results/t541/t541.svg` | T541 | Split share and singletons when only well-formed joins are allowed | yes | none |
| 28 | `results/t543/t543.svg` | T543 | Traits missed per seed on three plaintexts | partly | shows counts only; "the same three gaps recur" (F614) cannot be read from it |
| 29 | `results/t544/t544.svg` | T544 | Split share and singletons by pen-lift setting | partly | the cost (types, coupling, word length, 4 misses) is not shown |
| 30 | `results/t545/t545.svg` | T545 | A near-repeats against the habit strength | partly | "the habit is not what keeps A from fitting" needs the missed traits, not drawn |

### Sheet walk and charts

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 31 | `results/t455/grid.svg` | T455 | Misses and near-repeats over finger settings | yes | none |
| 32 | `results/t467/grid.svg` | T467 | Misses over chart-following j and stay s, on A | yes | the "rule is on B" line is drawn on an A grid; does not say the chart is fitted |
| 33 | `results/t486/grid.svg` | T486 | Misses per setting by unfitted chart | yes | rows are stacked, so 4.8 reads as a value; chosen mark is scan seed 455 (5 misses) while F564 quotes the median (4); the exploratory low-j result (2 misses) is absent |
| 34 | `results/t500/t500.svg` | T500 | B coupling and misses against j | yes | none |
| 35 | `results/t501/t501.svg` | T501 | Near-repeats against the finger stay probability | partly | word-pair information falling to +.010, the reason for the verdict, is not drawn |
| 36 | `results/t505/t505.svg` | T505 | Word-pair information and near-repeats with a second chart | yes | the coupling overshoot is not drawn |
| 37 | `results/t510/t510.svg` | T510 | Word-pair information and coupling with an ending-to-core chart | yes | none |

### Drift

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 38 | `results/t259_separation.svg` | T259 | Block difference against separation, A and B | yes | no interval on the "118 words" plateau (CI 53-313, bar 120); A curves drawn though its controls failed; legend dots sit next to the previous label |
| 39 | `results/t286_drift.svg` | T286 | Block difference to 6,144 words for copying scribes | partly | omits that 9-10 of 13 other measures break; legend dots sit next to the previous label |
| 40 | `results/t303_sheet_map.svg` | T303 | Partner-leaf excess against nesting slope | partly | no vertical interval for the Voynich, yet the title rules out sequential sheets |
| 41 | `results/t487/drift_r.svg` | T487 | Drift when the sheet is restocked per quire | yes | none |
| 42 | `results/t498/drift_r.svg` | T498 | Drift against the share of rows changed per quire | partly | the word-stock swelling that blocks the model is not drawn |
| 43 | `results/t503/drift_miss_r.svg` | T503 | Drift and misses for common-part revisions | partly | B diamond sits against the A line only; the singleton failure (.54/.39 vs .69/.68) is not shown |
| 44 | `results/t506/quire_types.svg` | T506 | Distinct words per quire by model | partly | Voynich A itself moves 469-555, about as much as the 103-word fall called a fault |
| 45 | `results/t507/coined_u.svg` | T507 | Singletons, types, misses when revisions coin forms | yes | B points have no B reference (67.9%, 2,307) |
| 46 | `results/t514/slips_v.svg` | T514 | Singletons and types against the slip rate | yes | singleton panel has no B line (67.9%) |

### Rings, paragraphs, labels

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 47 | `results/t439/t439b2.svg` | T439 | Fill of B paragraphs' last lines | yes | none |

### Hands

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 48 | `results/t459/positive_control.svg` | T459 | p-values of a planted spelling change between pseudo-hands | yes | none |
| 49 | `results/t465/positive_control.svg` | T465 | Detections against planted change, within quire | partly | no title, off house style; the failed negative control (3/20) is not shown |

### Gates, screens, scripts, other

| # | Graph | Task | Shows | Supports finding | Defect |
|---:|---|---|---|---|---|
| 50 | `results/t441/t441a.svg` | T441 | End lock against distinct units for designed scripts | yes | none |
| 51 | `results/t453/t453.svg` | T453 | Extra glyph shift at rare line openers | partly | title says "no disk turn"; the verdict is undecided and partial swaps are untested |
| 52 | `results/t456/gates.svg` | T456 | Edge coupling against singletons, the two gates | yes | several Voynich and Latin points unlabeled; legend dots sit next to the previous label |
| 53 | `results/t460/h2_h1.svg` | T460 | h2 against H1 by text and alphabet | partly | A and B not labeled; only the ZL-all band, so the A/B differences in F543 cannot be read; legend dots sit next to the previous label |
| 54 | `results/t471/t471_lags.svg` | T471 | Same-word rate by lag, Voynich and planted text | partly | does not show the 15% rule or the 1/20 recovery that failed; legend dots sit next to the previous label |
| 55 | `results/t480/mark_share.svg` | T480 | Vowel-mark tests by text | yes | bottom row sits on the axis |
| 56 | `results/t488/t488_bands.svg` | T488 | Lag-band ratios, Voynich and planted texts | partly | the failure is wrong schemes surviving; only true plants are drawn; legend dots sit next to the previous label |
| 57 | `results/t491/t491.svg` | T491 | Matching score against shuffles | yes | none |
| 58 | `results/t523/t523.svg` | T523 | Matching score against meaningless generators | yes | none |
| 59 | `results/structure.svg` | none | Diagram of the word structure, not a data graph | partly | shows the older key-column model on the desk, not the current table, chart and card scribe |

### Common defects

1. **Legend helper.** `data_graphs.legend` estimates text width too wide, so in 9 graphs a dot sits closer to the label before it than to its own. Measure less generously, or anchor each label at its start next to its dot.
2. **Scorecard graphs leave out the open gaps.** `t531`, `t533`, `t535`, `t539` and `t543` count the 12 traits only. Split share, singletons, h2 and slot-regular types are not among them, so the best model looks closer than it is. `t524.svg` draws all of them against the Voynich and is the layout to reuse.
3. **One seed against a median.** `t486`, `t489`, `t490` and `t497` mark a single seed where the finding quotes a median.
4. **A cost left off.** Many trend graphs draw what improved and not what it cost (`t501`, `t503`, `t521`, `t522`, `t532`, `t544`).

## Patterns across graphs

1. **The same misses without a mechanism.** Without run-together words or coined forms, sheet walks and ciphers stay near 39-62% singletons (Voynich 68%). Ciphers without quire revisions have no drift. Without an echo habit, cipher near-repeats are negative. Each trait needed its own added habit; none fell out of another.
2. **Repairs raise h2, and the drift and echo repairs lower split share.** B medians:

   | Setting | h2, characters (Voynich 1.996) | Split share (41.2%) |
   |---|---:|---:|
   | T509, deck, chart, run-together words | 2.057 | 35.3% |
   | T530, adds edge-keeping revisions | 2.124 | 29.9% |
   | T535, adds the card habit, f .08 | 2.246 | 26.3% |
   | T544, pen lifts between half-words | 2.343 | 42.5% |

   The settings differ in more than one step, so read this as a trend. Only an extreme deck reached h2 2.00 (T490), and it lost singletons.
3. **One-off words are bought with new types.** Coining (T507), slips (T514), joins (T489, T539) and pen lifts (T544) all raise singletons and types together. The Voynich has 68% singletons with only 2,307 types per 10k in B. A new one-off word has to replace stock, so the base vocabulary must be smaller before joining.
4. **Other trade-offs.** Strict revisions give drift and lose coupling (`t522`); keeping edges fixes that (`t530`). Sheet-walk near-repeats and word-pair information come from the same kept row (`t501`). Several spellings give near-repeats and lose coupling (`t532`). A concentrated deck lowers h2 and singletons together (`t490`). Following the chart more strictly moves coupling and nothing else (`t484`).
5. **Traits that move together.** Edge excess and R miss on the same models and nearly the same seeds. Near-repeats rise steadily with the habit (`t521`, `t525`, `t545`). Types and word-length spread rise with joins. Word-pair information is too high in ciphers without habit or revisions and too low in the sheet walk.
6. **Traits that no longer separate cipher variants.** One-edit neighbors, end lock and word-length spread miss almost nowhere in T530-T539. A count of 12 overstates how many independent tests the best model passes.
7. **A is the weak section.** A is held out and misses more in `t531`, `t533`, `t535`, `t539`, `t543` and `t545`. Its near-repeats miss on every seed in T533. Its bands are fixed at 25%, not taken from the manuscript's spread.
8. **Edge coupling has several Voynich values.** B reads +.250 (gates), +.225 (T448), +.241 (T456 at full length). The graphs all label it "edge MI excess". `t524` shows two of them side by side.
9. **Tension, not yet a contradiction.** `t303` says sheets were written as units and their order within a quire is not the writing order. The current model revises per quire and has no sheet unit, so it cannot make partner leaves alike. None of these graphs puts a cipher text on `t303`'s map.
10. **A weak discriminator.** In `t286` the Voynich with shuffled page order follows nearly the same curve as the real order at long range. Matching that curve says little about page order.

## Best four graphs for a new reader

1. `results/t456/gates.svg`. What makes the text odd, in two axes, with plain Latin, Naibbe and a copying generator far from it.
2. `results/t530/t530.svg`. One change to the scribe's habit, two effects, per seed, against the Voynich. It shows how the work proceeds.
3. `results/t535/t535.svg`. Where the best model stands, trait by trait, and how it got there. Read it knowing split share, singletons and h2 are not rows.
4. `results/t524/t524.svg`. Every measure with the Voynich value and pass band, hits and misses together. It is dense but honest.

## Next tasks, ranked

None decodes anything. Each generates text and measures it.

### 1. Score the best model on traits that never chose it

- **At the desk:** opening a new line, the scribe glances at the line above, avoids its first glyph, and mid-line sometimes repeats the word above.
- **Hypothesis:** T535's scribe, who only remembers his last five words, misses the vertical echo and the margin rule. Two glance habits add them without breaking the fit.
- **Rule:** First score the saved T535 texts on the echo (O/E 1.10), same opening glyph as above (.48 A, .77 B) and same word twice in a row (.94, .89). Then fit the two habits on B and hold out A on fresh seeds. Favored if the echo excess falls in [.028, .088], same opening is within .10 and same word within .15 of the Voynich, median 12-trait misses stay at 2 or less in B and 3 in A, and the reader reads 99%.
- **Positive control:** the scripts reproduce the logged Voynich values, find a planted habit, and read 1.0 on shuffled lines.
- **Refuted if:** the habits cannot reach the bands, or they push the 12-trait misses past the limits.
- **From:** every scorecard graph; `STRUCTURE.md` items 4 and 6 are in none of them.

### 2. Fit the vocabulary budget

- **At the desk:** he favors a handful of cards, so few spellings are in daily use, and now and then he runs two words together.
- **Hypothesis:** with a small enough base stock, joins give one-off words without passing 2,307 types per 10k.
- **Rule:** grid deck s {2, 2.5, 3, 3.5} by joins f {.06, .1, .15, .2} on T535, fitted on B, verdict on fresh seeds. Favored if types are within 25%, singletons within 10%, split share within 25%, misses 2 or fewer and the reader at 99%. Report h2.
- **Positive control:** s 2, f .08 reproduces T535 B seed 610; the fit recovers the cell of a text made at a hidden setting.
- **Refuted if:** no cell holds types, singletons and split share at once.
- **From:** `t490`, `t515` (best cell on the grid edge; types never mapped), `t539`, `t544`; pattern 3. T546 and T547 change where the pen lifts, not the stock.

### 3. Give A the same deck and a weaker echo

- **At the desk:** one deck for both hands; A's hand looks back less often.
- **Hypothesis:** A's remaining misses in T533-T545 come from the s 0 deck and the shared habit strength.
- **Rule:** T535's settings, fit only h for A on A's near-repeats, verdict on fresh seeds with the Latin and Italian Bibles. Favored if A's median misses are 1 or fewer and near-repeats are in band on 3 of 5 seeds in both. Refuted at 3 or more misses, or 0 of 5 in band on either.
- **Positive control:** h .4 reproduces T535 A seed 610; a planted h is recovered within .1.
- **Refuted if:** as in the rule, which would leave A needing another habit.
- **From:** `t545`, `t539`, `t535`; "Read these first" 2.

### 4. Set the bands from the manuscript's own spread

- **At the desk:** the same scribe on another week would not repeat his own figures exactly.
- **Hypothesis:** some shared misses, A's near-repeats first, lie inside the Voynich's quire-to-quire spread.
- **Rule:** delete-one-quire jackknife 95% interval per trait and section, fixed before reading any model value against it. A miss counts if the model median is outside. Report beside the old counts; change no logged verdict.
- **Positive control:** two halves of one Latin book agree on at least 11 of 12; a doubled near-repeat rate falls outside.
- **Refuted if:** the intervals exclude T535's values on near-repeats, types and h2, so the gaps are real.
- **From:** `t506` (Voynich A's own swing), `t545`, `t488`, pattern 7.

### 5. Revise the tables without raising h2

- **At the desk:** changing a spelling for a new quire, he writes the glyph his hand usually writes after the one before it.
- **Hypothesis:** drift needs new spellings, not unusual glyph pairs.
- **Rule:** T535 with each interior edit drawn in proportion to how often that glyph pair already stands in his tables. Favored if B h2 is at most 2.146 in characters, drift matches on 5 of 5 seeds in both sections, split share does not fall and misses are 2 or fewer at 99% reading.
- **Positive control:** uniform weights reproduce T535 B seed 610; r 0 gives no drift.
- **Refuted if:** h2 stays above 2.146 or drift is lost.
- **From:** pattern 2; `t504`, `t530`, T535's h2.

### 6. Revise by sheet, not by quire

- **At the desk:** he takes a bifolio from the stack, fills all four pages, and revises his tables before the next; the stack is not in binding order.
- **Hypothesis:** a sheet unit reproduces the partner-leaf likeness and keeps drift, coupling and reading.
- **Rule:** favored if partner excess falls inside the Voynich interval (-16.6 to -7.7) on 3 of 5 seeds, the nesting slope stays below the nesting-order runs, drift matches and median misses do not rise.
- **Positive control:** T303's three writing orders land where `t303` puts them.
- **Refuted if:** the partner excess stays outside the interval, or drift is lost.
- **From:** `t303`, `t522`, `t530`; pattern 9.
