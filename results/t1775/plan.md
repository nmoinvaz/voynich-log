# T1775 plan (issue #1381)

Do Currier A and B differ mostly at word ends, as two languages do, or in a spread like two
Nuremberg scribes? A new test. Measure only.

## Seen before this plan

* T1762: JS and R of A against B, of every writer pair and of Latin-Italian.
* T1765: C (top-10 pair share) and JS of every writer pair and of Latin-Italian. Its post hoc: seven
  of Latin-Italian's ten largest terms end a word and carry 33.6% of the JS. Its
  `posthoc_top_pairs.csv` also lists the writer pairs' top pairs; for this task only its header and
  four Latin-Italian rows were read.
* For this task: tag counts in the Nuremberg files and the six Bibles.
* No E_end or E_start of any comparison has been computed.

## Data and reuse

* Corpus, loader, page cuts and draws are T1762's, imported from `scripts/t1762_run.py`,
  `scripts/t1383_recount.py` and `scripts/t1765_run.py`. The splitter is `split()` of
  `scripts/t1768_lib.py`.
* `dl/t1762_nuremberg`: `shasum -a 256 -c SHA256SUMS` passed on all 4,887 files.
* ZL3b and IT2a from `dl/ivtff`; six Bibles from `dl/bible`.

SHA-256 of the inputs outside the corpus:

```
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  ivtff/ZL3b-n.txt
7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  ivtff/IT2a-n.txt
5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31  bible/Latin.xml
b0b16b82485b17874e09d101f183169d53c5c7edf7e645b0a09b83f337cce752  bible/Italian.xml
01c44cd95bbe614415b9bffe0bf2a945a398f6424985e37c9bef4fd008576a01  bible/Spanish.xml
2bcb3c9f513043d83629303852bffe91f71e37442e24e7fa86c78d840b5ac72a  bible/Portuguese.xml
49be6f5e464ff94982c8ca58a9ff3afafbcea14eccdaf41b88c02f53792952a3  bible/German.xml
fbc46296cd48c0fb31b232c04a132517fa161b3d6428a8daa80d3b1a23ba5626  bible/Dutch.xml
```

## Units

* A glyph pair inside a word, word start `^` and end `$` included. `ch sh cth ckh cph cfh` are one
  glyph in EVA. Paragraph loci only.
* Nuremberg: `TextLine` text of `diplomatic-regularised` only, never its `regularised` div, under
  T1762's rules. `ſ` to `s`, `ʒ` and `Ʒ` to `z`, `ı` to `i`, `ȷ` to `j`, merged before
  lowercasing. The script stops if a form is left.
* Bibles: the text of every `<seg>` as T1765 took it, split by `split(text, "")`. That lowercases,
  decomposes, drops combining marks and splits at non-letters. The script stops if a Bible holds a
  merged form.

## Statistic

For two samples with pair shares p and q and m = (p+q)/2, pair x has the term
(p log2(p/m) + q log2(q/m)) / 2. The terms sum to the JS. **E_end** is the sum of the terms of pairs
that end in `$`, over the JS.

## Size, draws and pages

* N is the glyph-pair count of the smaller of A and B. A draw takes a group's pages in random order
  until they hold at least N pairs; the sample is both halves together. 200 draws. Group `g` in draw
  `d` uses `random.Random("1775:g:d")`.
* A writer qualifies with at least N pairs.
* Bibles are cut into pages of Q pairs, Q the median pair count of the qualifying writers' pages.

## Choices the issue leaves open

* **IT2a's size.** Each transcription is a whole run of its own: its N, its qualifying writers and
  its draws of writers, Bibles and scribe halves. Q stays ZL3b's.
* **Gate at both sizes.** Both transcriptions must rule for a verdict, so each one's control must
  hold. The gate is all three language pairs at both N.
* **"Every qualifying writer pair's".** Read per draw: the language pair's E_end is above the
  largest writer-pair E_end of that draw.
* **Splitter.** The issue names `bible_u` as what it replaces, but T1765 used `bible()` of
  `t1383_recount.py`, which keeps accents. T1768's `split()` is used as the issue says, so accents
  are now dropped. The T1765 splitter is reported beside it.
* **Markup inside verses.** 94 Dutch verses hold `<sup class="versenum">` tags and 12 Italian
  matches hold an unclosed `<seg ...>` tag, whose names become words under both splitters. The
  extraction stays as T1765's. A reading with the tags removed is reported beside it.

## Forecast gate

From counts alone: at least 6 qualifying writers at each N. Else control-failed and no E_end.

## Controls

* **Positive (a gate):** Latin-Italian, Spanish-Portuguese and German-Dutch each have E_end above
  every qualifying writer pair's in at least 195 of 200 draws, at both N. If any fails:
  control-failed, and A and B are not computed.
* **Negative (not a gate):** the pages of the writer with the most pairs, split alternately into two
  groups of one scribe. Expected: E_end below every writer pair's in at least 195 of 200 draws.

## Decision

With M(d) the largest writer-pair E_end in draw d, for each of ZL3b and IT2a:

* supported: E_end(A, B) > M(d) in at least 195 of 200 draws;
* refuted: E_end(A, B) <= M(d) in at least 195 of 200 draws;
* undecided: otherwise.

The verdict is supported or refuted only if both transcriptions read so, else undecided.

Abstain (undecided): a checksum fails, the loader meets a case no plan covers and that changes a
count, the terms do not sum to the JS, or runs differ.

## Not deciding

* E_start (pairs that begin with `^`).
* Herbal A against herbal B (`$I=H`) at the smaller herbal size, both transcriptions, beside writer
  pairs and language pairs at that size.
* Each text's share of pairs that end in `$`, and E_end over that share.
* The positive control under T1765's splitter and with tags removed, at ZL3b's N.

## A known weakness of the rule

E_end does not control for how often a pair ends a word. A text with shorter
words has more `$` pairs, which alone can raise E_end. A and B are compared with German writers, so a
difference in word length between the Voynich text and German would move E_end apart from any change
of language. The rule is kept as written; the `$` shares are reported so this can be read.

## Order of commits

1. This plan and the script.
2. Counts and the forecast. No E_end.
3. Writer-pair, language-pair and split-scribe E_end, and the control results.
4. A against B and the values that use them, only if the positive control passes.

## Commands

From the worktree root, one process, `DL` being `~/Source/voynich-log/dl`. A stage exits nonzero
when its gate fails.

```
nice -n 10 python3.14 -B -s -P scripts/t1775_run.py STAGE DL results/t1775
```

`STAGE` is `counts`, `control` or `voynich`. The check run repeats all three with
`PYTHONHASHSEED=0` to `4` into scratch folders and compares bytes.
