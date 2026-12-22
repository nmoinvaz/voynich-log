# T634 plan: he writes each word the same way every time

Written before any T634 text was made or scored.

## Hypothesis (the scribe's process)

The scribe keeps a codebook beside his tables. When a Latin word comes up for the first time he spells it from his
tables, card by card, and enters the cipher words he wrote. When the same word comes round again he copies the entry
instead of drawing cards (chance m). Words are then spelled the same each time, partner leaves of a sheet that share
Latin words share cipher words, and the cost falls on word types and one-off words, which the test measures.
Poured Latin (-12.25, F702) is the m = 1 limit with no cost: every word identical, no spelling variety at all.

## Can the evidence go both ways?

Yes. Favored needs a partner excess at the Voynich level in the running-Bible arm while types, singletons and the edge
trait stay in band. Refuted if even m = 1 stays above -5.12. Two readings of failure are separable by the reported
arm (d) at m = 1, which puts the same words on both leaves and so shows the most the codebook can give.
Limit, stated now: if poured Latin for arm (a) is itself above -7.72, the favored bar is out of reach for arm (a)
whatever m is; the verdict follows the rule below and carries that flag.

## Fixed design (the rule of the issue, unchanged)

- Pair, stack, arms: T595's pair (A k 6, B k 4), imported unchanged through `t609_topical.pair`. Sheet by sheet in
  T554's shuffled stack, quires in binding order, sheets shuffled inside each quire (`V.plan("sheet", L, seed)`,
  from `plan.json` as in T609). Tables revised per quire as T609 does. A and B are separate runs, pooled when scored.
- Arms: T609 (a) running Bible (Genesis on, 56,000 letters) and (d) the same chapter on both leaves of a sheet.
- Seeds 1060-1064. Reuse chance m in {0, .5, .9, 1}.
- Plaintext word: a cleaned Latin word (`clean_line`). "Seen before" means seen earlier in writing order in that
  scribe's own section run (A and B have separate codebooks; the book starts empty).
- Units: T609 cuts the text into 1-2 letter pieces across word boundaries, so a piece can belong to two words and a
  word's cut varies from one occurrence to the next. A codebook entry needs a fixed cut, so here each Latin word type
  is cut once into pieces (T461's cutter, seed 461, as T577 cuts word by word) and every occurrence of the type
  uses that cut. This is the only change to the plaintext side; the 56,000 letters and the chapters are the same.
- Entry = the cipher words (one per piece) as the base table spelling first wrote them for that word.
- Reuse step (`scripts/t634_codebook.py`): at the first piece of a word, if the word is in the book, one draw `< m`
  from `Random("codebook {seed}")` (none when m is 0 or 1) decides copy or spell afresh. A copied word writes its
  entry piece by piece. A word spelled afresh keeps the entry it already has. The entry is made at the first
  spelling.
- Stale entries: tables are revised per quire. A stored piece is copied only if the tables now on the desk still
  give that spelling for that piece (same code test the base scribe applies: a prefix-suffix pair of the desk's
  tables, not a one-letter code, not another pair's spelling). If not, the scribe spells the piece afresh and
  enters the new spelling in place of the old. Counts of copied and refreshed pieces are reported.
- Junction: the stored form is the base table spelling, below the pen's last-glyph change (T466 modifier, m .25).
  A copied word is written as stored. Its first glyph is not steered by the previous word's last glyph, so the
  junction does not act on a copied word's start (its start keeps the junction of its first writing). The pen's
  last-glyph change is made afresh on every written word, copied or not, as T603 does. The next word's table choice
  reads the glyph actually written. At a line start, where the scribe redraws a word, a copied word stays as stored.
  The cost to coupling is what the edge trait measures. The card habit (five-word glance) is skipped for a copied
  word and runs for the others.
- RNG: the codebook draw has its own generator. At m = 0 the base scribe is called exactly as before and no draw is
  made.

## Controls, run first

1. Wrapper: `pair()`'s own check, the reference A seed 610 and B seed 910 texts byte for byte, with the codebook
   hook installed (it is inactive on T609's own feeds).
2. m = 0, arms (a) and (d), pooled A + B partner excess, median of the five seeds inside T609's five-seed range:
   (a) -1.12 to +0.51, (d) -4.09 to -2.42.
3. Reader recovers at least 98.5% on every text, with no shared spelling and no changed table edge.
4. T554's partner-excess code on the Voynich gives -12.12.
5. Poured Latin for arm (a) is made and reported as the reference; poured Latin for arm (d) is T617's builder
   (reference -12.25, section B).

Failure of 1-4: control-failed. It is reported, and no m is compared with the Voynich.

## Decision rule (as issued)

- **Counting seed** for an m: pooled partner excess <= -7.72 in arm (a).
- **Types and singletons within 10%**: the median over five seeds of types per 10k and of the singleton share is within
  10% (relative) of the section's Voynich value, in A and in B.
- **Edge in band**: the T448 `edge` trait is not missed on at least 4 of 5 seeds, in A and in B (T595's reading).
- **favored**: some m has >= 3 of 5 counting seeds in arm (a) and types, singletons and edge as above.
- **refuted**: no m has an arm (a) median partner excess below -5.12.
- **undecided**: otherwise.

## Reported per m (deciding nothing beyond the rule)

Partner excess and nesting slope per seed and arm; types per 10k, singletons, edge excess, and the 12 T448 traits
(values and the traits missed) per section; reader accuracy; pieces and words copied, pieces refreshed. Voynich
interval -16.59 to -7.72 and Voynich value -12.12.

## Abstaining

A failed control gives no verdict. Anything chosen after seeing numbers is labeled exploratory.

## Run notes

`PYTHONHASHSEED=0 python3 -P -s -B` as every script's own assertion requires (the `-I` flag would drop the hash seed
and the scripts refuse to start). The script points `t459_hands.page_info` at `dl/ivtff/ZL3b-n.txt` because that
file's default path is a Mac path; it is the same file as the archive's. At most 4 processes under `nice -n 10`.

## Amendments (after the m = 0 controls of the first builds, before any text with m > 0 was scored)

Two earlier builds were discarded and moved aside. Their m > 0 texts were never scored.

1. First build cut each Latin word type once and reused that cut at every occurrence. At m 0 its types per 10k in
   section B were about 1,900 (T609's (a): 2,530; Voynich 2,307), so the baseline itself was off. Changed: each
   occurrence takes the cut the text gives it, a word at a time (T461's cutter, seed 461, run word by word as T577
   does), and only a copied word takes its entry's stored cut. The "cut once per type" line in the fixed design above no
   longer applies.
2. Second build drew each leaf's cuts from its own generator. In (d) the two leaves of a sheet then read the same
   words cut differently, and the m 0 control missed T609's range (-1.80 against -4.09 to -2.42). Changed: the cuts
   are made in advance, one per word position of the text, so both leaves of a sheet get the same pieces at m 0, as
   in T609. The codebook then acts on top of those pieces.

The build run for the verdict is `scripts/t634_codebook.py` as it stands. The decision rule is unchanged.
