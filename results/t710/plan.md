## T710: does the pair end a paragraph on a long word when paragraphs end with the plaintext's verses? (plan, fixed before running)

### How T595 closes a paragraph

A paragraph holds a fixed count of written words, taken from the Voynich paragraph in the same place.
The A scribe (`t521_nearest_spelling.place`) stops at that count, unless the next unit is to be run onto the last word.
The B scribe (`t579.place` as T580 patches it) stops once the count is reached and the pen is up.

The plaintext is one stream of Latin letters cut into units of one or two, blind to words and verses.
The stream runs on across paragraphs. Nothing reads where a verse ends.

### What can move D

A cipher word holds one or two letters. A long Latin closing word does not become a long cipher word.
Closing at a verse end changes which letters fall last and nothing about how the last word is written.
A change can only come from the letters and unit sizes that end Latin verses.

T695's records already give T595 a median paragraph-final D of +.093 in A and -.119 in B.
The rule's "at or below 0 in both" therefore needs arm (b) to pull A down to 0 or lower. The rule is kept as written.

### Arms

Seeds 980-984, A and B, generated text only.

| Arm | Paragraph closes | Use |
|---|---|---|
| a | as T595 | control and baseline |
| b | at the verse end nearest to where T595's rule would close it | scored |
| b0 | arm b's code, with every unit counted as a verse end | control of the code |

### Arm b, readings fixed here

- A verse end is the place after the unit that holds the verse's last letter. A unit that also holds the next verse's
  first letter is kept whole.
- "Where T595 would close" is the number of units used when T595's rule closes this same paragraph, from the same start.
  A forked copy of the scribe writes on by that rule and reports the number. The text's own state is not touched.
- "Nearest" counts units. A tie takes the earlier end. The end lies after the paragraph's start.
- The paragraph closes there even if a unit was to be run on or the pen was down.
- Widths, word counts, tables and random streams are T595's. Lines wrap as before.

So every arm b paragraph after the first starts where a verse ended.

### Scoring

- D is T667's, through T695's code. Paragraph-final D per section is the median over the five seeds.
- The 12 fitted traits are read as T478 does against arm a on the same seeds, with T595's Voynich values. n0 is the
  arm a seeds holding a trait and n the arm b seeds. Kept if n >= min(n0, 4), lost if n <= n0 - 2, else neither.
  "All fitted traits kept" means all 12 read kept in both sections.
- A text is sound if it reads back and passes T595's checks.

### Verdict

- **Favored** if arm b's median paragraph-final D is at least +.23 in A and +.13 in B, with all fitted traits kept.
- **Refuted** if it is at or below 0 in both sections.
- **Partial** otherwise.
- An unsound arm b text gives control-failed.

### Controls, before any arm b text

1. Arm a equals `results/t595/{A,B}_seed980..984` byte for byte, its trait values equal `runs_{A,B}.json`, and its
   paragraph-final D equals T695's.
2. Arm b0 equals the same ten texts byte for byte.
3. ZL through T667's code gives D B -.245 and A +.011, paragraph-final D B +.265 and A +.465.
4. The verses' letters, joined, are the cipher's plaintext stream.

A failure stops the run. Checked on every arm b record: each paragraph closes at a verse end.

### Beside

**The plain Latin Bible poured into the Voynich's lines.** No cipher. For each section:

- Words run from Genesis on, wrapped greedily at the Voynich paragraph's line width, scaled by mean Latin letters over
  mean Voynich glyphs a word, as T595 scales.
- A paragraph closes at the verse end nearest to the Voynich paragraph's word count, or at the chapter end nearest
  to it. A chapter is far longer than a paragraph, so the latter makes each paragraph one chapter.
- The pour stops at the Voynich section's word count, or with its last paragraph. A second row pours the whole Bible,
  going round the section's paragraphs for counts and widths.
- D comes from T667's code, counting letters as it does for manuscripts.

**Verse-final words.** Mean Latin length of verse-final and chapter-final words against the others, over the whole
Bible and over the words the cipher reads.

**The cipher's closing.** Words per paragraph, how far arm b moved each close, the share of closes whose unit crosses
into the next verse, and letters in the last unit against all units, for arm b0 (T595's closes) and arm b.

### Not done

No change to the cipher, its plaintext or its cutting into units. No closing at sentence marks or chapter ends in the
cipher.
