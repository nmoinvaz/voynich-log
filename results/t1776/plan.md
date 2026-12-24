# T1776 plan (issue #1382)

Does merging the variant glyphs strengthen the link between neighboring words in the Voynich, as it
does in no language? A new test, not a recount. Measure only. No IT2a, gate or language value below
is computed yet. ZL3b, Latin and Italian values were seen in `explore.md`.

## Inputs

- Voynich: `~/Source/voynich-log/dl/ivtff/`, read through `t1768_lib.voynich()`
  (`t328_gap_junction.lines`: paragraph lines, `vx.glyphs` units, Currier A and B apart). A word
  with a character outside a-z is dropped and its two neighbors become adjacent.
  - IT2a-n.txt, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 (deciding)
  - ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc (not deciding)
- Bible texts: `~/Source/voynich-log/dl/bible/*.xml`, commit
  44e5fca1bfb369a5da2ee23ebc6f421c88489c5c.
- Words come from `t1768_lib.sentences()`, which uses T1768's `split()`. `bible_u` is used only
  inside `names()`, to select the files, never to split words.

## Statistic, frozen

`runs`, `cut`, `link` and `take` in `scripts/t1776_lib.py` are copied unchanged from
`scripts/t1776_explore.py` at 33bc5962.

- The first 11,000 tokens of a text. A Voynich line is a manuscript paragraph line. A language is one
  flat word stream cut into lines of 9 words.
- Link: mutual information in bits between neighboring words of a line, minus its mean over 5
  shuffles of the second words.
- Merge: the twin step, then drop the first and last unit of every word of 3 or more units. Length is
  counted after the twin step.
- Voynich twin step: `sh` reads as `ch`, and a run of one of `e i l s t m n c p r f` collapses.
- Language twin step: a run of any one letter collapses. `sh` to `ch` is skipped. A Bible word is a
  tuple of single letters, so no unit `sh` exists, and `s h` stays two letters.
- G = link after the merge / link before. G is undefined when the link before is at or below 0.

## Choices the issue leaves open

1. Shuffle seed. Each `link` call gets a fresh `random.Random(1776)`, so before and after use the
   same 5 permutations. `explore.py` shared one stream across all rows, so ZL3b values here will
   differ slightly from `explore.md`.
2. Planted alternates. The 3 alternates are the symbols `1`, `2`, `3`, the same for every word.
   None is a letter, so a plant never makes a new doubled letter. The one used is
   `ord(previous word's last letter) % 3`. The previous word is the one before in the flat stream,
   across line breaks. The first word of the text is never planted.
3. Gate seeds: 1776 to 1780. The plant's coins use `random.Random(seed + 10000)` and the shuffles
   use `random.Random(seed)`. Raw Latin differs between seeds only in its shuffles.
4. Language count. The issue says "the 78 counted in T1768 less Latin and Italian" and "the 76
   languages". The 78 already leave Latin out (with Coptic-NT), so the named set holds **77**
   languages. The plan uses the named set; the coordinator confirmed 77 before any value.
5. 95th percentile: linear interpolation between order statistics
   (`statistics.quantiles(..., n=20, method="inclusive")`). Median: `statistics.median`.
6. A language with an undefined G is listed and left out of the median and percentile.

## Gate and power forecast, run first

Latin, 5 seeds. Planted: every word of 3 or more letters has its first letter replaced with chance
.5. Each arm is scored as a language.

| Arm | Bar | Needed |
|---|---|---|
| Planted Latin | G at least 1.3 | 5 of 5 seeds |
| Raw Latin | G at most 1.0 | 5 of 5 seeds |

Either arm short: **control-failed**. No IT2a value is computed and no language is ranked.

## Decision

Over IT2a's G in Currier A and B and the languages' G:

| Verdict | Rule |
|---|---|
| supported | A and B each above 1.3 and above the languages' 95th percentile |
| refuted | A or B at or below the languages' median |
| undecided | anything else |

Abstain: **undecided** if an IT2a G is undefined, if fewer than 70 of the 77 languages have a G, if
the two runs differ, or if an input hash differs from those above. **control-failed** if the gate
fails.

## Not deciding

- ZL3b's values.
- Each text's merged type count and one-off share.
- The languages with the highest G.
- Italian's G, and IT2a's G under shuffle seeds 1776 to 1780.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. `scripts/t1776_run.sh gate`, then
`scripts/t1776_run.sh score`. Each runs its step twice, with `PYTHONHASHSEED` 0 and 1, and compares
the outputs byte for byte. No sum runs in set order.
