# T1616 plan: do ordinary medieval scribes abbreviate more as the margin nears?

Issue #1219. Real manuscripts only. No Voynich value is computed here, and nothing is decoded.

Written and pushed before any position of an abbreviated word was computed. Read before writing it:
the character census ([census.md](census.md)), a few text snippets around rare signs, and the token
counts ([counts.md](counts.md)). "Choice" marks a step the issue's rule leaves open.

Solver: not called. Built from `73d38a1c` at task start.

## Inputs

[SHA256SUMS](SHA256SUMS) pins every file, relative to `~/Source/voynich-log/dl`. The scoring script
stops if any differs.

| Source | Manuscripts | Line read | Language |
|---|---:|---|---|
| CREMMA-Medieval-LAT | 21 | ALTO `TextLine` | Latin |
| Faithful Transcriptions (T652's D1 to D4) | 4 | TEI `line` | German |
| Herne (T652's H1 to H13) | 13 | text column, split at newlines | Middle Dutch |

- CREMMA is ALTO XML, not PAGE XML. The `*.chocomufin.xml` files are copies of the same pages with
  characters normalized by the ChocoMufin tool. They are skipped.
- CREMMA blocks and lines: T641's filter (block `MainZone` or untagged, line `DefaultLine`, `Main` or
  untagged). Headings and running titles are out.
- Choice: all 21 CREMMA folders, not only T641's seven. The issue names the corpus.
- Berlin and Herne: T652's manuscripts and region rules. Berlin takes the written branch (no `expan`,
  `note`, `del`). Each outermost `w` is one unbroken word. Most Herne pages hold automatic readings.
- Choice: T652's Vienna (6) and Paris (1) sources are out. Both expand abbreviations. The Vienna
  guidelines say so, and the census finds no mark in Vienna and only accents and cedillas in Paris.
- No continuation filter. A word split over two lines counts as two words, as written.

## Words and marks

[scripts/t1616_marks.py](../../scripts/t1616_marks.py) is the fixed list and splitter.

- Text is NFD. Removed first, without splitting a word: `U+00A8 U+23D1 U+2038 U+2E22 U+2E23 U+00AD
  U+2060 U+25CC`.
- Choice: a combining mark after a space joins the word before. CREMMA writes a detached superscript
  this way.
- A word is a run of letters, marks, numbers, private-use characters and listed signs. Everything else
  splits. A run of combining marks only is no word.
- Abbreviated: the word holds any of
  - combining marks `U+0300`-`U+036F`, `U+1DC0`-`U+1DFF`, `U+FE20`-`U+FE2F`;
  - private-use `U+E000`-`U+F8FF`;
  - choice, superscript and modifier letters `U+02B0`-`U+02C1`, `U+02E0`-`U+02E4`, `U+1D2C`-`U+1D6A`,
    `U+1D9B`-`U+1DBF`, `U+2070`-`U+209F` (this includes Herne's apostrophe `U+02BC`);
  - choice, the signs `⁊ & ÷ ≈ ℥ ' Ø ħ ł đ ð ƶ ↄ ꝫ ꝭ ꝯ ꝰ ꝑ ꝓ ꝕ ꝗ ꝙ ꝝ ꝟ ꝵ ꝶ ẜ ẝ` and their capitals.

## Statistics

- Lines with at least 4 words. Rightwardness r = index / (words - 1).
- D = mean r of abbreviated mid-line words minus mean r of unabbreviated mid-line words, pooled over a
  manuscript. Mid-line drops the first and last word.
- Last-word jump = abbreviated share of last words minus abbreviated share of mid-line words.
- Null: 1,000 within-line shuffles of the mid-line words, `random.Random(1616)` fresh per manuscript.
- A manuscript passes when D is strictly above the 990th smallest null value. One-sided
  p = (1 + shuffles at or above D) / 1001. Choice: sums are integers over a common denominator, so ties
  are exact.

## Positive control, scored first

- Choice: the largest manuscript is the one with the most mid-line words, H1 (60,702).
- 20 draws. Draw d uses `random.Random(16160 + d)`. It shuffles the mid-line marks within each line.
  That shuffled copy is the unplanted copy.
- Planted copy: in the shuffled copy, every adjacent mid-line pair (abbreviated, unabbreviated) swaps
  with probability q. The pairs never overlap.
- q = .03 / E, where E = (1/n_a + 1/n_u) x sum over lines of k(m - k) / m / (words - 1). Here m is the
  mid-line word count, k the abbreviated ones, and n_a, n_u the manuscript totals. The expected D of a
  planted copy is then +.03.
- The control reads only each line's length and its count of abbreviated mid-line words, never where
  they sit. The null depends on the same two numbers, so one null serves all copies.
- Bar: at least 18 of 20 planted copies pass, and at most 1 of 20 unplanted. A miss, or q above 1, is
  control-failed: the manuscripts are not scored.

## Decision

A manuscript qualifies with at least 300 abbreviated mid-line words.

| Qualifying manuscripts that pass | Verdict |
|---|---|
| fewer than 3 qualify | undecided |
| at least half | supported |
| none | refuted |
| some, under half | mixed |

Abstain: an input hash differs, or the control fails.

## Reported beside it, deciding nothing

- Per manuscript: D, null q99, p, last-word jump, date, language, prose or verse.
- The same count of passes over prose only, and over Latin only.
- German read without the vowel marks `U+0300 U+0301 U+0306 U+0308 U+030A U+0364 U+0366`, which are
  spelling there.
- To tell a steady rise from a last-two-words habit: D and its null with the second-to-last word dropped
  as well, and the abbreviated share by fifth of r over mid-line words.
- T1600's ZL3b D (ch/sh +.0542, o/qo +.0335, t/k +.0389). It is a twin-pair statistic on glyph choice
  and exploratory there, so it is not like for like.

## Where the rule and the data pull apart

- The hypothesis speaks of Latin scribes. The rule also takes T652's line-kept corpora, which are German
  and Middle Dutch. The rule is followed, and the Latin-only count stands beside it.
- Five CREMMA manuscripts are verse and break lines by sense: CCCC-MSS-236, Latin6395, Latin8236,
  LaurentianusPluteus33.31 and 39.34. They count, as the rule says, with the prose-only count beside.
- The fixed ranges count spelling diacritics as abbreviations.
