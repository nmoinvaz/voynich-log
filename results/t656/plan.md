# T656 plan: do pages by one hand in one section share words across quires?

Written and committed before any cosine was computed on the new page set. Issue #265.

## Hypothesis

T457 found that pages by one hand in one section share more vocabulary across quires than unrelated
pages (TF-IDF cosine .123 against .092). Two desks could produce that.

- **Topic.** The scribe copies from an exemplar whose words follow its subject. Plant pages need plant
  words, whoever writes them. Section then ties to vocabulary beyond the hand.
- **Hand stock.** The scribe writes from his own habits: favorite words and spellings he reaches for on
  any page. Hand then ties to vocabulary beyond the section.

What would falsify each, and what would favor one over the other: topic predicts S > H (same hand, the
section adds) and S > X (same section, the hand adds nothing it needs). Hand stock predicts H > U (same
hand helps even across sections) with S not above H. Both outcomes are possible with these units. The
limits below say how much of the manuscript can actually move under each null.

## Data and units

- ZL3b-n (primary) and IT2a-n (beside), the archive's copies in `voynich_20261028/data`.
- Words: every locus of the page (paragraphs, labels, circles, radii), cleaned as
  `t130_133.zl_lines` cleans paragraph lines: first reading of `[a:b]`, ligature braces kept, comments
  dropped, `,` as a word break, only words of plain EVA letters. Lines are not joined.
- Pages: at least 50 such words and a hand in the released map.
- Hand: Davis's hand from the topic paper's released map (`nmf_6_map.csv`, read in place), as T457 used
  it. ZL's f101r and f101v are the map's f101r1 and f101v2. The map and ZL's `$H` differ on f85r2 (map
  4, ZL 2); the map is used.
- Section `$I`, quire `$Q` and Currier language `$L` from the IVTFF page headers. Pages without `$L`
  (27) form their own language stratum `-`.
- Page-length tercile: rank of word count among the 218 pages, cut in three equal parts.
- Pairs: every pair of pages in different quires.

## Page pairs per comparison

The pair kinds are the same in both transcriptions (218 pages, 22,193 cross-quire pairs each).

| Kind | Meaning | Pairs | Pages |
|---|---|---:|---:|
| S | same hand, same section | 3,839 | 179 |
| H | same hand, other section | 2,611 | 216 |
| X | other hand, same section | 2,936 | 141 |
| U | other hand, other section | 12,807 | 218 |

All four reach 200, so S-H, S-X and H-U are all testable. Full counts by hand and section:
`counts.json`.

How concentrated the pairs are:

- S: 3,590 of 3,839 pairs are hand 1; 3,682 are herbal.
- X: 2,904 of 2,936 are herbal; 1,626 are hand 1 against hand 2.
- H: 1,410 are hand 1 herbal against hand 1 pharma; 380 are hand 2 herbal against hand 2 bio.

Pages that can move under each null (ZL; IT2a differs by a few pages):

- Sections shuffled within hand x language x tercile: 103 pages in 6 strata (hand 1 herbal and
  pharma; hand 2 bio, herbal, stars, text, cosmo; hand 4 astro, cosmo, zodiac).
- Hands shuffled within section x language x tercile: 64 pages in 6 strata. Only one hand 1 page can
  move (its one cosmo page, which has no `$L`). Its other pages are language A, and no other hand
  writes A pages in their sections. The movable pages are herbal B (hands 2, 3, 5), stars (2, 3), and
  a few text and cosmo pages.

So S-X and H-U are decided by about 64 pages, mostly hands 2, 3 and 5. The fixed rule is kept as filed.
This limit is stated here, before scoring, and will be carried into the verdict.

## Measure

T457's measure, unchanged: `TfidfVectorizer(max_df=.95, min_df=2)` over each page's words joined by
spaces, cosine as the product of the L2-normalized rows (`t457_diagnose.shared`). Its default token
pattern drops one-letter words. The vectorizer is fitted once per text on its 218 pages.

## Rule (fixed before running, from the issue)

Mean cosine for S, H, X and U over cross-quire pairs. Nulls with 10,000 draws, labels permuted inside
strata of Currier language and page-length tercile:

- section labels within hand (strata hand x language x tercile) for S-H;
- hand labels within section (strata section x language x tercile) for S-X and H-U.

Each null keeps the fixed label, so it only moves pairs between the two kinds of its gap. p is
one-sided: (1 + draws with gap >= observed) / (1 + 10,000).

- **Topic** if S > H and S > X, both at p < .01 in ZL.
- **Hand stock** if H > U at p < .01 and S is not above H (p > .05).
- **Mixed** otherwise.
- A kind with fewer than 200 pairs makes every gap using it untestable. The verdict then uses only the
  testable gaps; with none, the verdict is untestable.

ZL decides. IT2a is reported beside it and does not change the verdict.

## Controls (run first, on ZL)

1. **T457 reproduced.** T457's own `shared` function, taken verbatim from `t457_diagnose.py`, and this
   task's `cosines` both run on T457's pages (Takahashi text, released labels). Pass: both give .1228
   for same hand and section across quires and .0921 for nothing shared (as stored in
   `results/t457/diagnose.json`, 4 decimals), and agree with each other to 1e-12.
2. **Planted section vocabulary.** For each section, 20 word types drawn without replacement from the
   ZL types that occur 5 to 50 times on the 218 pages and have at least two letters, disjoint across
   sections. On every page in at least one S pair (179 pages), round(5% of its words) positions, chosen
   at random, are replaced by uniform draws from its section's list. Cosines refitted, section null run.
   Seeds 0 to 19 (plant `100 + k`, null `1100 + k`). Pass: S > H at p < .01 in at least 18 of 20.
3. **Label permutations of the real pages.** For seed k in 0 to 19: sections shuffled once within hand
   x language x tercile (`200 + k`), then the section null (`1200 + k`) gives p for S-H. Hands shuffled
   once within section x language x tercile (`300 + k`), then the hand null (`1300 + k`) gives p for S-X
   and H-U. Pass: each of the three gaps has p < .05 in at most 2 of 20.
4. **Planted hand vocabulary (added here, does not gate the verdict).** As control 2, but one list per
   hand and planted on all 218 pages (plant `400 + k`, hand null `1400 + k`). Reports how often H > U
   and S > X reach p < .01. It shows whether the hand null, with only 64 movable pages, can see a hand
   stock at all.

If control 1, 2 or 3 fails, that is reported and the manuscript is not scored.

Manuscript nulls: section null seed 656, hand null seed 657, for both transcriptions.

## Abstaining

- Control 1, 2 or 3 fails: verdict control-failed, no manuscript score.
- No gap testable: verdict untestable.
- If control 4 shows the hand null cannot see a planted hand stock, a hand-stock verdict cannot be
  reached by this design, and "mixed" will be reported with that limit.

## Limits known before scoring

- Hand, section, language and quire overlap heavily (above). The tests read only the pages that can
  move within their strata.
- Pairs share pages, so pair counts overstate the evidence. The nulls permute page labels, which
  accounts for this.
- Sections are the IVTFF illustration classes, not the paper's sections that T457 used. T457's .123
  and .092 are not directly comparable to S and U: T457's "nothing shared" also excluded same-quire
  pairs but put other-hand-same-section and same-hand-other-section pairs in it.

## Scripts and running

Python 3.10, scikit-learn < 1.2, NumPy < 2, SciPy 1.10.1, one thread, `nice -n 10`, one process at a
time.

- `scripts/t656_vocab.py`: library.
- `scripts/t656_counts.py`: `counts.json` (this plan's tables).
- `scripts/t656_controls.py PART`: controls in parts of a few seeds, each part about a minute.
- `scripts/t656_score.py`: the manuscript, ZL and IT2a.
- `scripts/t656_report.py`: `t656.md` tables and the graph.
