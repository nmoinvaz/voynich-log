# T452 report: mixed Latin and vernacular

**Verdict: refuted** (by the rule fixed in `results/t452/plan.md`). Controls passed. No downloads; the Italian and German Bibles were already in `dl/bible`.

## Tested
Latin Bible (first 60,010 words) aligned by verse id with the Italian and German Bibles. A share f of Latin content words (outside a fixed 190-word Latin function list) is replaced by a content word of the same verse. f grid 0, .25, .5, .75, 1. Nine texts: Latin, and 4 f values for each of 2 vernaculars. Each was poured into the Voynich A and B layouts with T448's 12-trait `measures`. Primary seed 452; seeds 453 and 454 as robustness.

## Rule (fixed before scoring)
- Target: the 6 largest Voynich B-A trait differences, ranked by |diff| / scorecard band. Pair (X in A, Y in B) reproduces a trait if the sign matches and |diff| is at least the trait's floor.
- 48 ordered pairs: same vernacular with two f (f = 0 included), or same f with the two vernaculars.
- Favored: some pair scores >= 4 of 6 and more than Bible vs Pliny (better of the two orders). Refuted: no pair scores more. Else undecided.

## Controls (all pass, `results/t452/controls.md`)
- f = 0 stream is identical to plain Latin and to T448's Bible stream (60,010 tokens).
- f = 1: all 23,245 Latin function tokens unchanged. Content tokens replaced: 99.6% (Italian; 14 verses lack a vernacular content word), 100% (German). Every replacement is a content word of its own verse.
- Realized shares at .25/.5/.75 are .248/.496/.745 (Italian), .248/.498/.748 (German).

## Voynich A-B target traits (B - A)
| Rank | Trait | A | B |
|---:|---|---:|---:|
| 1 | Edge MI excess | +.119 | +.225 |
| 2 | R (edge / within-word) | .08 | .14 |
| 3 | Halves MI / entropy | +.189 | +.259 |
| 4 | Word-pair MI excess | +.060 | +.082 |
| 5 | Last-sign share R_last | .491 | .615 |
| 6 | Types per 10k tokens | 2,966 | 2,307 |

Glyph-bigram JSD between Voynich A and B: .094 bits.

## Results (seed 452; seeds 453 and 454 agree)
| Quantity | Score of 6 |
|---|---:|
| Bible (A) vs Pliny (B) | 0 |
| Pliny (A) vs Bible (B) | 4 (halves, word-pair MI, R_last, types) |
| Best mix pair of 48 | 4 |
| Mix pairs scoring 4 | 3 (seed 453: 4, seed 454: 3) |
| Timm, one text in both layouts | 0 |
| Best same-text pair (layout floor) | 2 |
| Best mix pair whose JSD is within 25% of the Voynich's (9 pairs; exploratory) | 3 |

Pairs scoring 4: Italian .75 -> Italian 1, German .5 -> German 1, German .75 -> German 1 (seed 453 adds German .25 -> German 1). All put the f = 1 text in B. They reproduce halves, word-pair MI, R_last and types, with JSD .025-.054 (Voynich .094). Latin-in-A, vernacular-in-B pairs are not better.

Edge MI and R, the two largest Voynich differences, point the wrong way for every text. B < A in all 9 mixes, Latin, Pliny and the layouts alone. So mixing can score at most 4 of 6 here. The best mix ties the baseline at that ceiling and does not beat it.

## Caveats
- The verdict depends on the baseline order. The plan fixed the better order (Pliny in A, Bible in B = 4), since mixes also get the best of both orders. With only Bible in A and Pliny in B (0), the best mix would be "favored". The fair comparison also has 48 pairs against 2 baseline orders, which favors the mixes, and they still only tie.
- The score is carried by the f = 1 B text. Its types per 10k tokens in the B layout are 1,926 (German) and 2,129 (Italian), against 3,068 for Latin. Probably the proportional-position pick reuses vernacular words; I did not test this.
- A 4-of-6 score comes from traits that also move with source text alone (Pliny vs Bible), so it does not point to mixing. Same-text pairs score 2 and Timm 0, so the layout floor is low.
- Deviation from T448: B takes the stream from word 30,000 (scorecard convention). T448 used word 0 for the 60k Bible.
- Function lists, the proportional-position rule and the f grid were chosen once, before scoring. No tuning.
- The JSD band (25%) and the baseline-order sensitivity are exploratory.

## Files
- `~/w68/scripts/t452_mix.py` (texts, controls, jobs), `~/w68/scripts/t452_score.py` (rule)
- `~/w68/results/t452/`: `plan.md`, `controls.md`, `t452.md` (all tables), `t452_scores.json`, `cache_*.json`, `run_*.log`, `score.log`

## Open leads
- Edge MI and R: what makes B larger? No source text or mix reaches it. T448's abbreviation also moved them only partly.
- A mix built from glyph-level change (spelling variants) rather than whole-word swaps.
- Check the types collapse at f = 1 with a pick that preserves type counts.
