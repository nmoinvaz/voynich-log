T386 tests four habits of a physician-astrologer. Section codes come from the page headers (`$I=` illustration type: H herbal, P pharma, S stars/recipes, B bath, Z zodiac, A astro, C cosmo, T text; `$L=` Currier language; `$H=` hand; `$Q=` quire).

| # | Habit at the desk | Trace it would leave |
|---|---|---|
| 1 | Herbal entries in Galen's formula: "hot in the 2nd degree, dry in the 1st" | A small closed set of words at a fixed early place on herbal pages, combining in about 4×4 ways from page to page, and rare elsewhere |
| 4 | Baths and doses timed by planet days or hours | A 7-member closed word set cycling through the bath, star and astro text |
| 7 | A different key for each book, so one break doesn't expose all | A glyph map (permutation or many-to-one) that aligns A's and B's word lists far better than chance, close to two halves of one Latin text |
| 9 | Copying from his own draft, line for line | Copyist errors: eye-skips between repeated words, and lines that repeat the start of the line above. Glancing up while composing leaves single-word echoes only |

**Earlier results that bear on this**
- T373: herbal pages don't open with their plant's name (refuted). T081: first-line effect with Macer as control. T118: Macer's hexameters reproduce both Voynich line traits.
- T007, T308: rotating-table and cylinder periodicity tests. T199: zodiac labels don't recur across signs like day numbers.
- T052: B is not A with a few spelling rules. A and B already share 34.6% of their token mass. The best three rules lift it to 37.1%, against 47.3% for two parts of one Latin text. Also T044, T050, T082, T181 (A/B differ like two dialects?).
- T358, T371: the vertical echo (word above repeated, O/E 1.51 exact in B) doesn't bend spellings, so a direction test can't separate glancing up from copying. T285, T286: copying what is in view.
- Controls on disk: `dl/bible`, `dl/dioscorides`, `dl/pliny`, `dl/apicius`. Grep `scripts/` for Macer.

**Method:** AGENTS.md in `~/Source/voynich-research`. Before each test, post its decision rule, positive control and negative control here. Report a control failure before scoring the Voynich. Run both transcriptions (ZL3b-n, IT2a-n). Label anything decided after seeing data exploratory.

**Checkout and files:** worktree `/Users/nathan/Source/voynich-log-t386`, branch `exp/t386-astrologer`. Write only `scripts/t386_*.py` and `results/t386/`.

**Budget:** 2 processes at `nice -n 10` on this Mac; about 3–4 hours.

**Push:** commit and push the branch at least every 10 minutes of work. Post progress here at least every 30 minutes. The closing comment gives one table row per test (question, rule, controls, result, verdict) and the commit hash. Leave the issue open.

**Depends on:** T373, T052, T358.
