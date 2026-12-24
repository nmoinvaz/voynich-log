# T1781 plan (issue #1387)

Do languages gain word link when merged down by as many types as the Voynich? Measure only. This
version is committed before any type count under the matched merge and before any link value.

**Amendment** (coordinator message, after the type counts and before any link value; first version
4df707ee):

- The merge is confirmed: it drops the first and last symbol, then classes the rest.
- Only Latin-script languages decide: at least 90% of the letters `split()` leaves are `a` to `z`.
- The gate needs 40 of them in range, not 70 of all 77. The median and 95th percentile are theirs.
- All 77 languages are reported beside, not deciding.

The rule's text below is amended to match. "Letters" are those of the first 11,000 tokens. No
language changes side if the whole text is used (`count.md`).

## Inputs and code

- T1776 at 5b7bff98 and T1780 at 3bc0dc47. `t1776_lib`, `t1779_lib` and `t1780_lib` are imported
  unchanged: units, loaders, 11,000 tokens, lines of 9 words for languages, `link` and its shuffle
  seed 1776, `plant`, the 3 Voynich glyph classes and T1779's `score`.
- IT2a-n.txt, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 (deciding)
- ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc (not deciding)
- Bible texts, `dl/bible`. Its 108 files are byte-identical to `dl/bible-corpus/bibles` at
  44e5fca1bfb369a5da2ee23ebc6f421c88489c5c (checked with `cmp`). Words come from T1768's
  `split()` through `T.words_of`. `bible_u` and `names()` are not called.
- Languages: the 77 named in `results/t1776/score.json`.
- Solver built from origin/main, solver commit 73d38a1c. No script here calls it.

## Matched merge

A word of 3 or more symbols **loses** its first and last symbol. The rest maps to 3 classes, and
equal neighbors collapse. Shorter words stay.

- Voynich classes: gallows `k t p f cth ckh cph cfh`; `e ch sh`; all others.
- Bible classes: vowels; the letters `l r m n`; all others.

This is not T1780's merge, which kept the first and last glyph. The issue's text is followed.

## Choices the issue leaves open

1. **No twin step.** Word length is that of the raw word.
2. **Vowels.** `a e i o u y`, any Latin letter named "A/E/I/O/U/Y WITH ...", and dotless `ı`.
   T1768's `split()` already strips combining marks. `æ` and `œ` are "others".
3. **Other scripts.** Their letters are none of the named ones, so every one is "others" and the
   rest of a long word folds to one class. They do not decide.
4. **Which types.** The text's types in its first 11,000 tokens are sorted, then shuffled with
   `random.Random(seed)`, seeds 1781 to 1785. A type is merged everywhere or nowhere.
5. **One target for every text.** Types are taken until 62.5% of them are removed, the middle of the
   range. A text whose full merge removes less takes all of it (s = 1). Range: 60 to 65%.
6. A language reaches the range if all 5 seeds do. The others are left out.
7. A language's value is its median G over the 5 seeds. It is undefined if any seed's G is, and the
   language is then listed and left out.
8. 95th percentile: `T.p95` (linear interpolation). Median: `statistics.median`.
9. **Planted Latin.** `T.plant` with `random.Random(seed + 10000)`, then the thinned merge with the
   same pick seed. It is scored as a language. Each planted text gets its own s.
10. **Random classes.** The same merge, with the edition's glyphs (sorted, shuffled with
    `random.Random(seed + 20000)`) dealt into classes of the Voynich merge's sizes. The types are
    taken in the same order as for the matched merge.

## Order

`scripts/t1781_run.sh count` sets every s from type counts. Its result is added below and committed
before any link value. Then `gate`, committed, then `score`.

## Gate and power forecast

| Item | Bar |
|---|---|
| Deciding languages reaching 60 to 65% | at least 40 |
| IT2a A and B reach the range | every seed |
| Planted Latin under the thinned matched merge | G at least 1.3 in 5 of 5 seeds |

Any item short: **control-failed**, and the manuscript is not scored.

Raw Latin under the same merge is printed beside the plant and is not judged. If it also reaches
1.3, the plant shows less than it seems, and the report says so.

## Decision

Over IT2a's median G in A and in B and the deciding languages' median G:

| Verdict | Rule |
|---|---|
| supported (unlike languages at matched size) | A and B each above the deciding languages' 95th percentile |
| refuted | A or B at or below the deciding languages' median |
| undecided | anything else |

Abstain: **undecided** if an IT2a G is undefined, if fewer than 40 deciding languages have a G, if
two runs differ, or if an input hash differs from those above.

## Not deciding

- The Voynich under random classes, 5 seeds.
- ZL3b under both merges.
- All 77 languages, and raw Latin.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. Each `t1781_run.sh` step runs twice,
with `PYTHONHASHSEED` 0 and 1, and compares the outputs byte for byte. Sets are sorted before any
seeded shuffle.

## Result of the count

No link value had been computed (`count.md`). 65 of the 77 languages decide, and all 65 reach the
range in every seed, as do IT2a A and B, ZL3b and the random classes. s is 0.66 to 0.67 for the
Voynich.

**Deciding (65):** Achuar-NT, Afrikaans, Aguaruna-NT, Albanian, Ashaninka-NT, Aukan-NT,
Barasana-NT, Basque-NT, Cabecar-NT, Camsa-NT, Cebuano, Chamorro-PART, Creole, Croatian, Czech,
Danish, Dinka-NT, Dutch, English, Esperanto, Estonian-PART, Ewe-NT, Finnish, French, Galela-NT,
German, Hungarian, Icelandic, Indonesian, Jakalteko-NT, Kabyle-NT, Latvian-NT, Lithuanian,
Malagasy, Manx-PART, Maori, Nahuatl-NT, Norwegian, Paite, Polish, Portuguese, Potawatomi-PART,
Q'eqchi', Quichua-NT, Romani-NT, Romanian, Serbian, Shona, Shuar-NT, Slovak, Slovene, Somali,
Spanish, Swahili-NT, Swedish, Tachelhit-NT, Tagalog, Turkish, Uma-NT, Vietnamese, Wolaytta-NT,
Wolof-NT, Xhosa, Zarma, Zulu-NT.

**Not deciding (12):** Akawaio-NT, Arabic, Armenian-PART, Bulgarian, Farsi, Greek, Hebrew,
Lukpa-NT, Russian, Syriac-NT, Tuareg-PART, Ukranian-NT.
