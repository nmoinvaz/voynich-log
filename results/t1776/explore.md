# T1776 exploratory check: merge the variant glyphs, then compare with words

**Exploratory.** Run by the coordinator on 2026-12-24 after the user asked to merge the junction
variants before any reading. ZL3b, Latin and Italian values were seen before T1776's rule was written.

Command, from the ledger root: `python3 -B scripts/t1776_explore.py "$PWD"`

* Units as T1768's loader; 11,000 tokens per text, lines of 9 words for the Bibles.
* Merges, fixed before any value: drop the first glyph, the last glyph, or both (T225's core, a1 b1),
  only from words of 3 or more glyphs. "Core twins" also collapses a run of one doubled glyph
  (`ee`, `ii`, `ll` and so on) and reads `sh` as `ch`, before cutting.
* Link: mutual information between neighboring tokens in a line, minus its mean over 5 shuffles.

| text | merge | types | one-off types | link to neighbor, bits |
|---|---|---:|---:|---:|
| Voynich ZL A | none | 3169 | 69% | 0.10 |
| Voynich ZL A | first glyph merged | 1972 | 66% | 0.16 |
| Voynich ZL A | last glyph merged | 2386 | 67% | 0.12 |
| Voynich ZL A | both merged | 1410 | 62% | 0.16 |
| Voynich ZL A | both + core twins merged | 1175 | 59% | 0.16 |
| Voynich ZL B | none | 2529 | 68% | 0.17 |
| Voynich ZL B | first glyph merged | 1652 | 64% | 0.21 |
| Voynich ZL B | last glyph merged | 2047 | 65% | 0.19 |
| Voynich ZL B | both merged | 1275 | 63% | 0.22 |
| Voynich ZL B | both + core twins merged | 1036 | 62% | 0.26 |
| Latin | none | 2851 | 61% | 0.35 |
| Latin | first glyph merged | 2717 | 61% | 0.36 |
| Latin | last glyph merged | 2561 | 60% | 0.37 |
| Latin | both merged | 2358 | 60% | 0.34 |
| Latin | both + core twins merged | 2331 | 60% | 0.33 |
| Italian | none | 1936 | 54% | 0.73 |
| Italian | first glyph merged | 1809 | 54% | 0.73 |
| Italian | last glyph merged | 1656 | 53% | 0.70 |
| Italian | both merged | 1480 | 52% | 0.61 |
| Italian | both + core twins merged | 1441 | 53% | 0.58 |

## Reading

* The same merge removes 59 to 63% of Voynich types and 18 to 26% of Latin and Italian types.
* The link rises in the Voynich (A .10 to .16, B .17 to .26) and falls in Latin and Italian. In a
  language the edge letters carry grammar, so removing them loses word-to-word structure. In the
  Voynich, removing them uncovers some, as removing free spelling choices would.
* After merging, the one-off share is near Latin's, but the link is still below both languages'.

## Where the merge gain sits (exploratory, after T1780)

Run by the coordinator on 2026-12-24 on texts already seen (ZL3b, Latin, Italian) and T1776's merge, so the running T1782 stays blind. Scripts `scripts/t1776_explore_diag.py`, `_dist.py` and `_page.py`, each run as `python3 -B <script> "$PWD"`.

**Same-word neighbors do not carry it.** With pairs of one word written twice taken out, the link still rises in the Voynich (A .076 to .126, B .163 to .245) and falls in Latin and Italian. Same-word neighbors sit above chance in the Voynich (1.0% against .6%) and below it in the languages (.1% against about 1%).

**Distance.** Gain from the merge in the link at distance 1, then 2, 3 and 4 words: A +.061, then +.035, +.041, +.068; B +.097, then +.041, +.031, +.038. Latin and Italian gain nothing at any distance.

**Page topic.** Link beyond page topic: the real value minus the value with neighbors shuffled within each folio (Bibles cut into pages of the Voynich section's mean size).

| text | words per page | merge | link (whole-text shuffle) | link beyond page topic | topic share |
|---|---:|---|---:|---:|---:|
| Voynich ZL A | 97 | none | 0.099 | 0.069 | 30% |
| Voynich ZL A | 97 | full | 0.161 | 0.091 | 44% |
| Latin (pages as A) | 97 | none | 0.362 | 0.342 | 5% |
| Latin (pages as A) | 97 | full | 0.339 | 0.319 | 6% |
| Italian (pages as A) | 97 | none | 0.735 | 0.703 | 4% |
| Italian (pages as A) | 97 | full | 0.582 | 0.548 | 6% |
| Voynich ZL B | 212 | none | 0.172 | 0.138 | 20% |
| Voynich ZL B | 212 | full | 0.254 | 0.209 | 18% |
| Latin (pages as B) | 212 | none | 0.358 | 0.345 | 4% |
| Latin (pages as B) | 212 | full | 0.336 | 0.323 | 4% |
| Italian (pages as B) | 212 | none | 0.725 | 0.722 | 0% |
| Italian (pages as B) | 212 | full | 0.575 | 0.560 | 3% |

About half of A's gain is page topic; most of B's is word order. With topic removed the Voynich's link still rises under the merge (A +32%, B +51%) while Latin's and Italian's falls. Page topic is a far larger share of the Voynich's neighbor link (18 to 44%) than of the languages' (6% or less).

## How many spellings per word? (exploratory, after T1785)

Each Latin or Italian token is given one of n spellings of its word, chosen at random (a variant number appended to the word). Same 11,000 tokens, link and shuffles as above. `python3 -B scripts/t1776_explore_variants.py "$PWD"`.

| text | types | one-off types | link |
|---|---:|---:|---:|
| Voynich ZL A | 3169 | 69% | 0.098 |
| Voynich ZL B | 2529 | 68% | 0.170 |
| Latin, 1 spelling per word | 2851 | 61% | 0.359 |
| Latin, 2 spellings per word | 3705 | 65% | 0.130 |
| Latin, 3 spellings per word | 4242 | 66% | 0.063 |
| Latin, 4 spellings per word | 4655 | 68% | 0.036 |
| Latin, 6 spellings per word | 5272 | 71% | 0.012 |
| Latin, 10 spellings per word | 6083 | 75% | 0.005 |
| Italian, 1 spelling per word | 1936 | 54% | 0.731 |
| Italian, 2 spellings per word | 2627 | 60% | 0.326 |
| Italian, 3 spellings per word | 3062 | 61% | 0.191 |
| Italian, 4 spellings per word | 3437 | 63% | 0.114 |
| Italian, 6 spellings per word | 3987 | 64% | 0.055 |
| Italian, 10 spellings per word | 4773 | 67% | 0.021 |

[exited with code 0]

Two to four free spellings per word bring either language to the Voynich's link (.10 to .17) with a similar one-off share and somewhat more types. A plaintext with a smaller vocabulary than Latin's would match the type counts too. Random choice is the simplest case; the Voynich's choices also follow the previous word and the page.

## Merge gain on the German Bible, raw and with planted edge spellings (power forecast for T1788)

G is the link after the full merge (`cut(w, 9, 9)`) over the link before, on five disjoint 11,000-token runs, lines of 9 words. Planted spellings change the first or last letter of each word at random, n spellings per word, fixed per word. `python3 -B scripts/t1776_explore_plant_german.py "$PWD"`.

| sample | raw G | planted n=2 G | planted n=3 G |
|---|---:|---:|---:|
| 0 | 0.648 | 1.276 | 2.095 |
| 1 | 0.668 | 1.307 | 2.122 |
| 2 | 0.689 | 1.280 | 2.444 |
| 3 | 0.617 | 0.994 | 1.662 |
| 4 | 0.633 | 1.088 | 1.834 |

The raw gain varies by .07 over runs. Two planted edge spellings per word bring G to about 1.0 to 1.3 and three to 1.7 to 2.4, the range of the Voynich's IT2a values (B 1.64, A 1.93).

## Planted abbreviation does not move the merge gain (exploratory, after T1788)

Latin Bible, five 11,000-token runs, lines of 9 words. Each word takes a prefix mark (per, pro, con) and an ending suspension (-orum, -arum, -us, -um, -am, -em, -que, -ur, final m) with probability p. `python3 -B scripts/t1776_explore_abbrev.py "$PWD"`.

| run | raw G | abbreviated p .5 | p .8 | abbreviated words p .5 | types raw | types p .5 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0.937 | 0.941 | 0.940 | 14% | 2851 | 3128 |
| 1 | 0.881 | 0.813 | 0.780 | 13% | 3377 | 3653 |
| 2 | 0.906 | 0.858 | 0.868 | 13% | 3040 | 3291 |
| 3 | 0.905 | 0.927 | 0.942 | 14% | 3096 | 3424 |
| 4 | 0.930 | 0.911 | 0.911 | 14% | 2730 | 3008 |

Abbreviation adds about 9% more types but leaves G where it was, because a suspension changes the word's length and core, which the merge keeps. The merge collapses only words that differ in their first or last glyph alone or in a doubled glyph. So the Voynich's merge gain says its variants are one-glyph swaps at word edges, not abbreviation-style shortenings, and an abbreviated diplomatic corpus (CREMMA-LAT, 52% of words marked) cannot test abbreviation with this statistic. Not filed as a task.

## Planted spellings against the merge bands (power forecast for T1789)

German Bible, five 11,000-token runs, planting as `scripts/t1776_explore_plant_german.py`, seed 1789. `python3 -B scripts/t1776_explore_plant_band.py "$PWD" German`. IT2a (T1776 score.json): A G 1.926 with 63.2% of types removed, B 1.641 with 60.0%.

German 699678 tokens
| run | n | G | types removed |
|---|---:|---:|---:|
| 0 | 2 | 1.185 | 45.8% |
| 1 | 2 | 1.191 | 45.6% |
| 2 | 2 | 1.214 | 47.0% |
| 3 | 2 | 1.012 | 44.8% |
| 4 | 2 | 1.102 | 45.4% |
| 0 | 3 | 2.067 | 54.2% |
| 1 | 3 | 2.207 | 54.8% |
| 2 | 3 | 2.207 | 54.6% |
| 3 | 3 | 1.599 | 53.1% |
| 4 | 3 | 1.762 | 53.3% |

Three spellings: median G 2.067 with 54.2% removed, inside A's band (G within 25%, removed within 10 points) and outside B's on G. Two spellings miss both on removal.
