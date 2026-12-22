# T669 plan: do pages share words by subject inside a hand? Topic side only

Written and committed before any manuscript score. Issue #278. Reruns T656 (#265) with a shuffle
control that allows for chance.

## Hypothesis

If a scribe takes his words from the subject in front of him, two pages on the same subject share more
words than two pages he wrote on different subjects, and more than two pages on the same subject by
different scribes. The measure is the same as T656: S > H and S > X across quires.

T656 stopped because its shuffle control failed on H-U only (3 of 20 at p < .05, bar 2). With a
calibrated null that happens about 21% of the time over three gaps. Its hand side also has almost no
power: a planted 5% hand vocabulary reached H-U p < .01 once in 20 runs.

## Rule (fixed before running, from the issue)

Everything as in T656's plan (`results/t656/plan.md`), except what follows.

- **H-U is untestable.** The hand-stock gap is declared untestable, and the hand-stock outcome is
  dropped.
- **Control 3** uses 200 new labelings, seeds 1000 to 1199, for S-H and S-X. Each gap passes if at most
  8% of its labelings reach p < .05, that is at most 16 of 200 (5% plus two binomial SDs at 200).
- **Control 2** is rerun unchanged and needs 20 of 20 at p < .01.
- **Score once:**
  - **topic** if S > H and S > X, both at p < .01 in ZL;
  - **no topic effect** if both p > .05;
  - **mixed** otherwise.
- IT2a is scored the same way beside ZL and does not change the verdict.

Kept from T656:
- pages and labels;
- TF-IDF cosine;
- the two nulls with 10,000 draws:
  - sections shuffled within hand x language x tercile for S-H;
  - hands shuffled within section x language x tercile for S-X;
- one-sided p = (1 + draws with gap >= observed) / 10,001;
- manuscript null seeds 656 (section) and 657 (hand).

The hand null also yields H-U. It is shown, labeled untestable, and not interpreted.

## Page pairs

Unchanged from T656, rebuilt by `t656_counts.py` into `counts.json` here:

| Kind | Meaning | Pairs | Pages |
|---|---|---:|---:|
| S | same hand, same section | 3,839 | 179 |
| H | same hand, other section | 2,611 | 216 |
| X | other hand, same section | 2,936 | 141 |
| U | other hand, other section | 12,807 | 218 |

The same in ZL and IT2a. S-H and S-X are testable (each kind has at least 200 pairs).

## Controls (ZL), run before the manuscript

1. **T457 reproduced.** `t656_controls.py c1` unchanged. Pass as in T656: .1228 and .0921, verbatim and
   ours agreeing to 1e-12.
2. **Planted section vocabulary.** `t656_controls.py c2 0 19` unchanged, written here. Pass: S > H at
   p < .01 in 20 of 20. The outputs should match T656's byte for byte.
3. **Label permutations, 200 new labelings.** For labeling k in 1000 to 1199:
   - sections shuffled once within hand x language x tercile, then the section null gives p for S-H;
   - hands shuffled once within section x language x tercile, then the hand null gives p for S-X.

   Each step draws from its own stream, `numpy.random.default_rng([k, n])`:

   | n | Step |
   |---:|---|
   | 1 | the section labeling |
   | 2 | the hand labeling |
   | 3 | the section null |
   | 4 | the hand null |

   No stream repeats one used in T656, whose seeds were plain integers. Each null has 10,000 draws.
   Pass: each gap has p < .05 in at most 16 of 200.

Control 4 (planted hand vocabulary) is not rerun. It did not decide T656's verdict either. Its T656 result
stands, because the runs are deterministic: S-X reached p < .01 in 9 of 20, and H-U in 1 of 20. So S-X
is the less powerful of the two topic gaps.

## Abstaining

- Control 1, 2 or 3 fails: the verdict is control-failed and the manuscript is not scored.
- The manuscript is scored once, after all controls pass. No variant is run after seeing it.

## Limits carried from T656

- Hands are nearly nested in Currier languages. The hand null can move only 64 pages, mostly hands 2, 3
  and 5 in herbal B and stars. So S-X is decided by those pages, and hand 1 herbal pairs never move.
- The section null moves 103 pages: hand 1 herbal and pharma; hand 2 bio, herbal and stars; hand 4
  astro, cosmo and zodiac.
- Sections are the IVTFF illustration classes, not the paper's sections that T457 used.

## Scripts

Python 3.10, scikit-learn < 1.2, NumPy < 2, SciPy 1.10.1, one thread each, at most 2 processes at
`nice -n 10`. `t656_vocab.py` is imported, not copied.

| Script | Purpose |
|---|---|
| `t656_counts.py`, `t656_controls.py c1` and `c2` | unchanged, writing into `results/t669` |
| `scripts/t669_controls.py FIRST LAST` | control 3, in parts of about a minute |
| `scripts/t669_score.py` | the manuscript, ZL and IT2a, once |
| `scripts/t669_graph.py` | the graph and tables |
