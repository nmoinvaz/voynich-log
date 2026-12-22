# T699 plan: does fitting the last word to the room left give B its short last word?

Issue #302. Written and committed before any arm was generated or scored. Generated text only. The Voynich enters
only as T667's D, ZL B -.245 (CI -.302 to -.188), and as the saved trait values in `results/t595/runs_B.json`.

## The habit

A man copies Latin into cipher at a desk. He is T595's B scribe, with four tables beside the page. The page has a
right margin and he can see how much room the line has left.

He has the next word in mind and knows how he would normally spell it. When it would pass the margin, he may look
along the columns of his tables for a narrower way to write it: the spelling with the fewest glyphs. If that fits, he
writes it and finishes the line with it. If it does not, he starts the new line and spells the word as he always
would. He never adds, drops or changes a plaintext letter.

## Arms

| Arm | p | What |
|---|---:|---|
| p0 | 0 | T595's B scribe (control, and the pair's baseline) |
| p50 | .5 | he looks for the narrow spelling on half of the overruns |
| p100 | 1 | he always looks |

Section B only, seeds 980 to 984, T595's settings. Section A is unchanged and not regenerated.

## The step, exactly

The break code is T579's `place`, as patched by T580 and used by T595. It is patched further, in memory, at three
points: the unit's spelling, the line-break test and the mark on the written word.

- **The unit and the word.** The desk places one plaintext unit (one or two letters) at a time. A written word can
  hold more than one unit, when the pen does not lift between them.
- **When he looks.** At T595's own break test: the pen is up, the line is not empty, and the unit in its normal
  spelling would pass the room left. With chance p (own generator, `margin <seed>`, drawn only here) he looks.
- **The shortest spelling.** T525's `allowed(unit, rule)` on the tables of that quire, the one with the fewest
  glyphs, the more heavily carded on a tie. `rule` is drawn as T525 draws it: with chance q the chart names the first
  table from the glyph to the left. The scribe's last-glyph change (m .25) applies after, as to any word; it keeps
  the glyph count.
- **Fits or not.** If the short spelling fits, it is written on the line. If not, every random stream is put back and
  T595's break runs unchanged.
- **The rest of the word.** After a fit, each further unit written before the pen is next up is also spelled
  shortest. He does not look ahead to see how far the pen will run on; T595 tests no room for those units either.
- Every line is treated alike, a paragraph's last line included. The line width is T595's.

## Scoring

- **D**: T667's, on each text's lines and paragraphs, through T695's `stored` and `measure` (imported, unchanged).
  Median over the five seeds. Band: -.294 to -.196.
- **Fitted traits**: the 12 T448 traits on section B (`T448.misses` against the Voynich values T595 saved). n0 is
  the number of p0 seeds that hold a trait, n the number of arm seeds. A trait is **kept** if n >= min(n0, 4) and
  **lost** if n <= n0 - 2. Neither case is possible when n0 < 4; such a trait is not kept and not lost.

## Rule (issue #302)

- **Favored**: some arm's median D lies in -.294 to -.196 and it keeps all 12 traits.
- **Refuted**: no arm has a median D below -.15, or every arm that has one loses a trait.
- **Partial** otherwise.

## Controls, run first

1. p0 equals `results/t595/B_seed980..984` (lines and layout) byte for byte.
2. p0 gives the 12 trait values in `runs_B.json`, seed by seed, and T695's D for the pair, seed by seed.
3. ZL B through T667's code gives -.245.
4. Every text of every arm reads back from its tables: recovered at least 98.5%, no shared spelling, no changed entry
   edge, no word over its limit (T595's `sound`).

A failed control 1 to 3 stops the run. A text that fails 4 makes its arm control-failed.

## Reported beside, deciding nothing

- Overruns, how often he looked, how often the narrow spelling fitted.
- Share of line-final words respelled (any unit of the word spelled under the habit), on continuing lines and on all
  lines.
- Paragraph-final D and first-word D.
- ZL B paragraph-final D +.265, first-word D +.148. IT2a B's D -.352.

## Can the evidence go both ways?

Yes. The narrow spelling may fit often or rarely, and a fit puts a short word at the end of a line while removing
some overlong words that would have opened the next one. It also changes which spellings the text uses, so a fitted
trait can be lost. D can reach the band, stay near the pair's -.092, or move past it.

## Abstaining

Seeds are not replaced or added. A text that runs out of plaintext makes its arm control-failed. Anything chosen
after seeing results is labeled exploratory.

Texts are not committed. Their sha256 hashes are, and `t699_run.py` regenerates them.
